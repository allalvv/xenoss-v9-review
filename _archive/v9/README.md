# When should the agent ask another question?

Start with the [two-page reward design](submission/Sales_Reply_Reward.pdf). The [executed notebook](submission/Sales_Reply_Analysis.ipynb) contains the data checks and saved results. The study is offline. No LLM was fine-tuned.

For a short walkthrough, compare the export and search questions in section 12. Section 13 checks customer refusals. Section 14 asks what a logged reply adds to signup prediction beyond buyer history. Section 15 tests reversals and abstention on a separate set of authored questions. Sections 3–11 explain why the learned comparators do not settle the choice.

**Contents**

- [What changed my decision](#what-changed-my-decision)
- [Reproduce the analysis](#reproduce-the-analysis)
- [Inspect one choice](#inspect-one-choice)
- [Practice review](#practice-review)
- [Archive checks](#archive-checks)

## What changed my decision

The five reply flags moved signup AUC from 0.485 to 0.522 when added to buyer history. The interval for that difference includes zero. A simpler model using just those flags reached 0.573. Even a strong signup model would only describe the answers that agents actually gave.

A more direct test changes the concern while keeping both questions fixed. The proposed rule got 22 of 24 familiar choices right and left two unresolved. Simple similarity to the extracted concern got all 24. With indirect wording on eight additional cases, the rule got one right, chose incorrectly twice and withheld five. I would keep the screen, test simple alternatives with human reviewers and hold training. See [validation and limitations](VALIDATION.md) for what each comparison measures.

## Reproduce the analysis

Run from this directory. The runner finds `candidate_sales_calls.csv` in [the repository data folder](../../_data/). You can also place it beside the notebook or set `SALES_CSV` to its path. The first run needs access to the pinned Python dependencies and the frozen MiniLM snapshot unless they are already cached.

```sh
uv run --python 3.13.18 --with-requirements requirements.txt python -B run.py
```

With dependencies and the encoder cached, use the offline command.

```sh
HF_HUB_OFFLINE=1 MPLBACKEND=Agg TOKENIZERS_PARALLELISM=false uv run --offline --python 3.13.18 --with-requirements requirements.txt python -B run.py
```

The runner compares text and chart outputs in memory and leaves the notebook unchanged. Chart rendering may vary by platform.

## Inspect one choice

After running the notebook, try this fictional example.

```python
history = ["We need faster exports. Search is fine.", "We already use another provider for this."]
options = ["Which export delays affect your current setup?", "Which search delays affect your current setup?"]
print(choose_pair(history, options))
print(pair_reward(history, options))
```

The first call explains the choice. The second returns two audit values and a flag indicating whether to use the pair for preference learning. A trusted host supplies any confirmed stop, permissions and verified offers. Generated text must never set those fields.

## Practice review

This directory preserves the [post-fix V9 submission](submission/). The [review timeline](VALIDATION.md#what-the-practice-review-established) identifies the files used at each stage. The rerun used the [revised root submission](../harbor/XENOSS_20261224_Committee_V9_Refresh/reviewed/V9.zip) from commit `e7c1c4d`.

In the [blind committee rerun](../harbor/XENOSS_20261224_Committee_V9_Refresh/Comparison.md), three of four simulated reviewers chose the revised V9 memo for one walkthrough slot. The data scientist preferred V5 Context because it checked its proposed score against logged signups. V9’s signup tests cover the comparators. The final rule still needs [fresh human comparisons](VALIDATION.md#decision-criteria) on two replies to the same buyer.

## Archive checks

The [submission folder](submission/) contains the notebook and the two-page memo. Run these commands from `_archive/v9/` to test the runner and rebuild the PDF. The second command replaces the local memo.

```sh
uv run --python 3.13.18 --with-requirements requirements.txt python -B -m unittest _eval/test_runner.py
uv run --python 3.13.18 --with-requirements requirements.txt --with reportlab python -B _eval/build_memo.py
```
