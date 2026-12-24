# Sales reply reward design

Start with the [two-page brief](Sales_Reply_Reward.pdf) for the reward equation, failure cases, and two-week plan. Use the [executed notebook](Sales_Reply_Analysis.ipynb) to inspect the data checks, reproduce the results, and review the tools and AI assistance used.

**Keep the reward offline.** The learned scorer matched a rule that always picks the longer reply. It also favored repetition and premature signup requests in 17 of 18 tests each.

## What the scorer learns

The dataset contains 15,840 turns from 1,200 calls. One missing first reply leaves 1,199 calls. Taking one reply per call gives each call equal weight. The closing exchange reveals the outcome, so the analysis excludes it, call duration, and the agent's wrap-up label from the model inputs.

Each customer heard only one reply to the first objection. Within each time period, I matched calls with the same normalized objection and at least one shared business need. I treated a receptive response as weak evidence in favor of the preceding reply. Customer intent and agent skill could also explain the difference.

The scorer combines frozen MiniLM embeddings with five reply features. I trained a linear layer on 219 pairs and used 60 validation pairs to select epoch 14. The reward compares a candidate with “I understand” for the same objection. No LLM was fine-tuned.

## Results

The first metric measures agreement with the reaction labels on 67 matched pairs. The signup metrics use all 245 eligible calls from October through December 2025, including 57 signups.

| Method | Pair agreement | Signup ROC AUC | Signup average precision |
|---|---:|---:|---:|
| Longer reply | 70.1% | 0.550 | 0.260 |
| Signup baseline | 47.8% | 0.568 | 0.281 |
| Reaction score | 59.7% | 0.574 | 0.287 |
| Pairwise reward | 70.1% | 0.548 | 0.250 |

On the 25 pairs of similar length, the reward matched 13 reaction labels and the length rule matched 16. The reaction score ranked signups highest, but the paired 95% interval for the difference in ROC AUC between the reward and reaction score spans zero (−0.083 to +0.031). These historical comparisons cannot establish whether a suggestion increases sales.

## Reproduce the analysis

The notebook runs on CPU. The first run needs internet access to download the pinned MiniLM model unless it is already cached.

1. Place the supplied `candidate_sales_calls.csv` beside the notebook or in `_data/`. The notebook also checks `../_data/` in this workspace.
2. In a fresh Python 3.13 environment, install the dependencies with `python -m pip install jupyterlab numpy scipy scikit-learn torch transformers matplotlib ipython`.
3. Open `Sales_Reply_Analysis.ipynb` in JupyterLab and select **Restart Kernel and Run All Cells**.
4. Confirm that section 2 reports a signup baseline ROC AUC of 0.568 and section 8 reports 30.6% agreement across 72 authored stress tests.
