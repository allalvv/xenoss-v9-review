# Which reply fits the objection?

Read the [two-page memo](submission/Sales_Reply_Reward.pdf) and the [executed notebook](submission/Sales_Reply_Analysis.ipynb). The two files in submission are the complete take-home. The data stays separate.

**Keep the scorer offline.** The rules respond to familiar objection switches. On new equal-length pairs the score matched 20 of 35 agreed model choices. The learned component alone matched 19. Removing a pair with a repeated reply leaves both at 19 of 34. On the 245 later calls the composite ranked signups at ROC AUC 0.487. The simple logistic baseline reached 0.573.

Start with sections 1–4 for data quality, signals and the signup baseline. Sections 5–8 examine the weakly supervised head. Section 9 defines and tests the complete score. Sections 10–11 show controlled contrasts, new comparisons and the decision about future training. The last cell discloses tools and assistance.

## Reproduce

From this directory, place the supplied CSV beside the notebook or use the shared repository data folder. Alternatively set SALES_CSV to the file. The pinned encoder snapshot must be cached for an offline run. See the notebook for the exact revision.

```sh
HF_HUB_OFFLINE=1 uv run --offline --python 3.13.18 --with-requirements requirements.txt python run.py
uv run --offline --python 3.13.18 --with-requirements requirements.txt python -m unittest _eval/test_runner.py
uv run --offline --python 3.13.18 --with-requirements requirements.txt --with reportlab python _eval/build_memo.py
```

The first command verifies saved outputs in memory. The last rebuilds the memo and needs Arial and DejaVu Sans. See [validation](VALIDATION.md) for the checks and limits.
