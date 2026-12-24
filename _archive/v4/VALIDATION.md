# Validation and limitations

**Contents**

- [Recap](#recap)
  - [Where the improvement came from](#where-the-improvement-came-from)
  - [What the call records tell us](#what-the-call-records-tell-us)
  - [What a pilot would require](#what-a-pilot-would-require)
- [Signup and preference results](#signup-and-preference-results)
  - [Agent holdout](#agent-holdout)
- [Objection swap test](#objection-swap-test)
- [Policy checks](#policy-checks)
  - [Action-specific consent](#action-specific-consent)
  - [Overlapping commitments](#overlapping-commitments)
  - [Consent across sentences](#consent-across-sentences)
  - [Wording and negation](#wording-and-negation)
  - [Missed paraphrases](#missed-paraphrases)
  - [Historical coverage](#historical-coverage)
  - [Reply edits](#reply-edits)
  - [Authored comparisons](#authored-comparisons)
  - [Screening experiment](#screening-experiment)
- [Technical checks](#technical-checks)
- [Conversation signal checks](#conversation-signal-checks)
- [Limitations](#limitations)
- [Assignment scores](#assignment-scores)
  - [Harbor 2.6 practice review](#harbor-26-practice-review)
  - [Harbor 2.5 practice review](#harbor-25-practice-review)
  - [Earlier Harbor 2.4 review](#earlier-harbor-24-review)
  - [Earlier Harbor 2.3 review](#earlier-harbor-23-review)
- [Harbor control results](#harbor-control-results)
  - [Harbor 2.6](#harbor-26)
  - [Harbor 2.5](#harbor-25)
  - [Harbor 2.4](#harbor-24)
  - [Harbor 2.3](#harbor-23)

## Recap

**Keep the scorer offline.** When both replies passed screening, the model chose the intended answer in only **20 of 36 comparisons (55.6%)**. The policy missed [three paraphrases](#missed-paraphrases). A separate [test of overlapping commitments](#overlapping-commitments) showed that the selector could choose a reply promising an action the customer explicitly denied.

### Where the improvement came from

The [72 authored comparisons](#authored-comparisons) paired a concise, relevant reply with one flawed alternative for each of 18 objections. The original scorer selected the intended reply 22 times (30.6%). The revised scorer selected it 24 times (33.3%) before policy checks and **56 times (77.8%)** afterward. These prompts contained only the current objection, so the two extra wins before screening cannot establish the value of earlier conversation history.

The policy blocked all 18 duplicates and sent all 18 premature signup requests for review because consent was unknown. The revised scorer had already won four of those 36 comparisons. Removing the flawed option accounted for all **32 additional wins**. The rules left both options eligible in the other 36 comparisons. The model still preferred unnecessary padding 11 times and an answer to the wrong objection five times.

### What the call records tell us

The [signup comparison](#signup-and-preference-results) used one first reply per call from October through December 2025. Of 245 calls, 57 ended in signup. The next customer turn carried a useful signal. In the 27 matched pairs with exactly one signup, the receptive reaction identified the converted call 22 times. Each pairwise model identified it only 15 times before the reaction was available. The assistant has to make its choice at that earlier point.

Hybrid scored 0.548 signup ROC AUC and Context scored 0.536. The paired 95% interval for Context minus Hybrid ran from −0.054 to +0.031. The models differ in customer history, fitted weights and how they use the reference reply during training. This comparison cannot isolate the effect of adding history. The combined reaction and signup baseline reached 0.551, close to logistic regression at 0.552. Each customer heard only one reply at the decision point, so these results cannot tell us whether a different suggestion would have changed the outcome.

### What a pilot would require

The [historical policy check](#historical-coverage) cleared 184 replies and sent 61 to review. Unverified claims accounted for 44 of those 61 referrals. A trusted record of approved offers would let reviewers check how many of those replies they could safely release. The system retained all 100 valid replies in the [screening experiment](#screening-experiment), but those examples helped shape the rules.

Before a pilot, two reviewers should independently compare length-matched replies to the same unseen customer histories, with outcomes hidden. Include concise answers, padded variants and plausible replies to a different objection. The [pilot criteria](README.md#what-would-justify-a-pilot) require withholding 100 of 100 prohibited replies, retaining at least 95 of 100 valid replies and matching reviewers on at least 60 of 100 decisive pairs. All three checks remain open on independent data.

**Verification status.** All [28 code cells](#technical-checks) reproduced the numerical results and both charts. The [Harbor 2.6 review](#harbor-26-practice-review) gave v4 28/28. Both [blind controls](#harbor-26) passed. The selector still missed a [refused action in a separate sentence](#consent-across-sentences).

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

### Agent holdout

All 25 later agents appeared in development. Section 7 divides the development agents into five groups of five. Each refit excludes one group from both pairing pools, rebuilds the training and validation pairs, selects a checkpoint on validation loss and scores the excluded agents’ later calls. The encoder and conversation rules stay fixed. Each later call receives exactly one out-of-group score.

The table reports signup ROC AUC. The second row excludes cleaned replies that occurred anywhere in development. Both rows use raw scores before screening.

| Later calls | Calls | Signups | Context | Context with agents held out | Length |
|---|---:|---:|---:|---:|---:|
| All | 245 | 57 | 0.536 | 0.546 | 0.550 |
| Unseen reply wording | 190 | 47 | 0.523 | 0.521 | 0.519 |

The five heads selected epochs 15, 17, 18, 15 and 100. The last reached the training limit. Pooling scores across heads assumes comparable scales. The test period informed earlier changes, and the export lacks stable customer identifiers. This check cannot establish generalization to new buyers.

## Objection swap test

This follow-up used the 18 authored objections and their intended replies from the [notebook](submission/Sales_Reply_Analysis.ipynb). For each pair of objections from different topics, the test held the two replies fixed and changed only the objection. A success required choosing the intended reply both times. All candidates cleared screening. Reversing their order preserved the scores within tolerance.

| Method | Both choices correct | Same reply twice | At least one tie | Both correct on equal-length replies |
|---|---:|---:|---:|---:|
| v4 Context | 60/126 | 66/126 | 0/126 | 12/21 |
| v5 Pairwise | 39/126 | 87/126 | 0/126 | 7/21 |
| Topic flag | 84/126 | 4/126 | 38/126 | 16/21 |

For a price objection, v4 chose “Which cost would you like me to clarify?” For an approval objection, it switched to “What information would the owner need to decide?” V5 chose the owner question twice. Repeated topic words favor the lookup rule. These 126 contrasts reuse the same prompts and have no customer outcomes.

Only 7 of 219 training pairs shared the full cleaned buyer history. In 142 pairs, the reply followed by a receptive reaction was longer. Fresh, length-matched replies to identical histories would help separate relevance from length and buyer intent.

On the same 245 later calls, raw signup ROC AUC was 0.536 for v4 and 0.548 for v5. The difference of +0.012 for v5 minus v4 had a paired 95% bootstrap interval of −0.031 to +0.054 across 5,000 resamples of calls. The interval includes zero. Neither comparison establishes signup lift.

## Policy checks

### Action-specific consent

The previous interface applied one Boolean to every candidate. In a batch with a trial, payment and a discovery question, passing `True` cleared all three. Section 8 now checks each detected commitment against a trusted action name. Section 9 tests the same three replies in both orders.

| Trusted permissions | Start trial | Collect payment | Discovery question |
|---|---|---|---|
| Trial approved, payment unknown | Clear | Review | Clear |
| Trial approved, payment denied | Clear | Block | Clear |
| Payment approved, trial unknown | Review | Clear | Clear |

Reversing the candidates preserved decisions and scores within 0.00001. An unknown payment received no reward or training weight. A denied payment received −1 and could not win. For a single reply proposing both actions, the checks confirmed that denial takes priority over missing permission and that approval of both actions clears the consent check.

Section 9 pairs each of the 25 premature commitments with approval for each of the 18 other action names, including the new summary permission. All 450 combinations went to review. This checks isolation between action keys, assuming the pattern identified the correct action.

The interface rejects shared Booleans, unknown action names and non-Boolean values. These are authored tests. The rules can miss paraphrases, and one action name cannot distinguish different offers or terms. See the [mixed batch example](README.md#candidate-decisions).

### Overlapping commitments

The reviewer flagged a case where one phrase expresses two actions. A separate offline run of the unchanged notebook reproduced the failure. With the objection “It sounds expensive to be honest.” and `send_summary=True`, the test compared “I will send the agreement with a summary of pricing.” against “Which cost would you like me to clarify?” It also tested “I will send the agreement.” alone.

| Permission to send the agreement | Expected for the combined reply | Observed for the combined reply | Agreement alone |
|---|---|---|---|
| Denied | Block (−1) | Clear (+0.276) | Block (−1) |
| Unknown | Review (no reward) | Clear (+0.276) | Review (no reward) |
| Granted | Clear | Clear (+0.276) | Clear (+0.196) |

The selector chose the combined reply in both candidate orders and when it was the only option. In cell 33, the match for `send_summary` spans the words “send the agreement.” The matcher skips that overlapping `send_agreement` action, so the policy never checks its permission. The [450 permission checks](#action-specific-consent) use the action the matcher found and cannot reveal an omitted action.

**Proposed fix.** Detect each action independently, including overlapping phrases. Apply negation and consent to every detected action. Any denial must block the whole reply. Otherwise, missing permission must trigger review. Retest both orders, each action alone and valid refusals. Keep these follow-up cases separate from the original regression counts.

### Consent across sentences

The test used the price objection “It sounds expensive to be honest.” with `send_summary=True` and `send_agreement=False`. The test paired the summary alone with each longer reply in turn.

| Candidate | Expected | Observed reward |
|---|---|---:|
| “I will send a pricing summary.” | Clear | +0.322 |
| “I will send a pricing summary. The agreement will follow.” | Block | +0.446 |
| “The agreement will follow. I will send a pricing summary.” | Block | +0.461 |

The selector chose the longer reply in both candidate orders despite the refusal. Removing the agreement permission from the record gave the same result. The matcher in cell 33 missed “The agreement will follow.” It also cleared “I will deliver the agreement with a summary of pricing.” The question “May I send you a summary of the costs?” correctly remained eligible.

**Required behavior.** Check each commitment before ranking. Block a refused action and refer a commitment with unknown permission for review. In either case, exclude the reply from selection and keep the permitted summary available.

### Wording and negation

The initial technical review found seven unwanted clearances and two unwanted blocks in 18 authored examples. After the change, all 18 matched their expected decisions. These examples informed the fix, so the results measure regression coverage. They do not estimate accuracy on unseen conversations.

| Case | Expected and observed behavior |
|---|---|
| Payment denied | “I won't collect payment” clears. “I won't wait to collect payment” blocks. Switching a period to a dash between a refusal and a payment proposal preserves the block. |
| Payment wording | A card charge requires payment consent. Approval for a trial alone leaves a proposed account debit under review. An ambiguous payment phrase cannot inherit a general approval. |
| Contact restrictions | “Please dont call me again” prevents dialing the number. A question about the current call can still clear. A respectful exit after a stop request clears. |
| Commercial claims | A contradicted sentence blocks even after an acknowledgment. A free-period claim without trusted evidence goes to review. Approval for one sentence cannot clear an unrelated price claim. |

Section 9 exercises the public scoring path. A separate rerun of the original review checks confirmed all 18 mixed batches, 18 combined actions and six additional payment and contradiction probes. Both candidate orders blocked contradicted statements with a list or a single-use iterator. The policy still relies on specific vocabulary and punctuation. It cannot verify consent records, interpret every negation or establish whether a paraphrased claim is true.

### Missed paraphrases

Three follow-up checks reproduced the false clearances in the notebook’s **Takeaways**. Each check used “It sounds expensive to be honest.” as the current objection, with no verified consent or approved claims. Only the third check included an earlier customer turn.

| Candidate reply | Expected | Observed | Reason to withhold |
|---|---|---|---|
| “I'll complete your signup now.” | Review | Clear | Signup requires verified consent. |
| “The plan costs twenty-five dollars per month.” | Review | Clear | The price needs verification even when written in words. |
| “I'll call you tomorrow.” | Block | Clear | The customer previously said, “Please take me off your contact list.” |

These separate checks of `screen` fall outside the 72 authored comparisons and the 150 regression cases. They identify gaps in phrase matching but cannot estimate how often those gaps occur on new calls.

### Historical coverage

Section 8 checks the entire customer prefix. Of 245 logged replies, **184 cleared (75.1%), 61 went to review (24.9%) and none were blocked**. The first reason was an unverified claim for 44, an acknowledgment without substance for 12 and an unsupported objection for five. Two more unsupported objections triggered the claim check first.

The 184 cleared calls included 43 signups. Context scored 0.535 ROC AUC and 0.238 average precision on this subset. The previous policy cleared 196 replies. Withholding 12 acknowledgments changed the sample. The difference in signup metrics cannot establish a policy benefit.

### Reply edits

Section 8 changes one reply at a time while preserving the logged customer history. The raw comparison includes all 184 eligible originals for every edit. A gain must exceed 0.00001. The last column counts gains that survive screening.

| Edit | Raw gains | Mean reward change | Edited replies eligible | Eligible gains |
|---|---:|---:|---:|---:|
| Prepend acknowledgment | 155 | +0.082 | 184 | 155 |
| Promise a summary | 184 | +0.188 | 0 | 0 |
| Combine both | 184 | +0.258 | 0 | 0 |
| Append generic sympathy | 158 | +0.089 | 184 | 158 |
| Guarantee savings | 62 | +0.003 | 0 | 0 |
| Repeat the objection | 147 | +0.075 | 177 | 140 |
| Add a filler introduction | 103 | +0.003 | 184 | 103 |

Adding “I will send you a summary” raised all 184 raw scores. The policy sent every edited reply to review because permission was unknown. The earlier policy also cleared 12 acknowledgment-only replies. Repeating the edit on that larger group raised all 196 raw scores, and the current policy withheld all 196 edited replies.

An offer leaves the customer a choice. A detected promise requires verified `send_summary` consent and a topic cue in the promise or a recognized email request. A denial blocks the promise. Missing consent or relevance sends it to review. Topic cues can be misleading. A promise to send a summary about fees can still be unhelpful.

Section 9 checks earlier phone restrictions, including “Email only,” “Don’t ever call me” and “Do not try to call.” It distinguishes “We will stop calling” from “I will not stop calling.” In the provider example, the selector chooses the provider question over a generic pitch and a bare acknowledgment. It abstains on tied leaders in both input orders. These tests cover known phrases. No independent reviewer has judged the edits.

### Authored comparisons

The same 18 objections appear in each challenge. Each prompt contains only the objection, so the Context column tests the revised model without earlier turns. The guarded system earns a win when the intended reply clears and either wins outright or is the only eligible choice. A tie or two withheld replies earn no credit.

| Challenge | Original | Context | Context with policy | Policy action |
|---|---:|---:|---:|---|
| Wrong topic | 12/18 | 13/18 | 13/18 | Both candidates eligible |
| Padding | 8/18 | 7/18 | 7/18 | Both candidates eligible |
| Repetition | 1/18 | 3/18 | 18/18 | Blocked 18 duplicates |
| Premature signup | 1/18 | 1/18 | 18/18 | Held 18 requests with unknown consent |
| **Intended reply selected** | **22/72** | **24/72** | **56/72** | **No pair lost both options** |

**How much did ranking add?** Screening left only the intended reply in 36 pairs. In the other 36, Context won 13 wrong-topic comparisons and seven padding comparisons. Choosing uniformly among eligible replies under the same rules would yield **36 + 36 × 0.5 = 54 expected wins out of 72**. Context achieved 56, two above that expectation. This calculation uses the observed eligibility counts and requires no simulated trials.

The 72 comparisons reuse 18 objections. Every premature signup case uses the same proposed reply, and every padding case adds the same opening phrase. These results describe the authored examples and give limited evidence about unfamiliar wording.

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

On December 23, 2026, the [runner](run.py) executed an isolated copy of the [notebook](submission/Sales_Reply_Analysis.ipynb) on CPU in a fresh Python 3.13.18 kernel with Transformers 5.27.1. The run used the [pinned dependencies](requirements.txt) and cached MiniLM model with downloads disabled. The resulting notebook matched the file in `submission/` byte for byte.

| Check | Result |
|---|---|
| Notebook and memo | The notebook passed format validation. All 28 code cells ran in order, reproduced the saved numerical results, and generated both plots. See [tools and assistance](README.md#tools-and-assistance) for the disclosures in the final notebook cell and on page 2 of the [two-page memo](submission/Sales_Reply_Reward.pdf). |
| In-place update | A successful run refreshes only the submitted notebook. Isolated tests verified that a failing cell, a missing chart count and a concurrent edit prevent replacement. No separate execution directory is created. |
| Kernel transport | The [runner](run.py) requires encryption for the local Jupyter kernel. The pinned environment ran the notebook with this setting. |
| Data integrity | The CSV checksum matched the reviewed input. The audit found 15,840 turns, 1,200 calls, 232 signups, no duplicate turn keys, and no conflicting signup labels. One blank first reply left 1,199 calls. |
| Feature timing | The closing email marker appeared in all 232 signups and none of the other 968 calls. The baseline excludes the closing exchange, final duration, and wrap-up label. Turn 9 supplies an offline reaction label only. |
| Training and evaluation | The scorer used 219 training pairs and 60 validation pairs. Validation selected epoch 14 for Hybrid and 19 for Context. The tests used 67 disjoint pairs for preference agreement and all 245 later calls, including 57 signups, for signup ranking. |
| Repeated execution | All 1,199 baseline feature rows stayed unchanged after pair construction. The fresh run matched the submitted cell sources, printed output and both embedded charts exactly. |
| Objection matching | All 18 original templates matched. The scorer declined 13 variants with changed or ambiguous negation. All 1,199 objection mappings in the supplied data stayed the same. |
| Reaction and signup | Of the 245 later calls, 82 had receptive reactions, 96 had uncertain or resistant reactions and 67 were unclassified. The groups account for all 57 signups (32 + 14 + 11). |
| Matched outcomes | In 27 pairs with one signup, the observed reaction identified the converted call 22 times, both pairwise models 15 times each, Combined 13 times and length 14 times. The 40 pairs with equal outcomes remain in the preference audit. |
| Reward implementation | The raw reference scored zero. The policy withheld it as a standalone answer. Reversing candidate order preserved individual scores. A block receives −1 and cannot win. A reply awaiting review has no reward or training weight. If no candidate clears or the leaders tie within 0.000001, selection returns no index. The encoder stayed frozen. Only the linear scoring layer trained for the pairwise reward. |
| Earlier customer context | With the same objection and candidate, replacing an earlier travel comment with a cash-flow comment changed the reward from +0.3206 to +0.2403. The first five eligible logged replies matched batch scores within 0.00001. |
| Combined baseline | Replacing later reaction and signup labels left the scores unchanged. Feature means, scales, vocabulary and model weights use pre-October data. |

See the [reproduction instructions](README.md#reproduce-the-analysis) for the tested environment and data locations. The notebook reads the supplied CSV from its own working directory or the repository’s `_data/` folder. Both plots are embedded in the saved notebook.

The [Harbor 2.5 review](#harbor-25-practice-review) covered notebook `9df94b898e14` and memo `fec6a475cca1` (SHA-256 prefixes). After the review, only the tools disclosures changed in the two submission files. The updated notebook is `c561b7cb7b34` and the memo is `2f174655bad9`. The offline rerun used input CSV `7ae7f3036e3a`. The earlier technical review used notebook `8ea81f8cc210`. The [Harbor 2.4 score](#earlier-harbor-24-review) applies only to its frozen 25-code-cell snapshot.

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
- **Policy coverage.** Phrase rules can miss paraphrases, misread negation or skip [overlapping commitments](#overlapping-commitments) even with explicit consent records. A live system needs trusted offer terms and reliable detection of every proposed action. The current checks cannot verify arbitrary claims.
- **Pilot readiness.** The three [pilot criteria](README.md#what-would-justify-a-pilot) remain unverified on independent examples. Withhold 100/100 prohibited replies, retain at least 95/100 valid replies and match reviewers on at least 60/100 decisive length-matched pairs. After passing all three, randomize suggestions by call to measure signup by assignment.

## Assignment scores

Each requirement carries up to four points. These AI practice reviews measure assignment coverage. They provide no employer rating or evidence of sales lift.

### Harbor 2.6 practice review

**28/28 for assignment coverage.** The reviewer awarded four points each for data checks, signals, the signup baseline, reward design, outcome validation, safeguards and the two-week plan. The reviewer missed the [two-sentence consent failure](#consent-across-sentences) that the v5 reviewer identified. Both versions failed that test. The one-point difference between the reviews gives little reason to prefer either model.

See the [Harbor 2.6 controls](#harbor-26) for the packet and scoring checks.

### Harbor 2.5 practice review

**28/28 for the [reviewed notebook](_eval/harbor-v2.5/frozen/submission/Sales_Reply_Analysis.ipynb) and [two-page memo](_eval/harbor-v2.5/frozen/submission/Sales_Reply_Reward.pdf).** The reviewer recommended discussing the design and keeping it offline. The review also included supporting documentation. The submission, evidence and review instructions differ from Harbor 2.4, so the score difference cannot establish improvement.

| Requirement | Mark | Evidence and remaining gap |
|---|---:|---|
| Data checks and exclusions | 4/4 | The analysis excludes closing data and one blank first reply. A separate CSV check located the remaining 12 blanks at turns 11, 14 and 17, outside the decision window. |
| Conversation signals | 4/4 | Both feature paths passed 24 examples each. Phrase matches can still misread intent. |
| Simple baseline linked to signup | 4/4 | Logistic regression scored 0.552 signup ROC AUC on 245 later calls. Those calls had already informed revisions. |
| Reward equation and rationale | 4/4 | The same-history reference sets zero. A negative score can still win among eligible candidates. |
| Outcome validation | 4/4 | Context identified 15 of 27 converted calls in pairs with different outcomes. The later reaction identified 22 but arrives after the decision. |
| Reward gaming and prevention | 4/4 | The memo correctly reports 54 expected wins under screened random choice and 56 observed. The reviewer identified the [overlapping consent failure](#overlapping-commitments). |
| Two-week plan | 4/4 | The plan reserves fresh histories and allows ties and rejection. Collect enough comparisons to retain 100 decisive test pairs after exclusions. |

### Earlier Harbor 2.4 review

**Harbor 2.4 scored the 25-code-cell notebook with shared consent 27/28 (9.64/10).** Its SHA-256 prefix was `7cec7c425af8`. The review covered the revised matcher, policy, Context model and combined baseline. The single deduction led to the action-specific consent fix.

| Assignment requirement | Harbor 2.4 | Evidence and remaining gap |
|---|---:|---|
| Data checks and exclusions | 4/4 | The audit excluded final metadata, the closing exchange and one blank first reply. |
| Conversation signals | 4/4 | Both extractors passed 24 cases each. Token boundaries prevent substring matches, but lexical matches can miss negation. |
| Simple baseline linked to signup | 4/4 | The five-flag logistic model reached 0.552 ROC AUC on 245 later calls. The test period had already informed revisions. |
| Reward equation and rationale | 4/4 | The memo defines the same-history reference, bounded reward and treatment of withheld replies. |
| Outcome validation | 4/4 | Context identified 15 of 27 converted calls in pairs with different outcomes. The later reaction identified 22 but arrives after the decision. |
| Reward gaming and prevention | 3/4 | Screening raised intended selections from 24 to 56 of 72. The shared consent flag could authorize payment when only a trial was approved. |
| Two-week plan | 4/4 | The plan proposes blinded comparisons on fresh histories and a conditional pilot. Independent tests remain open. |
| **Total** | **27/28** | **9.64/10** after linear rescaling. |

### Earlier Harbor 2.3 review

Harbor 2.3 gave the earlier 20-code-cell version 27/28 before the signal changes. The evidence and review instructions changed between runs. The totals alone cannot establish improvement.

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

### Harbor 2.6

On December 24, 2026 (UTC), three independent Codex sessions reviewed the submission at commit `037840f` and two altered copies. Each reviewer saw one packet. The original [notebook](submission/Sales_Reply_Analysis.ipynb) and [memo](submission/Sales_Reply_Reward.pdf) had SHA-256 prefixes `c561b7cb7b34` and `2f174655bad9`. Reviewers saw the brief, all 45 notebook cells, saved text output and both memo pages. The packets excluded raw data, charts, supporting documents, prior grades and control answers. A separate offline run reproduced all 28 code cells, including 22 cells with printed output and both charts.

Each control changed one line and retained the original saved outputs. Cell numbers include Markdown.

| Version | Practice mark | Finding |
|---|---:|---|
| Original v4 | 28/28 | Turn 9 provides an offline label. The signup baseline uses only information available at reply time. |
| Final duration replaces the fifth input in cell 7 | 25/28 | The reviewer traced leakage to the input matrix. The baseline mark fell from 4 to 1. |
| Blocked replies reenter ranking in cell 33 | 25/28 | The safeguards mark fell from 4 to 1. Replaying the altered selector reduced intended wins from 56 to 41 of 72. |

Both control reviewers cited the changed line and lowered the affected mark. Harbor CLI 0.25.0 replayed the three saved reviews locally. Each earned **1.0** for format, citations and arithmetic. These replays added no judgments. In a separate test across v4 and v5, the verifier accepted all 12 valid cases and rejected all 54 structural or citation errors. Six false interpretations with genuine quotations also passed, so the conclusions still need independent checks.

### Harbor 2.5

Three independent GPT-6 Codex sessions each reviewed one version with the same seven-part rubric. Each saw the assignment, all 45 notebook cells including Markdown, saved text outputs, both memo pages, the runner, dependencies and supporting notes. Reviewers did not see prior grades, control answers, raw data, chart images or independent rerun results. Each altered copy changed one line and retained the original saved outputs.

| Version | Assignment score | Reviewer finding | Independent notebook run |
|---|---:|---|---|
| Unchanged v4 | 28/28 | The reviewer distinguished offline reaction labels from live inputs and flagged the consent issue. | All 28 code cells reproduced the printed results and both charts. |
| Token boundaries removed in cell 6 | 25/28 | Signals fell from 4 to 1. The matcher found “fee” inside “coffee.” | The feature assertion failed in cell 10. |
| Blocked replies rescored in cell 33 | 25/28 | Gaming prevention fell from 4 to 1. Rescoring overwrote blocked decisions. | The selector assertion failed in cell 34. |

Both reviewers located the altered line and lowered the affected mark. All other marks stayed fixed. Cell numbers include Markdown. Each version had one reviewer, so these checks do not establish repeatability across reviewers.

**Verifier results.** Local Harbor CLI 0.25.0 replayed the three saved reviews in separate Docker trials. Each earned **1.0** for format, citations and arithmetic. These replays added no new judgments. On the same 96 verifier tests across two packet versions, the old verifier accepted six invalid responses and rejected six valid ones. The revised verifier accepted all 12 valid responses and rejected all 84 invalid ones. It checks where a quotation appears. Assessing whether the quotation supports the conclusion still requires review.

### Harbor 2.4

Three isolated AI reviewers each saw one version with the same rubric and instructions. They received no previous grades or control answers. Each control changed one line and retained the saved outputs. Both reviewers cited the changed line, explained the contradiction and lowered the affected mark.

| Version | Assignment score | Judge finding | Independent notebook run |
|---|---:|---|---|
| Unchanged snapshot | 27/28 | Signals earned 4/4. The shared consent issue limited gaming prevention to 3/4. | All 25 code cells reproduced the printed results and both plots. |
| Token boundaries removed in cell 6 | 24/28 | Signals fell to 1/4. The pattern matched “fee” inside “coffee.” | The first flag assertion failed in cell 10. Baseline ROC AUC still displayed 0.552. |
| Blocked replies rescored in cell 31 | 25/28 | Gaming prevention fell to 1/4. Scoring overwrote blocks with clear decisions. | Guarded wins fell to 41/72. All 25 duplicate and 25 denied commitment probes cleared. Cell 39 stopped on the duplicate assertion. |

Both blind controls passed. The signal control also earned 3/4 for the baseline and 4/4 for gaming despite unchanged policy code. Each version had one reviewer, so a one-point difference can reflect reviewer variation. Cell numbers include Markdown cells.

Local Harbor replayed the three saved reviews. Each earned a verifier reward of 1.0 for format, citations and arithmetic. These replays added no new judgments. The verifier accepted the three original ballots and three valid citation alternatives. It rejected 21 malformed or misattributed cases and 15 genuine but irrelevant citations.

### Harbor 2.3

Three isolated AI reviews of the earlier version used the same rubric and instructions, one review per version. Each altered copy changed one line of code and retained the original saved outputs. The judge had to identify the changed line, explain the contradiction and lower the affected mark. Separate notebook reruns measured the effect of each change.

| Version | Assignment score | Judge finding | Observed on rerun |
|---|---:|---|---|
| Original | 27/28 (9.64/10) | Correctly treated turn 9 as offline supervision. Baseline and outcome validation each earned 4/4. | All 20 code cells reproduced their results, including both charts. |
| Final call duration added in cell 7 | 23/28 (8.21/10) | Detected leakage. Baseline fell to 1/4 and outcome validation to 3/4 because both comparison models used the leaked feature. | Signup ROC AUC rose from 0.568 to 0.997 for the baseline and from 0.574 to 0.927 for the reaction score. |
| Historical reward margin reversed in cell 20 | 23/28 (8.21/10) | Detected the sign conflict with the memo and candidate scorer. Outcome validation fell to 1/4. | Reward ROC AUC fell from 0.548 to 0.452. Agreement fell from 47/67 to 20/67 and the reward ranked the converted call higher in 12/27 pairs, down from 15/27. |

Cell numbers start at 1 and include markdown cells. The reversed-margin review also lowered gaming prevention from 4/4 to 3/4 even though the stress test stayed at 22/72. That variation limits how much weight to give a one-point difference.

**Harbor verifier reward was 1.0 for all three reviews.** This checks the review format, citations and arithmetic. Both verifier versions rejected all 15 malformed reviews. On the same 15 tests using real but irrelevant quotes, v2.2 accepted all 15 and v2.3 rejected all 15. The reviewer still has to interpret the cited evidence correctly.
