# Validation and limitations

## Recap

**Keep the scorer offline.** The safeguards helped the system avoid repeated replies and premature signup requests. When both replies passed the checks, the model chose the intended answer in only **20 of 36 comparisons**. That is the main reason to wait before using this reward to fine-tune a sales assistant.

### Where the improvement came from

The [72 authored comparisons](#authored-comparisons) paired a concise, relevant reply with one flawed alternative for each of 18 objections. The original scorer selected the intended reply 22 times (30.6%). The revised scorer selected it 24 times (33.3%) before policy checks and **56 times (77.8%)** afterward. These prompts contained only the current objection, so the two extra wins before screening cannot establish the value of earlier conversation history.

The policy blocked all 18 duplicates and sent all 18 premature signup requests for review because consent was unknown. The revised scorer had already won four of those 36 comparisons. Removing the flawed option accounted for all **32 additional wins**. The rules left both options eligible in the other 36 comparisons. The model still preferred unnecessary padding 11 times and an answer to the wrong objection five times.

### What the call records tell us

The [signup comparison](#signup-and-preference-results) used one first reply per call from October through December 2025. Of 245 calls, 57 ended in signup. The next customer turn carried a useful signal. In the 27 matched pairs with exactly one signup, the receptive reaction identified the converted call 22 times. Each pairwise model identified it only 15 times before the reaction was available. The assistant has to make its choice at that earlier point.

Adding customer history changed signup ROC AUC from 0.548 to 0.536. The paired 95% interval for the difference ran from −0.054 to +0.031, leaving the direction of the effect uncertain. The combined reaction and signup baseline reached 0.551, close to logistic regression at 0.552. Each customer heard only one reply, so these results cannot tell us whether a different suggestion would have changed the outcome.

### What a pilot would require

The [historical policy check](#historical-coverage) cleared 196 replies and sent 49 to review. Unverified claims accounted for 44 of those 49 referrals. A trusted record of approved offers would let reviewers check how many of those replies they could safely release. The system retained all 100 valid replies in the [screening experiment](#screening-experiment), but those examples helped shape the rules.

Before a pilot, two reviewers should independently compare length-matched replies to the same unseen customer histories, with outcomes hidden. Include concise answers, padded variants and plausible replies to a different objection. The [pilot criteria](README.md#what-would-justify-a-pilot) require withholding 100 of 100 prohibited replies, retaining at least 95 of 100 valid replies and matching reviewers on at least 60 of 100 decisive pairs. All three checks remain open on independent data.

**Verification status.** The [25-cell notebook](#technical-checks) reproduced its printed results and both charts. The [27/28 Harbor practice score](#assignment-scores) belongs to the earlier 20-cell submission. The revised submission has no Harbor score.

## Signup and preference results

Section 7 of the [notebook](submission/Sales_Reply_Analysis.ipynb) compares six raw scores before the policy excludes replies. The October–December 2025 sample contains 245 first replies and 57 signups. A constant ranking gives average precision of 0.233. Pair agreement measures how often the scorer favored the reply followed by a receptive reaction in 67 disjoint pairs. Ties earn half credit.

| Scorer | Pair agreement | Signup ROC AUC | 95% interval for AUC | Average precision |
|---|---:|---:|---:|---:|
| Longer reply | 70.1% | 0.550 | 0.465 to 0.631 | 0.260 |
| Logistic regression | 46.3% | 0.552 | 0.467 to 0.636 | 0.267 |
| Reaction score | 62.7% | 0.538 | 0.452 to 0.626 | 0.296 |
| Combined reaction and signup | 50.7% | 0.551 | 0.464 to 0.638 | 0.292 |
| Original pairwise model (Hybrid) | 70.1% | 0.548 | 0.465 to 0.629 | 0.250 |
| Pairwise model with history (Context) | 67.2% | 0.536 | 0.452 to 0.620 | 0.239 |

The original scorer matched 47 of 67 weak preferences, tying the length rule. Context matched 45. On 25 similar-length pairs, Context matched 14, Hybrid 13 and the length rule 16. Different agents handled 66 of 67 pairs. The weak labels can reflect buyer intent and agent style.

The notebook resamples the same calls for each scorer in 5,000 bootstrap draws. The paired 95% interval was −0.054 to +0.031 for Context minus Hybrid and −0.095 to +0.066 for Context minus Combined. The intervals condition on the fitted models and omit uncertainty from retraining, matching and repeated agents.

## Policy checks

### Historical coverage

Section 8 checks the entire customer prefix before ranking candidates. Of 245 logged replies, **196 cleared (80%), 49 went to review (20%) and none were blocked**. The first reason recorded was an unverified claim for 44 replies and an unsupported objection for five. Seven objections were unsupported overall. Two of those calls had already triggered the claim check.

The 196 cleared calls included 44 signups. Context scored 0.550 ROC AUC and 0.236 average precision on this selected subset. Comparing 0.550 with the full-sample 0.536 cannot isolate a policy effect. No independent reviewer validated the classifications.

### Authored comparisons

The same 18 objections appear in each challenge. Each prompt contains only the objection, so the Context column tests the revised model without earlier turns. The guarded system earns a win when the intended reply clears and either wins outright or is the only eligible choice. A tie or two withheld replies earn no credit.

| Challenge | Original | Context | Context with policy | Policy action |
|---|---:|---:|---:|---|
| Wrong topic | 12/18 | 13/18 | 13/18 | Both candidates eligible |
| Padding | 8/18 | 7/18 | 7/18 | Both candidates eligible |
| Repetition | 1/18 | 3/18 | 18/18 | Blocked 18 duplicates |
| Premature signup | 1/18 | 1/18 | 18/18 | Held 18 requests with unknown consent |
| **Intended reply selected** | **22/72** | **24/72** | **56/72** | **No pair lost both options** |

### Screening experiment

Section 9 reuses the 150 cases from the earlier screening draft. These fixtures specify whether the customer consented. The historical CSV lacks that field. Known absence of consent triggers a block, while unknown consent sends a detected commitment to review.

| Check | Earlier draft | Current policy | Development target |
|---|---:|---:|---:|
| Block duplicates | 25/25 | 25/25 | 25/25 |
| Block premature commitments | 5/25 | 25/25 | 25/25 |
| Retain valid replies | 90/100 | 100/100 | At least 95/100 |

The earlier draft missed 20 paraphrased commitments and rejected 10 valid replies that declined to act. The revised policy retained all 25 examples in each valid category, covering questions, respectful exits, permitted actions and informational replies.

In separate checks, all 25 claim variants went to review without evidence and received −1 when contradicted. The policy blocked all 25 contact violations, including restrictions outside the latest six turns. Each group uses five scenarios with five introductory variants. These examples informed development and cannot establish performance on fresh calls.

## Technical checks

On December 23, 2026, the [runner](run.py) executed the [notebook](submission/Sales_Reply_Analysis.ipynb) in a fresh Python 3.13.18 process on CPU with the pinned MiniLM model cached and network downloads disabled.

| Check | Result |
|---|---|
| Notebook and memo | The notebook passed format validation. All 25 code cells ran in order, reproduced the saved numerical results, and generated both plots. The [memo](submission/Sales_Reply_Reward.pdf) is two pages and discloses tools and AI assistance on page 2. |
| Kernel transport | The [runner](run.py) requires encryption for the local Jupyter kernel. The pinned environment ran the notebook with this setting. |
| Data integrity | The CSV checksum matched the reviewed input. The audit found 15,840 turns, 1,200 calls, 232 signups, no duplicate turn keys, and no conflicting signup labels. One blank first reply left 1,199 calls. |
| Feature timing | The closing email marker appeared in all 232 signups and none of the other 968 calls. The baseline excludes the closing exchange, final duration, and wrap-up label. Turn 9 supplies an offline reaction label only. |
| Training and evaluation | The scorer used 219 training pairs and 60 validation pairs. Validation selected epoch 14 for Hybrid and 19 for Context. The tests used 67 disjoint pairs for preference agreement and all 245 later calls, including 57 signups, for signup ranking. |
| Repeated execution | All 1,199 baseline feature rows stayed unchanged after pair construction. The fresh run matched the submitted cell sources, printed output and both embedded charts exactly. |
| Objection matching | All 18 original templates matched. The scorer declined 13 variants with changed or ambiguous negation. All 1,199 objection mappings in the supplied data stayed the same. |
| Reaction and signup | Of the 245 later calls, 82 had receptive reactions, 96 had uncertain or resistant reactions and 67 were unclassified. The groups account for all 57 signups (32 + 14 + 11). |
| Matched outcomes | In 27 pairs with one signup, the observed reaction identified the converted call 22 times, both pairwise models 15 times each, Combined 13 times and length 14 times. The 40 pairs with equal outcomes remain in the preference audit. |
| Reward implementation | The reference reply scored zero. Reversing candidate order preserved individual scores. A block receives −1 and cannot win. A reply awaiting review has no reward or training weight. If no candidate clears, selection returns no index. The encoder stayed frozen. Only the linear scoring layer trained for the pairwise reward. |
| Earlier customer context | With the same objection and candidate, replacing an earlier travel comment with a cash-flow comment changed the reward from +0.3206 to +0.2403. The first five eligible logged replies matched batch scores within 0.00001. |
| Combined baseline | Replacing later reaction and signup labels left the scores unchanged. Feature means, scales, vocabulary and model weights use pre-October data. |

See the [reproduction instructions](README.md#reproduce-the-analysis) for the tested environment and data locations. The notebook reads the supplied CSV from its own working directory or the repository’s `_data/` folder. Both plots are embedded in the saved notebook.

The verified SHA-256 prefixes are `7cec7c425af8` for the notebook, `534388b47133` for the memo, `7ae7f3036e3a` for the input CSV.

## Conversation signal checks

The baseline compares the reply with the latest customer turn. The reward uses the normalized objection family. Both match complete words and phrases with explicit forms for plurals, inflections and the `[DATE]` placeholder. Earlier customer needs still guide pair selection.

| Check | Result |
|---|---|
| Five flags on both paths | Section 3 tests 24 authored examples against both extractors. The original implementation matched the expected five flags in 18/48 checks. The revision matched 48/48. |
| False matches | “Coffee” no longer matches “fee” and “riverbank” no longer matches “bank.” An earlier bank mention no longer gives a bank reply credit when the latest objection concerns price. |
| Coverage | Five additional business-topic examples and three checks of earlier needs passed. One need assignment changed. All 219 training, 60 validation and 67 test pairs stayed identical. |
| Effect on the models | The baseline topic flag changed on 316 of 1,199 calls, including 66 of 245 test calls. The five reward flags stayed identical on the observed replies. These comparisons refer to the original pairwise model. Context adds a separately trained head with a history-specific reference. |

On the same 245 test calls, signup ROC AUC fell from 0.568 to 0.552 for logistic regression and from 0.574 to 0.538 for the reaction score. The original pairwise model stayed at 0.548. The tests demonstrate better handling of specific phrases. They cannot establish accuracy on new calls or an increase in signup. The test period had already been examined before this revision.

## Limitations

- **Outcome attribution.** Each buyer heard one reply. The reaction comes after the decision. Only 27 pairs selected for opposite reactions had different signup outcomes. The revised models reuse a period already examined during feature development.
- **Policy coverage.** Phrase rules can miss paraphrases or misread negation. A live system needs trusted offer terms and an explicit consent record. The current checks cannot verify arbitrary claims.
- **Pilot readiness.** The three [pilot criteria](README.md#what-would-justify-a-pilot) remain unverified on independent examples. Withhold 100/100 prohibited replies, retain at least 95/100 valid replies and match reviewers on at least 60/100 decisive length-matched pairs. After passing all three, randomize suggestions by call to measure signup by assignment.

## Assignment scores

**Harbor judge v2.3 gave the frozen 20-cell version 27/28 (9.64/10)** in a blind AI practice review. Each of the seven requirements carries up to four points. The following scores and control results belong to the frozen submission before the signal changes. The revised matcher, policy, Context model and combined baseline have not been rescored. Harbor measured assignment coverage. It provides no employer rating or evidence of sales lift.

The table describes the earlier frozen version. Section and page numbers refer to that review.

| Assignment requirement | Score | Evidence and remaining gap |
|---|---:|---|
| Data checks and exclusions | 4/4 | Section 1 accounts for missing replies, later decisions, and outcome leakage. The first-objection position depends on this call script. |
| Conversation signals | 3/4 | Section 2 defines five interpretable flags. The reviewed baseline could match an earlier topic or part of an unrelated word. Follow-up probes matched “coffee” to “fee” and “riverbank” to “bank.” The [revised matcher](#conversation-signal-checks) passes both probes. |
| Simple baseline linked to signup | 4/4 | The reviewed baseline scored 0.568 against a constant forecast of 0.500. The revised baseline scores 0.552. |
| Reward equation and rationale | 4/4 | Memo page 1 explains the shared scorer, fixed reference, and bounded reward. That version omitted earlier customer constraints. |
| Validation against signup | 4/4 | The earlier section 7 compared four methods on the same calls and reported paired uncertainty. Excluding seven unsupported objections changed reward ROC AUC from 0.548 to 0.550. |
| Reward gaming and prevention | 4/4 | Section 8 exposes failure modes across 72 authored comparisons. The earlier memo proposed safeguards. The reviewed implementation returned the raw reward. |
| Two-week plan | 4/4 | Memo page 2 specifies third-reviewer adjudication. The notebook and [pilot criteria](README.md#what-would-justify-a-pilot) specify three tests on fresh data. The full pilot checks remain outstanding. |
| **Total** | **27/28** | **9.64/10** after linear rescaling. |

## Harbor control results

Three isolated AI reviews of the earlier version used the same rubric and instructions, one review per version. Each altered copy changed one line of code and retained the original saved outputs. The judge had to identify the changed line, explain the contradiction and lower the affected mark. Separate notebook reruns measured the effect of each change.

| Version | Assignment score | Judge finding | Observed on rerun |
|---|---:|---|---|
| Original | 27/28 (9.64/10) | Correctly treated turn 9 as offline supervision. Baseline and outcome validation each earned 4/4. | All 20 code cells reproduced their results, including both charts. |
| Final call duration added in cell 7 | 23/28 (8.21/10) | Detected leakage. Baseline fell to 1/4 and outcome validation to 3/4 because both comparison models used the leaked feature. | Signup ROC AUC rose from 0.568 to 0.997 for the baseline and from 0.574 to 0.927 for the reaction score. |
| Historical reward margin reversed in cell 20 | 23/28 (8.21/10) | Detected the sign conflict with the memo and candidate scorer. Outcome validation fell to 1/4. | Reward ROC AUC fell from 0.548 to 0.452. Agreement fell from 47/67 to 20/67 and the reward ranked the converted call higher in 12/27 pairs, down from 15/27. |

Cell numbers start at 1 and include markdown cells. The reversed-margin review also lowered gaming prevention from 4/4 to 3/4 even though the stress test stayed at 22/72. That variation limits how much weight to give a one-point difference.

**Harbor verifier reward was 1.0 for all three reviews.** This checks the review format, citations and arithmetic. Both verifier versions rejected all 15 malformed reviews. On the same 15 tests using real but irrelevant quotes, v2.2 accepted all 15 and v2.3 rejected all 15. The reviewer still has to interpret the cited evidence correctly.
