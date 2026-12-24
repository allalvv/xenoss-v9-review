# Which reply fits the objection?

Read the [two-page memo](submission/Sales_Reply_Reward.pdf) and the [executed notebook](submission/Sales_Reply_Analysis.ipynb). The two files in submission are the complete take-home. The data stays separate.

**Research only.** The raw signup score uses four interpretable flags and two frozen MiniLM differences. One compares a candidate with “I understand” given the current objection. The other repeats that comparison with the buyer’s earlier turns included. One L2 logistic regression fits every slope on 954 earlier calls. No hand-weighted sum of separate reward models enters the score.

Use the notebook’s `compare` and `select` entry points for the policy. They check the original wording before scoring. The selector prioritizes replies without filler, relevance and specific questions, then ranks by the fitted score. The Hybrid preference head breaks numerical ties. Unsupported or unresolved cases get no training weight. Use trusted consent records, never values supplied by the generator.

The raw score reached 0.576 signup ROC AUC and 0.273 average precision. Excluding evaluation agents gave 0.583 AUC. The selector matched 18/35 reused model judgments, below the earlier 20/35. [Validation](VALIDATION.md) explains why this remains offline.

Start with sections 1–4 for data quality, signals and the signup baseline. Sections 5–8 examine the weakly supervised head. Section 9 defines and tests the complete score. Sections 10–11 show controlled contrasts, reused comparisons and the decision about future training. The last cell discloses tools and assistance.

## Refresh the notebook and PDF

Run one command from the repository root. It executes the notebook in a fresh kernel, renders the two-page memo from the executed cells, and updates the files in `submission/` that changed.

**Allow about 70–100 seconds per run** based on local Mac runs with the dependencies and model cached. First-time downloads and other CPU-intensive tasks can add time. Choose either this command to refresh the files or [`--check` to verify them](#verify-the-submission). Running both executes the notebook twice.

You need [uv](https://docs.astral.sh/uv/), the original `_data/candidate_sales_calls.csv`, and Arial (regular and bold). Set `SALES_CSV` to use a different file path or `MEMO_FONT_DIR` to locate Arial. Matplotlib supplies DejaVu Sans. The offline command requires Python 3.13.18, the pinned packages, and the MiniLM snapshot in your local cache. For a first run with network access, omit `HF_HUB_OFFLINE=1` and `--offline`.

```sh
HF_HUB_OFFLINE=1 uv run --offline --python 3.13.18 \
  --with-requirements requirements.txt python run.py
```

The terminal shows the current code cell and elapsed time, for example `Running cell 28/33 | 45s elapsed`. The timer updates every second. Cell 28 can take tens of seconds while it rescores edited replies. Redirected logs get one line every 10 seconds.

Expect 33 executed code cells, two charts, and an `Updated` or `Verified` message for each file. The runner keeps the previous notebook in `.submission-backups/` when it replaces it. The optional `--update` flag has the same effect as the default command.

The memo reads the objection-switch count from the notebook. The other figures and analysis are part of the [memo template](_eval/build_memo.py). If you change the data or scoring method, review those figures against the notebook before sharing the PDF.

## Verify the submission

Use `--check` to compare the saved notebook outputs and PDF with a fresh run without writing either file. It takes about as long as a refresh. The PDF comparison is byte-for-byte, so different font versions can affect the result.

```sh
HF_HUB_OFFLINE=1 uv run --offline --python 3.13.18 \
  --with-requirements requirements.txt python run.py --check
```

To run the regression tests without executing the notebook, use the test runner.

```sh
uv run --offline --python 3.13.18 --with-requirements requirements.txt \
  python -m unittest _eval/test_runner.py
```
