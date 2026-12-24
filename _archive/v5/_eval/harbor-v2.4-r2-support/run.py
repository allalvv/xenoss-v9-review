"""Execute the V5 notebook in a fresh kernel without changing the submission."""

import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

import nbformat
from nbclient import NotebookClient


ROOT = Path(__file__).resolve().parent
NOTEBOOK = ROOT / "submission" / "Sales_Reply_Analysis.ipynb"
OUTPUT = ROOT / "outputs" / f"{NOTEBOOK.stem}.executed.ipynb"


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
    raise SystemExit("Place candidate_sales_calls.csv in submission/ or set SALES_CSV.")


def main():
    data = find_csv()
    os.environ["JUPYTER_PATH"] = str(Path(sys.prefix) / "share" / "jupyter")
    os.environ.setdefault("MPLBACKEND", "Agg")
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
    # V5 expects the original CSV name in its working directory. Keep both
    # the submitted code and the data in place, even for a renamed override.
    with TemporaryDirectory(prefix="sales-reply-") as workdir:
        (Path(workdir) / "candidate_sales_calls.csv").symlink_to(data)
        NotebookClient(
            notebook,
            kernel_name="python3",
            resources={"metadata": {"path": workdir}},
            record_timing=False,
            timeout=600,
            allow_errors=False,
        ).execute()
    nbformat.validate(notebook)
    if any(cell.execution_count is None for cell in cells):
        raise SystemExit("Some code cells did not run.")
    plots = sum("image/png" in out.get("data", {}) for cell in cells for out in cell.outputs)
    if plots != 2:
        raise SystemExit(f"Expected two charts, got {plots}.")

    OUTPUT.parent.mkdir(exist_ok=True)
    nbformat.write(notebook, OUTPUT)
    print(f"Executed {len(cells)} cells and generated {plots} charts in {monotonic()-start:.1f}s.")
    print(f"Saved {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
