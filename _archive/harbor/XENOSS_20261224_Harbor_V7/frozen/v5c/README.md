# Sales reply reward · V5

**Decision.** Keep the learned scorer offline. The policy screens obvious failures, but the model adds little over a uniform choice among eligible replies. A new test with unchanged reply pairs also exposes limited sensitivity to the buyer's objection.

## Review

The [submission folder](https://drive.google.com/drive/folders/16foM75RcbU5ALVfZOxGW1tPqDaTaXF4v) contains the two deliverables.

1. [Two-page design memo](https://drive.google.com/file/d/1NlfqvJ01PyNhHKwXFGmPZLFCEzazSO0s/view) covers the equation, rationale, outcome checks, failure modes and proposed pilot gates.
2. [Executed notebook](https://drive.google.com/file/d/1KIPkK678dLr4DEzBqs0iBfXuw2jEj0ER/view) contains the complete analysis, tests, figures, tool disclosures and source acknowledgments.

The remaining files support reproduction and interview preparation. See CHANGES.md for the comparison with [V4](https://drive.google.com/drive/folders/1khEI-0CnI85CmVc-PoCZTrtPERdkb50h).

## Run locally

Use Python 3.13 with a fresh environment. Install the packages pinned in requirements.txt. The execution path uses CPU and the exact MiniLM revision specified in the notebook. The first run needs access to Hugging Face unless that snapshot is already cached. No call text leaves the local process for scoring.

1. Use the supplied candidate_sales_calls.csv beside the notebook, in data/ under V5, or point SALES_CSV to its absolute path. The project folder also supports the shared data/ folder beside Submission/. The CSV is excluded from this package.
2. Start Jupyter with the environment and run all notebook cells, or run the following commands in V5 on a working copy.

```bash
python -m pip install -r requirements.txt
python run.py
```

The runner executes 33 code cells in a clean kernel, validates the notebook, checks for three plots and replaces the working notebook on success. It leaves the PDF alone. If data or code change, review the narrative and update the memo separately. The first two sections need only NumPy and scikit-learn beyond the Python standard library.

Input SHA-256 for the supplied export

```
7ae7f3036e3aecd6c7145f6ccf941d669f14e3ce4e18f70e8e214d6a8c2894f1
```

## Reading the evidence

- Signup belongs to the call. The 245 later calls are a retrospective check, since earlier revisions examined that period.
- The 67 historical test pairs compare different customers and use the following reaction as a weak label.
- The 72 stress comparisons and 126 topic contrasts use authored replies. They measure behavior under controlled edits. They have no observed customer outcomes and share prompts.
- No generator training, production rollout or customer outreach occurred. A prospective test must evaluate suggestions by randomized assignment.
