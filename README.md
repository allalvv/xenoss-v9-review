# When should the agent ask another question?

Start with the [two-page reward design](submission/Sales_Reply_Reward.pdf). The [executed notebook](submission/Sales_Reply_Analysis.ipynb) contains the data checks and saved results. The study is offline. No LLM was fine-tuned.

For a short walkthrough, compare the export and search questions in section 12. Section 13 checks customer refusals. Section 14 asks what a logged reply adds to signup prediction beyond buyer history. Section 15 tests reversals and abstention on a separate set of authored questions. Sections 3–11 explain why the learned comparators do not settle the choice.

## What changed my decision

The five reply flags moved signup AUC from 0.485 to 0.522 when added to buyer history. The interval for that difference includes zero. A simpler model using just those flags reached 0.573. Even a strong signup model would only describe the answers that agents actually gave.

A more direct test changes the concern while keeping both questions fixed. The proposed rule got 22 of 24 familiar choices right and left two unresolved. Simple similarity to the extracted concern got all 24. With indirect wording on eight additional cases, the rule got one right, chose incorrectly twice and withheld five. I would keep the screen, test simple alternatives with human reviewers and hold training. See [validation and limitations](VALIDATION.md) for what each comparison measures.

## Reproduce the analysis

From the repository root, use [uv](https://docs.astral.sh/uv/) to run all 40 code cells in a fresh kernel. The runner looks for `_data/candidate_sales_calls.csv`. You can also place the file beside the notebook or set `SALES_CSV` to its path. The first run downloads the pinned dependencies and MiniLM snapshot unless they are already cached.

### Verify the submission

Use `--check` to compare the saved text, both charts and the two-page PDF without changing either file in [submission/](submission/). The terminal shows the current code cell and elapsed time. Chart rendering may vary by platform.

```sh
uv run --python 3.13.18 --with-requirements requirements.txt python -B run.py --check
```

With the dependencies and encoder cached, you can run the same check offline.

```sh
HF_HUB_OFFLINE=1 MPLBACKEND=Agg TOKENIZERS_PARALLELISM=false uv run --offline --python 3.13.18 --with-requirements requirements.txt python -B run.py --check
```

### Refresh the notebook and PDF

Omit `--check` to update the submission. The runner keeps the previous notebook in `.submission-backups/` when it replaces it. The optional `--update` flag has the same effect.

```sh
uv run --python 3.13.18 --with-requirements requirements.txt python -B run.py
```

The [memo template](_eval/build_memo.py) checks the screening totals, the change in signup AUC and the indirect wording results before rendering. The narrative and figures are fixed. Review them if you change the data or scoring method.

## Inspect one choice

After running the notebook, try this fictional example.

```python
history = ["We need faster exports. Search is fine.", "We already use another provider for this."]
options = ["Which export delays affect your current setup?", "Which search delays affect your current setup?"]
print(choose_pair(history, options))
print(pair_reward(history, options))
```

The first call explains the choice. The second returns two audit values and a flag indicating whether to use the pair for preference learning. A trusted host supplies any confirmed stop, permissions and verified offers. Generated text must never set those fields.

## Runner tests

Run the regression tests from the repository root without executing the notebook.

```sh
uv run --python 3.13.18 --with-requirements requirements.txt python -B -m unittest _eval/test_runner.py
```
