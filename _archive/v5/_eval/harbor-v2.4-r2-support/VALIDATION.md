# Validation and limitations

**The notebook reproduced. Keep the reward offline.** The scorer matched 47 of 67 weak preferences, tying the longer-reply rule. It favored repetition and premature signup requests in 17 of 18 tests each.

## Technical checks

The [runner](run.py) executed all 19 code cells of the [notebook](submission/Sales_Reply_Analysis.ipynb) in a fresh Python 3.13.18 kernel on CPU with the pinned MiniLM snapshot cached and downloads disabled. Output text matched in all 15 cells that print results, and both PNG charts matched byte for byte. The [memo](submission/Sales_Reply_Reward.pdf) has two pages. Page 2 and the notebook’s last cell disclose the tools and AI assistance used.

| Check | Result |
|---|---|
| Data and timing | 15,840 turns in 1,200 calls, with 232 signups. Removing one blank first reply left 1,199 calls. The closing exchange reveals signup. The baseline excludes it, final duration and wrap-up labels. |
| Training | A linear head trained on 219 pairs with the encoder frozen. Validation on 60 pairs selected epoch 14. Turn 9 provided offline supervision. |
| Outcomes | On 245 later calls, signup ROC AUC was 0.568 for logistic regression, 0.574 for the reaction score and 0.548 for the reward. The paired 95% interval for reward minus reaction was −0.083 to +0.031. |
| Failure cases | The scorer preferred the intended reply in 22 of 72 authored comparisons. The proposed repetition and pressure checks do not affect the returned score. |

See the [reproduction instructions](README.md#reproduce-the-analysis) for data locations and dependencies. The runner writes `outputs/Sales_Reply_Analysis.executed.ipynb` and leaves both submitted files unchanged.

## Objection matching

A close string match can reverse a customer’s meaning. For example, “I think the fee isn’t too high for us” used to match the objection “I think the fee is too high for us.” The candidate scorer now declines that comparison.

- **Eight reversal tests.** The notebook checks contracted, uncontracted, and missing negations. Each case must remain unmatched and receive no candidate reward.
- **Supported wording.** All 18 original templates must still match. Additional checks cover “do not,” a curly apostrophe, and a repeated contraction. The matcher abstains on ambiguous spellings such as “dont.”
- **Historical coverage.** The change preserved the mapping of all 1,200 first customer objections. Of these, 40 remained unmatched. The historical signup comparison includes unmatched contexts using the cleaned customer text, while the candidate scorer abstains on them.

Counting negative cues cannot determine their scope in a longer sentence. The tests cover specific failures. They do not measure error rates on new calls.

## Limitations

Customers heard only one reply. The existing comparisons cannot establish sales lift. On 25 similar-length pairs the scorer matched 13 labels and length matched 16. The next useful evidence would come from blinded comparisons on identical histories and tests of missed violations and false blocks on unseen replies.
