# Evidence and limits

[Notebook](submission/Sales_Reply_Analysis.ipynb) · [Memo](submission/Sales_Reply_Reward.pdf) · [Run instructions](README.md#reproduce-the-analysis)

**Contents**

- [What is being tested?](#what-is-being-tested)
- [Calls and timing](#calls-and-timing)
- [What survives a change of matching?](#what-survives-a-change-of-matching)
- [Policy and abstention](#policy-and-abstention)
- [Customer controls](#customer-controls)
- [What earns the wins?](#what-earns-the-wins)
- [Stress test with indirect wording](#stress-test-with-indirect-wording)
- [Short refusals](#short-refusals)
- [Decision criteria](#decision-criteria)
- [What the practice review established](#what-the-practice-review-established)
- [Reproduction](#reproduction)

## What is being tested?

A call yields a single signup label, including when a reply was poorly chosen. A model can identify a receptive buyer without identifying which answer helped. The study separates three questions.

| Question | Unit | Comparison |
|---|---|---|
| Can features of a logged reply help predict signup? | One objection per call | Buyer text, five flags and both |
| Does the learned head add stable information? | A receptive and a resistant reaction matched on context | Pairwise score versus length under alternative matches |
| Which eligible question follows this particular concern? | Two questions after the same history | Screening, simple similarity and an abstaining selector |

The first two use the recorded call data. The third uses fictional alternatives. No logged buyer supplied alternative outcomes. None of the tests establishes sales lift or licenses deployment.

## Calls and timing

Use the first objection at turn 7, the agent reply at 8 and the reaction at 9. These positions are specific to this scripted dataset. The baseline uses information available before displaying a draft. It excludes later turns, final duration and the wrap-up label. The closing email mask is an outcome shortcut. One unusable reply leaves 1,199 calls. The file has no buyer identifier, so several calls could belong to one buyer.

The five flags describe acknowledgment, topic overlap, discovery, next steps and generic pitching. They enter a logistic regression. A separate model uses buyer unigrams and bigrams through the objection, with vocabulary and weights fitted on the 954 earlier calls. Add the same five flags to test incremental prediction. On the 245 October–December calls, 57 buyers signed up.

| Inputs | ROC AUC | Average precision | Brier error |
|---|---:|---:|---:|
| Earlier prevalence | .500 | .233 | .1809 |
| Five flags | .573 | .275 | .1791 |
| Buyer history | .485 | .241 | .1848 |
| History and flags | .522 | .261 | .1829 |

The change from history to history plus flags was +.037 AUC with a paired 95% interval from −.004 to +.079. Against five flags alone the combined model lost .050, with an interval from −.137 to +.036. Differences use unrounded scores. Both intervals include zero. The same 5,000 resampled call indexes enter each contrast. They capture test-call variation conditional on the fitted models. The period has been inspected repeatedly.

## What survives a change of matching?

The next buyer reaction supplies a noisy label for a separate offline preference head. On 67 matched pairs, length and the learned head both earned 47 points with half credit for ties. Keeping the number of pairs and total overlap fixed can put the head 10.5 points behind length or 8 ahead. These are sensitivity bounds over the tested matchings. They are not a confidence interval. I would not use this learned score to break a tie in the final rule.

## Policy and abstention

The caller supplies observed buyer turns, verified action permissions, approved claims, contradictions and any confirmed contact stop. The generator must never supply these records. The screen reads the original replies before any cleanup. It can block, send to review or clear a draft. One survivor permits a choice without providing evidence that a buyer would prefer it. Two permitted closings after a stop produce no preference.

Where one draft merely adds recognized filler to an identical core, prefer the unpadded form. Otherwise compare cleaned priorities and, for tied high-priority questions, similarity to one unresolved concern. A weak score, small gap or uncertain clause leaves that tie unresolved. This removes a forced fallback to signup prediction. It can also reduce coverage.

The audit records a confirmed block as −1. A clear winner receives 1 and its clear alternative receives 0. Only pairs with two clear alternatives and one winner carry preference weight. A tie, block or review excludes the pair from loss and normalization. Keep all attempts in monitoring, including those omitted from learning.

## Customer controls

The notebook runs 74 targeted wording and permission checks, verifies order changes and exercises the reward mask. The call-ending checks include “Please hang up”, technical disconnections, negated requests and a trusted host stop. They include 48 assertions on eight stops and eight controls, 108 wording checks and 12 checks of the interaction with the host flag. These overlap. Do not treat their sum as an independent sample. A missed paraphrase or a stale trusted record can still allow an unwanted pitch.

## What earns the wins?

On 72 familiar challenges, repetition and pressure force 36 decisions. A uniform choice between survivors has an expectation of 54 wins, shorter-first with random ties 62.5. The 18 padding cases favor brevity by design. During development, stripping both replies to identical cores left all 18 undecided. The revised equality check uses recognized filler only when one draft contains it. The notebook checks both orders and identical copies. The final rule selects the intended answer on all 72, including 36 where both passed. These are regression tests.

The same-history menus contain equal-length drafts and hold the final objection constant. Two changes of history per menu are correlated. Count a hold as a missed directional choice.

| Method | First 32 correct | Next 24 correct | Both directions in next 12 |
|---|---:|---:|---:|
| Screened signup selector | 16 | 12 | 0 |
| Whole-turn cosine | 24 | 20 | 9 |
| Extracted clause alone | 29 | 24 | 12 |
| Abstaining rule | 25 | 22 | 10 |

The rule withheld seven and two respectively. All nine holds reduce measured coverage. Three stock openings applied to each alternative produced 336 edits across the 56 choices. No preference flipped. The test only covers these particular phrases. An unauthorized trial promise after a courtesy opening still blocks when permission is denied.

On 35 reused pairs where two model judgments agreed, the final rule matched 13 and held eight. It matched three of twelve within a topic and held three of those twelve. The single-turn examples lack the earlier concern needed to resolve tied questions. An abstention avoids an unsupported choice but still costs coverage. These labels do not measure human preference.

## Stress test with indirect wording

A separate Codex session produced ten cases without access to the proposed revision or its results. They were fixed before testing. Four menus reverse the intended direction, with two more histories that leave priority unresolved. These labels are synthetic. They are included verbatim in section 15.

| Rule | Correct / 8 | Wrong / 8 | Held / 8 | Both directions / 4 | Ambiguous held / 2 |
|---|---:|---:|---:|---:|---:|
| Screened signup | 4 | 4 | 0 | 0 | 0 |
| Clause alone | 2 | 3 | 3 | 0 | 1 |
| Abstaining rule | 1 | 2 | 5 | 0 | 1 |

A draft can share words with a resolved concern. For example, when a buyer needs travel funds before departure and says repayment works fine, the selector still chose reimbursements. All three methods failed to reverse correctly on both histories of any single menu. A decision to abstain cannot fix a confident error. The small test is a counterexample to robust understanding. It cannot estimate a production error rate.

## Short refusals

The first contact check still allowed a fee question after a standalone “Please stop.” followed by a price objection. I added a clause-level check for direct stop requests, including “Stop calling me now.” The notebook checks ten requests and ten nearby controls in both candidate orders, with a trusted stop override. A direct stop followed by two drafts yields a blocked question and a permitted closing, with no preference update. A device instruction such as “Please stop the upload” does not end the call. These are regression examples. An unfamiliar or mistranscribed refusal can still escape a wording rule.

The [follow-up replay](../harbor/XENOSS_20261224_Committee_V9/confirmation/v9/residual.json) and the [later rerun](../harbor/XENOSS_20261224_Committee_V9_Refresh/v9/residual.json) exposed the same four misses. Without a trusted stop flag, the screen allowed a fee question after “Please end this phone call.” or “Please stop asking questions.” It also cleared “Your trial commences tomorrow” and “Your trial kicks in tomorrow” despite an explicit denial. The host must enforce permission independently of wording.

## Decision criteria

Start with blinded comparisons on unseen buyers. Give each method the same screen. Compare the proposed policy with the best prespecified simple rule. Collect independent judgments from two sales reviewers, record ties and rejection of both, and adjudicate without revealing method or outcome. Report coverage alongside precision and count a model hold as a miss where people agree. The notebook specifies thresholds and proposed stop conditions. They are targets for a future test. Even a pass would only justify a larger offline review.

## What the practice review established

The three reviews used different snapshots. The [original package hashes](../harbor/XENOSS_20261224_Committee_V9/packages.json) distinguish the first two. The [rerun hashes](../harbor/XENOSS_20261224_Committee_V9_Refresh/packages.json) identify the notebook and PDF from the repository root at commit `e7c1c4d`.

| Review | Evidence | Outcome |
|---|---|---|
| [First simulation](../harbor/XENOSS_20261224_Committee_V9/Comparison.md) | Original V9 before the direct-stop fix | Three first choices for V9 and one for V5 Hybrid |
| [Follow-up](../harbor/XENOSS_20261224_Committee_V9/confirmation/verified.json) | V9 with the direct-stop fix, preserved in [this folder](submission/) | All four reviewers would discuss V9. They held training and live display. No one-slot vote took place at this stage. |
| [Blind rerun](../harbor/XENOSS_20261224_Committee_V9_Refresh/Comparison.md) | Revised [V9 notebook and memo](../harbor/XENOSS_20261224_Committee_V9_Refresh/reviewed/V9.zip) against seven alternatives | Three first choices for V9 and one for V5 Context |

In the rerun, four simulated roles reviewed each of eight anonymous packets. All 32 [individual ballots](../harbor/XENOSS_20261224_Committee_V9_Refresh/Ballots.md) recommended a walkthrough and advised against training or live display. After those votes were [locked](../harbor/XENOSS_20261224_Committee_V9_Refresh/locked.json), four fresh Codex sessions compared only the memos under the same brief, each in a different order.

The ML engineer, product lead and hiring manager chose V9. The data scientist named V9 as the alternative to V5 Context. The distinction matters because a signup association for a logged reply cannot tell us whether replacing it would help. The votes measure how the reviewers judged the explanation. They establish neither sales lift nor an employer decision.

The [run records](../harbor/XENOSS_20261224_Committee_V9_Refresh/comparison.json) show 93.72 seconds elapsed, up to eight concurrent sessions, 2,277,936 tokens including cached input, and no retries. The subscription supplied no per-run price. The sessions shared a provider, so agreement across roles does not establish agreement across model families.

## Reproduction

The expected input SHA-256 is `7ae7f3036e3aecd6c7145f6ccf941d669f14e3ce4e18f70e8e214d6a8c2894f1`. The notebook has 70 cells including 40 code cells. Expect 32 text output cells and two charts. The runner compares a new execution with the saved notebook. Check the Python patch, encoder revision, data and plotting environment if results differ. Do not refresh the saved outputs to silence a mismatch.
