# Validation and limitations

**The analysis reproduced. Keep the reward offline.** The scorer matched 47 of 67 customer-reaction labels, tying a rule that picks the longer reply. It also favored repetition and premature signup requests in 17 of 18 tests each.

## Technical checks

The December 23, 2026 check ran the [notebook](submission/Sales_Reply_Analysis.ipynb) in a fresh Python 3.13.18 process on CPU with the pinned MiniLM model cached and network downloads disabled.

| Check | Result |
|---|---|
| Notebook and memo | The notebook passed format validation. All 20 code cells ran in order, reproduced the saved numerical results, and generated both plots. The [memo](submission/Sales_Reply_Reward.pdf) is two pages and discloses tools and AI assistance on page 2. |
| Kernel transport | The [runner](run.py) requires encryption for the local Jupyter kernel. The pinned environment ran the notebook with this setting. |
| Data integrity | The CSV checksum matched the reviewed input. The audit found 15,840 turns, 1,200 calls, 232 signups, no duplicate turn keys, and no conflicting signup labels. One blank first reply left 1,199 calls. |
| Feature timing | The closing email marker appeared in all 232 signups and none of the other 968 calls. The baseline excludes the closing exchange, final duration, and wrap-up label. Turn 9 supplies an offline reaction label only. |
| Training and evaluation | The scorer used 219 training pairs and 60 validation pairs. Validation selected epoch 14. The tests used 67 disjoint pairs for preference agreement and all 245 later calls, including 57 signups, for signup ranking. |
| Repeated execution | Recomputing the baseline after building the preference data preserved all 1,199 feature rows. Rerunning the baseline and reaction models reproduced their predictions exactly. |
| Objection matching | All 18 original templates matched. The scorer declined 13 variants with changed or ambiguous negation. All 1,199 objection mappings in the supplied data stayed the same. |
| Reaction and signup | Of the 245 later calls, 82 had receptive reactions, 96 had uncertain or resistant reactions and 67 were unclassified. The groups account for all 57 signups (32 + 14 + 11). |
| Matched outcomes | In 27 pairs with one signup, the observed reaction identified the converted call 22 times, the reward 15 times and length 14 times. The 40 pairs with equal outcomes remain in the preference audit. |
| Reward implementation | The reference reply scored zero. Swapping the two candidates reversed their score difference. The encoder stayed frozen. Only the linear scoring layer trained for the pairwise reward. |

See the [reproduction instructions](README.md#reproduce-the-analysis) for the tested environment and data locations. The notebook reads the supplied CSV from its own working directory or the repository’s `_data/` folder. Both plots are embedded in the saved notebook.

## Assignment coverage

Section numbers refer to the [notebook](submission/Sales_Reply_Analysis.ipynb). Page numbers refer to the [memo](submission/Sales_Reply_Reward.pdf).

| Assignment requirement | Evidence and remaining gap |
|---|---|
| Data checks and exclusions | Section 1 accounts for missing replies, later decisions, and outcome leakage. The first-objection position depends on this call script. |
| Conversation signals | Section 2 defines five interpretable flags. Substring matches can credit an unrelated word or an earlier topic. The accuracy of each flag remains unmeasured. |
| Simple baseline linked to signup | Section 2 compares logistic regression with a constant forecast on later calls. Signup ROC AUC rose from 0.500 to 0.568. |
| Reward equation and rationale | Memo page 1 explains the shared scorer, fixed reference, and bounded reward. The normalized objection omits earlier customer constraints. |
| Validation against signup | Section 7 compares all four methods on the same calls and reports paired uncertainty. Excluding seven unsupported objections changed reward ROC AUC from 0.548 to 0.550. |
| Reward gaming and prevention | Section 8 exposes failure modes across 72 authored comparisons. Memo page 2 proposes safeguards. The implementation still returns the raw reward. |
| Two-week plan | Memo page 2 specifies third-reviewer adjudication. The notebook and [pilot criteria](README.md#what-would-justify-a-pilot) specify three tests on fresh data. None has been run yet. |

## Limitations

- **Preference quality.** Each customer heard only one reply. Different agents handled 66 of 67 test pairs. On the 25 similar-length pairs, the scorer matched 13 reaction labels and the length rule matched 16. Blinded human comparisons on identical histories would help separate reply quality from agent and length effects.
- **Business impact.** Signup ROC AUC was 0.548 for the reward and 0.574 for the reaction score. The paired 95% interval for the difference was −0.083 to +0.031. Earlier phrase exploration included the evaluation calls. Fresh calls and a randomized pilot are needed to measure the effect of showing suggestions.
- **Safeguards.** The raw scorer chose the intended reply in 22 of 72 tests. The proposed checks require blocking 100/100 prohibited replies, retaining at least 95/100 valid replies and matching reviewers on at least 60/100 length-matched pairs. The current tests cannot establish those results. The supplied data lack a reliable consent state. A live system would need to track consent and abstain when uncertain.
- **Scope.** The three reaction groups reflect what happened after the reply. The 27 pairs with different signup outcomes were drawn from pairs selected for opposite reactions. Their small size and selection limit generalization. The observed reaction is unavailable at the point of recommendation.
