"""Verify the stored Harbor jobs using the layout at review time."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def main():
    with tempfile.TemporaryDirectory(prefix="v5-verification-") as work:
        root = Path(work)
        v5 = root / "_archive/v5"
        v5.mkdir(parents=True)
        for version in ("harbor-v2.3", "harbor-v2.4"):
            shutil.copytree(HERE / version, v5 / "_eval" / version)
        # The two original runs used the pre-revision notebook and README.
        for name in ("Sales_Reply_Analysis.ipynb", "Sales_Reply_Reward.pdf", "README.md"):
            (v5 / name).symlink_to(HERE / "harbor-v2.3/frozen" / name)
        brief, = REPO.glob("Take-Home Task*.pdf")
        (root / brief.name).symlink_to(brief)
        (root / "_data").symlink_to(REPO / "_data", target_is_directory=True)

        # v2.3 also hashes the V4 report as it was before the memo moved.
        # Restore just that relative URL in the temporary copy. Its original
        # SHA-256 must still match the value recorded in v2.3 inputs.json.
        path = Path("_archive/v4/_eval/harbor-v2.2")
        v4 = root / path
        v4.mkdir(parents=True)
        (v4 / "tasks").symlink_to(REPO / path / "tasks", target_is_directory=True)
        report = (REPO / path / "Review.md").read_bytes()
        (v4 / "Review.md").write_bytes(report.replace(
            b"(../../submission/Sales_Reply_Reward.pdf)", b"(../../Sales_Reply_Reward.pdf)"
        ))
        for version in ("harbor-v2.3", "harbor-v2.4"):
            print(f"Checking original {version} evidence", flush=True)
            subprocess.run([sys.executable, "-B", "verify.py"],
                           cwd=v5 / "_eval" / version, check=True)
        # Reconstruct the package as reviewed, before the runner and matcher changed.
        version = "harbor-v2.4-r2"
        review = v5 / "_eval" / version
        shutil.copytree(HERE / version, review)
        shutil.copytree(HERE / (version + "-support"), v5, dirs_exist_ok=True)
        (v5 / "README.md").unlink()
        (v5 / "README.md").symlink_to(review / "frozen/README.md")
        (v5 / "submission").mkdir()
        for name in ("Sales_Reply_Analysis.ipynb", "Sales_Reply_Reward.pdf"):
            (v5 / "submission" / name).symlink_to(review / "frozen" / name)
        print(f"Checking original {version} evidence", flush=True)
        subprocess.run([sys.executable, "-B", "verify.py"], cwd=review, check=True)


if __name__ == "__main__":
    main()
