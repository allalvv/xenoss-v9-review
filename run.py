"""Refresh the executed V9 notebook and two-page memo, or verify them without writing."""

import argparse
import ctypes
import errno
import hashlib
import os
import re
import stat
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from threading import Event, Thread
from time import monotonic

import nbformat
from nbclient import NotebookClient

from _eval.build_memo import render_memo


ROOT = Path(__file__).resolve().parent
NOTEBOOK = ROOT / "submission" / "Sales_Reply_Analysis.ipynb"


def find_csv():
    override = os.environ.get("SALES_CSV")
    if override:
        data = Path(override).expanduser().resolve()
        if not data.is_file():
            raise SystemExit(f"SALES_CSV does not point to a file: {data}")
        return data

    folders = [NOTEBOOK.parent, ROOT, ROOT / "_data", NOTEBOOK.parent / "_data"]
    if ROOT.parent.name == "_archive":
        folders.append(ROOT.parent.parent / "_data")
    for folder in folders:
        data = folder / "candidate_sales_calls.csv"
        if data.is_file():
            return data
    raise SystemExit("Place candidate_sales_calls.csv in _data/ or beside the notebook, or set SALES_CSV.")


def _joined(value):
    return "".join(value) if isinstance(value, list) else str(value)


def output_signature(cell):
    signature = []
    for output in cell.get("outputs", []):
        kind = output.get("output_type")
        if kind == "stream":
            name, text = output.get("name", ""), _joined(output.get("text", ""))
            if signature and signature[-1][0] == "stream" and signature[-1][1] == name:
                signature[-1] = ("stream", name, signature[-1][2] + text)
            else:
                signature.append(("stream", name, text))
        elif kind in ("display_data", "execute_result"):
            data = output.get("data") or {}
            fields = []
            for key in sorted(data):
                value = _joined(data[key])
                if key in ("image/png", "image/jpeg", "image/svg+xml"):
                    value = hashlib.sha256(value.encode("utf-8")).hexdigest()
                fields.append((key, value))
            signature.append((kind, tuple(fields)))
        elif kind == "error":
            signature.append(("error", output.get("ename"), output.get("evalue"), tuple(output.get("traceback") or [])))
        else:
            signature.append((kind, repr(output)))
    return tuple(signature)


PYTHON_VERSION = re.compile(r"\bPython (\d+)\.(\d+)\.\d+\b")


def _normalize_versions(value):
    if isinstance(value, str):
        return PYTHON_VERSION.sub(r"Python \1.\2.<patch>", value)
    if isinstance(value, tuple):
        return tuple(_normalize_versions(item) for item in value)
    if isinstance(value, list):
        return [_normalize_versions(item) for item in value]
    return value


def compare_signatures(saved, executed):
    if len(saved) != len(executed):
        return ["count mismatch"], []
    mismatches, drift = [], []
    for index, (before, after) in enumerate(zip(saved, executed), 1):
        if before == after:
            continue
        if _normalize_versions(before) == _normalize_versions(after):
            drift.append(index)
        else:
            mismatches.append(index)
    return mismatches, drift


def compare_notebooks(saved_notebook, executed_notebook):
    saved_cells = [cell for cell in saved_notebook.cells if cell.cell_type == "code"]
    executed_cells = [cell for cell in executed_notebook.cells if cell.cell_type == "code"]
    return compare_signatures(
        [output_signature(cell) for cell in saved_cells],
        [output_signature(cell) for cell in executed_cells],
    )


_AT_FDCWD = -100
_RENAME_EXCHANGE = 2
_RENAME_SWAP = 2
_UNSUPPORTED_EXCHANGE = (errno.EINVAL, errno.ENOSYS, errno.EOPNOTSUPP, errno.ENOTSUP, errno.EXDEV)


def _exchange(staged, target):
    """Atomically exchange two paths, returning False when the platform or filesystem cannot."""
    if not (sys.platform.startswith("linux") or sys.platform == "darwin"):
        return False
    libc = ctypes.CDLL(None, use_errno=True)
    if sys.platform.startswith("linux"):
        function = getattr(libc, "renameat2", None)
        if function is None:
            return False
        function.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
        function.restype = ctypes.c_int
        result = function(_AT_FDCWD, os.fsencode(staged), _AT_FDCWD, os.fsencode(target), _RENAME_EXCHANGE)
    else:
        function = getattr(libc, "renamex_np", None)
        if function is None:
            return False
        function.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint]
        function.restype = ctypes.c_int
        result = function(os.fsencode(staged), os.fsencode(target), _RENAME_SWAP)
    if result == 0:
        return True
    error = ctypes.get_errno()
    if error in _UNSUPPORTED_EXCHANGE:
        return False
    raise OSError(error, os.strerror(error), str(target))


def _publish_updated_copy(staged, target):
    """Reserve a new updated-copy path and link staged there without overwriting anything."""
    index = 1
    while True:
        suffix = "" if index == 1 else f"-{index}"
        destination = target.with_name(f"{target.stem}.updated{suffix}{target.suffix}")
        try:
            os.link(staged, destination)
            return destination
        except FileExistsError:
            index += 1
        except OSError:
            return None


def save_submission(notebook, original, path=None, *, backup_dir=None):
    """Replace the notebook only if it still matches `original` at the atomic exchange."""
    target = Path(path) if path is not None else NOTEBOOK
    with NamedTemporaryFile(dir=backup_dir or target.parent, prefix=f".{target.stem}-", delete=False) as handle:
        staged = Path(handle.name)
    keep_staged = False
    try:
        nbformat.write(notebook, staged)
        nbformat.validate(nbformat.read(staged, as_version=4))
        expected = staged.read_bytes()
        if target.exists():
            staged.chmod(stat.S_IMODE(target.stat().st_mode))
        if target.read_bytes() != original:
            raise SystemExit("The notebook changed during execution. Rerun to refresh your edits.")
        if not _exchange(staged, target):
            destination = _publish_updated_copy(staged, target)
            if destination is None:
                keep_staged = True
                destination = staged
            raise SystemExit(
                "Atomic swap is unavailable. The original notebook was left unchanged; "
                f"the updated copy is at {destination}."
            )
        keep_staged = True
        try:
            if staged.read_bytes() != original:
                if not _exchange(staged, target):
                    raise SystemExit(
                        "The notebook changed during execution and could not be swapped back. "
                        f"The displaced notebook is preserved at {staged}."
                    )
                raise SystemExit(
                    "The notebook changed during execution. Rerun to refresh your edits. "
                    f"The displaced notebook is preserved at {staged}."
                )
            if target.read_bytes() != expected:
                raise SystemExit(
                    "The notebook changed immediately after the atomic swap. "
                    f"The concurrent edit remains at {target}; the displaced notebook is preserved at {staged}."
                )
        except Exception as error:
            raise SystemExit(
                f"Recovery after the atomic swap failed: {error}. "
                f"The displaced notebook is preserved at {staged}."
            ) from error
        return staged
    finally:
        if not keep_staged:
            staged.unlink(missing_ok=True)


class CellProgress:
    """Report the current code cell even while a long computation is in progress."""

    def __init__(self, total, start):
        self.total = total
        self.start = start
        self.current = 0
        self.interactive = sys.stdout.isatty()
        self.stop = Event()
        self.timer = Thread(target=self._tick, daemon=True)

    def __call__(self, *, cell, cell_index):
        # nbclient's cell_index includes Markdown. This hook runs only for code.
        self.current += 1

    def report(self):
        elapsed = int(monotonic() - self.start)
        stage = f"Running cell {self.current}/{self.total}" if self.current else "Starting kernel"
        message = f"{stage} | {elapsed}s elapsed"
        if self.interactive:
            print(f"\r{message}", end="", flush=True)
        else:
            print(message, flush=True)

    def _tick(self):
        while not self.stop.wait(1 if self.interactive else 10):
            self.report()

    def __enter__(self):
        self.timer.start()
        return self

    def __exit__(self, *exc):
        self.stop.set()
        self.timer.join()
        if self.interactive:
            print(flush=True)


def execute(notebook=None):
    # Resolve relative overrides before the kernel changes working directory.
    os.environ["SALES_CSV"] = str(find_csv())
    os.environ["JUPYTER_PATH"] = str(Path(sys.prefix) / "share" / "jupyter")
    os.environ.setdefault("MPLBACKEND", "Agg")
    if notebook is None:
        notebook = nbformat.read(NOTEBOOK, as_version=4)
    nbformat.validate(notebook)
    cells = [cell for cell in notebook.cells if cell.cell_type == "code"]
    if not cells:
        raise SystemExit("No code cells found.")
    for cell in cells:
        cell.outputs = []
        cell.execution_count = None

    print(f"Running {len(cells)} code cells in a fresh kernel...", flush=True)
    start = monotonic()
    with CellProgress(len(cells), start) as progress:
        NotebookClient(
            notebook,
            kernel_name="python3",
            resources={"metadata": {"path": str(NOTEBOOK.parent)}},
            on_cell_execute=progress,
            record_timing=False,
            coalesce_streams=True,
            timeout=600,
            allow_errors=False,
        ).execute(transport_encryption="required")
    nbformat.validate(notebook)
    if any(cell.execution_count is None for cell in cells):
        raise SystemExit("Some code cells did not run.")
    plots = sum("image/png" in out.get("data", {}) for cell in cells for out in cell.outputs)
    if plots != 2:
        raise SystemExit(f"Expected two charts, got {plots}.")

    print(f"Executed {len(cells)} cells and generated {plots} charts in {monotonic()-start:.1f}s.")
    return notebook


def read_memo(path):
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


def refresh(notebook, original, memo, previous_pdf):
    # Complete rendering and staging before touching the submitted files.
    pdf = render_memo(notebook.cells)
    expected = (nbformat.writes(notebook) + "\n").encode("utf-8")
    with TemporaryDirectory(dir=memo.parent) as temp:
        staged = Path(temp) / memo.name
        if pdf != previous_pdf:
            staged.write_bytes(pdf)
            if memo.exists():
                staged.chmod(stat.S_IMODE(memo.stat().st_mode))
        if NOTEBOOK.read_bytes() != original:
            raise SystemExit("The notebook changed during execution. Rerun to refresh your edits.")
        if read_memo(memo) != previous_pdf:
            raise SystemExit("The PDF changed during execution. Rerun to refresh your edits.")

        backup = None
        if expected != original:
            backup_dir = NOTEBOOK.parent.parent / ".submission-backups"
            backup_dir.mkdir(mode=0o700, exist_ok=True)
            backup = save_submission(notebook, original, backup_dir=backup_dir)
        try:
            if read_memo(memo) != previous_pdf:
                raise SystemExit("The PDF changed during execution. Rerun to refresh your edits.")
            if pdf != previous_pdf:
                staged.replace(memo)
        except (OSError, SystemExit) as error:
            if backup is not None:
                if NOTEBOOK.read_bytes() != expected or not _exchange(backup, NOTEBOOK):
                    raise SystemExit(f"PDF update failed. Previous notebook preserved at {backup}.") from error
            raise

    print(f"{'Updated' if backup else 'Verified'} {NOTEBOOK.name}.")
    print(f"{'Updated' if pdf != previous_pdf else 'Verified'} {memo.name} (2 pages).")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Compare notebook outputs and the PDF without writing.")
    mode.add_argument("--update", action="store_true", help="Refresh both files (default).")
    args = parser.parse_args()

    original = NOTEBOOK.read_bytes()
    memo = NOTEBOOK.with_name("Sales_Reply_Reward.pdf")
    previous_pdf = read_memo(memo)
    saved = nbformat.reads(original.decode("utf-8"), as_version=4)
    if args.check:
        saved_signatures = [output_signature(cell) for cell in saved.cells if cell.cell_type == "code"]
    notebook = execute(saved)
    if NOTEBOOK.read_bytes() != original:
        raise SystemExit("The notebook changed during execution. Rerun to refresh your edits.")
    if not args.check:
        refresh(notebook, original, memo, previous_pdf)
        return

    cells = [cell for cell in notebook.cells if cell.cell_type == "code"]
    executed_signatures = [output_signature(cell) for cell in cells]
    mismatches, drift = compare_signatures(saved_signatures, executed_signatures)
    if mismatches:
        raise SystemExit(f"Executed outputs differ from the saved notebook at code cell(s): {mismatches}")
    if render_memo(notebook.cells) != previous_pdf or read_memo(memo) != previous_pdf:
        raise SystemExit("The PDF is missing or differs from the V9 memo template.")
    text_cells = sum(any(out.get("output_type") == "stream" and _joined(out.get("text", "")).strip()
                         for out in cell.get("outputs", [])) for cell in cells)
    plots = sum("image/png" in out.get("data", {}) for cell in cells for out in cell.outputs)
    if drift:
        print(f"Interpreter version drift reported at code cell(s): {drift}")
    print(f"Outputs match the saved notebook: {text_cells} text cells, {plots} charts.")
    print(f"Verified {memo.name} (2 pages).")


if __name__ == "__main__":
    main()
