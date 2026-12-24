"""Refresh the submitted notebook in place after a successful, validated run."""

import os
import stat
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import monotonic

import nbformat
from nbclient import NotebookClient


ROOT = Path(__file__).resolve().parent
NOTEBOOK = ROOT / "submission" / "Sales_Reply_Analysis.ipynb"


def save_submission(notebook, original):
    """Stage beside the notebook so replacement is atomic on the same filesystem."""
    with NamedTemporaryFile(dir=NOTEBOOK.parent, prefix=".sales-", delete=False) as handle:
        staged = Path(handle.name)
    try:
        nbformat.write(notebook, staged)
        nbformat.validate(nbformat.read(staged, as_version=4))
        staged.chmod(stat.S_IMODE(NOTEBOOK.stat().st_mode))
        if NOTEBOOK.read_bytes() != original:
            raise SystemExit("The notebook changed during execution. Rerun to refresh your edits.")
        staged.replace(NOTEBOOK)
    finally:
        staged.unlink(missing_ok=True)


def main():
    # Resolve relative overrides before the kernel changes working directory.
    if os.environ.get("SALES_CSV"):
        data = Path(os.environ["SALES_CSV"]).expanduser().resolve()
        if not data.is_file():
            raise SystemExit(f"SALES_CSV does not point to a file: {data}")
        os.environ["SALES_CSV"] = str(data)
    else:
        repo = next((p for p in (ROOT, *ROOT.parents) if (p / ".git").exists()), ROOT)
        folders = [NOTEBOOK.parent, ROOT, ROOT / "_data", NOTEBOOK.parent / "_data", repo / "_data"]
        folders.extend([NOTEBOOK.parent / "data", ROOT / "data"])
        if ROOT.parent.name == "Submission":
            folders.append(ROOT.parent.parent / "data")
        if not any((folder / "candidate_sales_calls.csv").is_file() for folder in folders):
            raise SystemExit("Place candidate_sales_calls.csv in _data/ or beside the notebook, or set SALES_CSV.")

    os.environ["JUPYTER_PATH"] = str(Path(sys.prefix) / "share" / "jupyter")
    os.environ.setdefault("MPLBACKEND", "Agg")
    original = NOTEBOOK.read_bytes()
    notebook = nbformat.reads(original.decode("utf-8"), as_version=4)
    nbformat.validate(notebook)
    cells = [cell for cell in notebook.cells if cell.cell_type == "code"]
    if not cells:
        raise SystemExit("No code cells found.")
    for cell in cells:
        cell.outputs = []
        cell.execution_count = None

    print(f"Running {len(cells)} code cells in a fresh kernel...", flush=True)
    start = monotonic()
    NotebookClient(
        notebook,
        kernel_name="python3",
        resources={"metadata": {"path": str(NOTEBOOK.parent)}},
        record_timing=False,
        coalesce_streams=True,
        timeout=600,
        allow_errors=False,
    ).execute(transport_encryption="required")
    nbformat.validate(notebook)
    if any(cell.execution_count is None for cell in cells):
        raise SystemExit("Some code cells did not run.")
    plots = sum("image/png" in out.get("data", {}) for cell in cells for out in cell.outputs)
    if len(cells) != 33:
        raise SystemExit(f"Expected 33 code cells, got {len(cells)}.")
    if plots != 3:
        raise SystemExit(f"Expected three charts, got {plots}.")

    save_submission(notebook, original)
    print(f"Executed {len(cells)} cells and generated {plots} charts in {monotonic()-start:.1f}s.")
    print(f"Updated {NOTEBOOK.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
