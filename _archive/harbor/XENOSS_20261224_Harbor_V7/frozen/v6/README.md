# Which reply fits the objection?

Read the [two-page memo](submission/Sales_Reply_Reward.pdf) and the [executed notebook](submission/Sales_Reply_Analysis.ipynb). The two files in submission are the complete take-home. The data stays separate.

**Keep the scorer offline.** The four signup coefficients are learned on 954 earlier calls. In 245 later calls the raw score reached 0.564 ROC AUC and 0.262 average precision, up from 0.487 and 0.232 for the retired hand weights. The five-flag baseline reached 0.573 and 0.275. The interval for the improvement includes zero.

The selector checks consent first, prioritizes replies without padding, then topical replies and specific questions, and uses the signup score within that tier. A preference model resolves remaining ties. The selector matched 20 of 35 agreed model choices on reused pairs. The signup score alone matched eight and tied 18.

Start with sections 1–4 for data quality, signals and the signup baseline. Sections 5–8 examine the weakly supervised head. Section 9 defines and tests the complete score. Sections 10–11 show controlled contrasts, reused comparisons and the decision about future training. The last cell discloses tools and assistance.

## Reproduce

From this directory, place the supplied CSV beside the notebook or use the shared repository data folder. Alternatively set SALES_CSV to the file. The pinned encoder snapshot must be cached for an offline run. See the notebook for the exact revision.

```sh
HF_HUB_OFFLINE=1 uv run --offline --python 3.13.18 --with-requirements requirements.txt python run.py
uv run --offline --python 3.13.18 --with-requirements requirements.txt python -m unittest _eval/test_runner.py
uv run --offline --python 3.13.18 --with-requirements requirements.txt --with reportlab python _eval/build_memo.py
```

The first command verifies saved outputs in memory. The last rebuilds the memo and needs Arial and DejaVu Sans. See [validation](VALIDATION.md) for the checks and limits.
