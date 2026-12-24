# Validation and limitations

**The notebook reproduced. Keep the reward offline.** The scorer matched 47 of 67 weak preferences, tying the longer-reply rule. It favored repetition and premature signup requests in 17 of 18 tests each.

## Technical checks

The [runner](run.py) executed all 20 code cells of the [notebook](submission/Sales_Reply_Analysis.ipynb) in a fresh Python 3.13.18 kernel on CPU with encrypted kernel transport required. The pinned MiniLM snapshot was cached and downloads were disabled. Output text matched in all 16 cells that print results, and both PNG charts matched byte for byte. The [memo](submission/Sales_Reply_Reward.pdf) has two pages. Page 2 and the notebook’s last cell disclose the tools and AI assistance used.

| Check | Result |
|---|---|
| Data and timing | 15,840 turns in 1,200 calls, with 232 signups. Removing one blank first reply left 1,199 calls. The closing exchange reveals signup. The baseline excludes it, final duration and wrap-up labels. |
| Training | A linear head trained on 219 pairs with the encoder frozen. Validation on 60 pairs selected epoch 14. Turn 9 provided offline supervision. |
| Outcomes | On 245 later calls, signup ROC AUC was 0.568 for logistic regression, 0.574 for the reaction score and 0.548 for the reward. The paired 95% interval for reward minus reaction was −0.083 to +0.031. |
| Reaction and signup | Of the 67 matched pairs, 27 had one signup. The receptive customer converted in 22 of those pairs. The reward ranked the converted call higher in 15. The length rule earned 14 points with half credit for ties. |
| Coverage | The scorer supported 238 of 245 test objections. On those calls the reward’s signup ROC AUC was 0.550. |
| Failure cases | The scorer preferred the intended reply in 22 of 72 authored comparisons. The proposed repetition and pressure checks do not affect the returned score. |

See the [reproduction instructions](README.md#reproduce-the-analysis) for data locations and dependencies. The runner writes `outputs/Sales_Reply_Analysis.executed.ipynb` and leaves both submitted files unchanged.

## Reply feature tests

Section 3 checks all five flags on 24 authored replies in both the signup baseline and the pairwise scorer. Both paths passed all 24 cases. Two additional checks cover a partial word in customer history and a partial word in a reply about a bank.

| What the rule checks | Expected behavior |
|---|---|
| Local negation | “I don’t fully understand” receives no acknowledgment. A later “I hear you” can still count. |
| Whole words | “Fee” and “fees” match a price objection. “Coffee” and “feedback” do not. |
| Other sales signals | “Show documents” is not a discovery question. “Send advice” does not match “send a.” “Great productivity” does not match “great product.” |

The revised rules preserved all five flags for all 1,199 historical replies in both models. The 72 stress comparisons also retained their original flags. The authored cases target known errors. They cannot establish accuracy on unseen phrasing, sarcasm or longer negations.

## Objection matching

A close string match can reverse a customer’s meaning. For example, “I think the fee isn’t too high for us” used to match the objection “I think the fee is too high for us.” The candidate scorer now declines that comparison.

- **16 abstention tests.** The notebook checks reversals, including “hasnt,” “havent,” and “hadnt,” and misplaced apostrophes such as `dont'`. Each case must remain unmatched and receive no candidate reward.
- **Supported wording.** All 18 original templates still match. The matcher recognizes “do not,” “don’t,” and “dont” as negative cues and counts a repeated “don't don't” once.
- **Historical coverage.** The change preserved the mapping of all 1,200 first customer objections. Of these, 40 remained unmatched. The historical signup comparison includes unmatched contexts using the cleaned customer text, while the candidate scorer abstains on them.

Counting negative cues cannot determine their scope in a longer sentence. The tests cover specific failures. They do not measure error rates on new calls.

## Limitations

Customers heard only one reply. The existing comparisons cannot establish sales lift. On 25 similar-length pairs the scorer matched 13 labels and length matched 16. The [pilot criteria](README.md#what-would-justify-a-pilot) require new, blinded comparisons on identical histories and separate tests for missed violations and false blocks. The current results do not establish that the criteria have been met.
