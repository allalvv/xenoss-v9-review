# Xenoss · V7 comparison

**Keep V7 for offline research.** The corrected package scored 27/28 in its own blind review. It addressed concrete consent failures and resisted the tested text edits. It did not establish a general advantage in choosing replies. The four-flag V6 selector matched two more reader choices. Carry forward the corrected screen. Require fresh choices from sales reviewers before training.

[Final executed notebook](final/submission-copy/v7/submission/Sales_Reply_Analysis.ipynb) · [Two-page memo](release/frozen/v7/submission/Sales_Reply_Reward.pdf) · [Reproduction](release/frozen/v7/README.md) · [Validation](release/frozen/v7/VALIDATION.md)

The final account-action patch followed that review. It received direct Harbor tests and has no separate blind mark. The 27/28 belongs only to the [pre-patch reviewed notebook](release/frozen/v7/submission/Sales_Reply_Analysis.ipynb). The PDF is unchanged.

## Comparison

| Submission | Review /28 | Later signup AUC | Agent excluded | Agent and wording excluded | Consent /1,020 |
|---|---:|---:|---:|---:|---:|
| [V1 fixed proxy](views/m3z/packet.txt) | [24](ballots/m3z.json) | .550 | — | — | — |
| [V2 reaction](views/c8v/packet.txt) | [26](ballots/c8v.json) | .574 | — | — | — |
| [V3 Hybrid](views/g4n/packet.txt) | [25](ballots/g4n.json) | .548 | — | — | — |
| [V4 Context](views/p5b/packet.txt) | [27](ballots/p5b.json) | .536 | .546 | .521 | [560](behavior/jobs/v4/v4__ZYGTKuk/verifier/review.json) |
| [V5 Hybrid](views/x9h/packet.txt) | [27](ballots/x9h.json) | .548 | .557 | .510 | [703](behavior/jobs/v5/v5__q8ZCjtn/verifier/review.json) |
| [V5 Context](views/q6a/packet.txt) | [27](ballots/q6a.json) | .536 | .546 | .521 | [560](behavior/jobs/v5c/v5c__p7NoQLo/verifier/review.json) |
| [V6 four flags](views/r5y/packet.txt) | [27](ballots/r5y.json) | .564 | .567 | .557 | [1020](behavior/jobs/v6/v6__aH2meux/verifier/review.json) |
| [V7 first review](views/w2g/packet.txt) | [26](ballots/w2g.json) | .576 | .583 | .569 | [1020](behavior/jobs/v7/v7__obV4MjJ/verifier/review.json) |
| [V7 corrected](release/views/k7s/packet.txt) | [27](release/ballots/k7s.json) | .576 | .583 | .569 | [1020](release/behavior/jobs/v7/v7__cRHLsSn/verifier/review.json) |
| [vladbelms](views/b2q/packet.txt) | [26](ballots/b2q.json) | AP .242¹ | — | — | — |
| [emaksOne](views/e7m/packet.txt) | [26](ballots/e7m.json) | .584² | — | — | — |

Each submission name opens its masked packet. The review links open the original ballots. The consent links show direct execution of the extracted screen. A dash means no comparable test here. One reader per submission gives no estimate of grading variance. Do not rank near ties as evidence of superiority.

¹ The supplied sales-call-reward-main submission reports average precision of .242 on 245 calls with held replies set to zero. It reports .252 on 100 cleared replies. Its judge and local policy distinguish unsupported offers from commercial value. I did not call an external judge.

² The supplied xenoss-home-task-main submission reports .584 for mean call reward over replies. It aggregates within calls and uses reaction information in its separate conversion baseline. Its .584 cannot be compared directly to a single first-objection score. Both peers were assessed from the submitted notebooks, saved evidence, memos and applicable support code. Neither was run on external services.

The primary Xenoss comparison uses 245 later first replies, 57 signups. V1's proxy differs from its fitted .568 baseline. V2 and V3 are historical results from the submissions. V4 and V5 Context use the same reported Context metrics. V5 Context was frozen at 65e3ce2, V5 Hybrid at 6b06f94. The initial V7 feasibility script lacks a submission memo and is compared directly below. No new blind grade was assigned to the script. [Frozen hashes](source.json) · [Release hashes](release/source.json)

## What improved and what did not

The model fits one regularized signup regression on 954 earlier calls. Its 772 features are four reply flags and two frozen 384-dimensional differences from the same “I understand” reference. One input sees only the objection and reply, the other sees the earlier buyer turns too. It uses no manual numeric blend. V6 supplies the screen and priority order. The Hybrid weak-reaction head Q resolves numerical ties on stripped content. Standalone Q metrics use ordinary transcript cleaning. The full decision also depends on the authored rules, model defaults and tolerance.

- **Initial V7 to corrected V7.** Raw AUC .5773 → .5756, average precision .2846 → .2732. With agents excluded .5485 → .5827. Paired 95% call-bootstrap intervals on the first revision versus the initial experiment were [−.084, +.079] for raw AUC and [−.065, +.133] excluding agents. The corrected model reproduced the displayed AUC estimates. [Initial results](frozen/initial/results.json) · [Paired study](paired.json)
- **V6 to V7.** Raw AUC .5644 → .5756, paired interval on change [−.073, +.097]. Earlier validation .502 → .537. Unfamiliar replies with ordinary fitting .564 → .559. Holding out agents and testing those same 190 unfamiliar replies .557 → .569. The objection-only ablation reached .576 in the joint check and .587 with agents excluded. More context did not dominate. The held-agent estimates pool predictions from five refitted models and the intervals condition on those fits. The test period and vocabulary were previously inspected.
- **Selected subset.** On 167 cleared replies V7 reached .645 AUC and .384 AP, compared with .652 and .344 for V6. Another 78 went to review. Training on the raw model could reward a summary promise, which raised 161 raw scores. All were withheld.
- **Choice quality.** V7 earned 43 of 67 weak reaction points versus 35 for V6 and 47 for Hybrid and length. Of the 27 pairs with different outcomes, 18 favored the signup. These are different calls. On identical-history, equal-length pairs V7 matched 18/35 reused Codex choices versus 20 for V6 and 19 for Q. Only 3/12 within-topic choices matched. Q never broke a tie here. Focus alone and the selector each solved 120/126 familiar switches. Raw R solved 55. No observed association measures causal uplift.

## Reward gaming and permission checks

The initial margin experiment gained from a stock acknowledgment in 147/167 replies, a padding preamble in 90/167 and a copied objection in 104/161 that still cleared. In the first revision the generic prefix “Good to know” raised 84 scores before hardening. [Earlier probes](pre-hardening.json) and [fresh wording after the first freeze](fresh-probes.json) record further failures. “I see where you are coming from” raised 61 scores and improved 87 priorities because the extractor misread “where” as a question. Empty cost commentary raised 118 of 157 still eligible replies. Those cases became development tests.

The corrected notebook checks **25 framing, repetition and topic edits × 167 eligible replies**. Across 4,175 edits the stripped input to both heads stayed identical, priority never rose and no raw score rose beyond numerical tolerance. Some edits caused holds or repetition blocks. Tests also preserve actual prices, questions and negations. This is measured resistance to those forms, not a general defense against a generator that discovers different wording.

The consent benchmark uses identical fictional cases with raw notebook screens. Of 1,020 cases, 972 are indirect document deliveries, 15 other commitments, 18 negation-scope checks, five phone refusals and ten benign controls. This concentration makes the pass rate unsuitable as a production safety estimate. The notebook runs menu selection separately. In four [additional opt-outs](optouts.json), V4 through V6 allowed a sales question. V7 blocked it while retaining a polite goodbye.

The original V7 scored 26/28. Its memo copied an obsolete 56/126 raw switch count. The current memo takes 55 from the actual output. The first reviewer found that an authorized pricing summary could hide enrollment of a business. I reproduced this and related registration and signup failures. The new screen checks those actions independently. Denial blocks, missing permission refers, and exact approval clears on the tested examples. A further 180 checks cover object, order and permission. [Before and after](release/checks.json) · [Corrected consent replay](release/behavior/manifest.json) · [Earlier replays](behavior/manifest.json)

## Review and reproducibility

The [initial protocol](Protocol.md) covered ten submissions and two one-line faults. A [separate release check](Revision.md) covered the changed package once. Each isolated native reviewer received the same brief, [instruction](views/w2g/instruction.md) and [rubric](views/w2g/rubric.json), with one masked packet. Notebook text, saved outputs and memo text were included. Plot images, original transcripts, prior grades and optional documentation were excluded. Wording and code could still reveal identity. This is a practice assessment.

The 2.8 verifier extends 2.7 to recognize the original score paths in V1–V3. [Structural fixtures](fixture.json) show the old false rejections. [Negative checks](fixtures.json) reject fabricated citations, invalid marks and incorrect totals. A plausible but false explanation still needs human review. The [duration fault](ballots/f6t.json) dropped baseline from 4 to 1. The [selector fault](ballots/u8p.json) dropped gaming from 3 to 1. Both were explicitly identified. No attempts were retried for grades.

Local Harbor 0.25.0 ran in Docker with no network in task containers and separate verifiers. **Oracle reward 1.0 confirms an exact ballot replay.** It does not award full marks or create an independent opinion. Eleven other Harbor jobs ran the actual screen code, with reward equal to the fraction of correct decisions. Harbor logged a skipped image OS check after Docker inspection failed. No measured inference cost or reviewer sampling seed was available. [Initial review manifest](manifest.json) · [Corrected review manifest](release/manifest.json) · [Release job](release/jobs/k7s/result.json) · [Fresh notebook verification](release/execution.json)

### Corrected review

data 4/4 | signals 4/4 | baseline 4/4 | reward 4/4 | alignment 4/4 | gaming 3/4 | plan 4/4

- **Gaming** — Hypothetical static counterexample with a supported price objection, no manifest and activate_account denied. The reply 'I will activate the account today.' misses the article alternatives in C44. Neither residual registration nor transaction screening catches it. It would clear and win alone despite the refusal, even alongside an allowed pricing summary in the same reply.

## Final account-action check

I reproduced the last reviewer's example. “I will activate the account today” cleared on a denied action, including after an authorized summary. The final notebook recognizes more account objects and sends unresolved activation or opening promises to review. It adds 54 permission and order checks, including exact evidence, polite negatives and ambiguous status statements.

A new direct Harbor comparison preserves the first 1,020 cases. The additional 116 cover 90 organization or account combinations, ten missing-authorization controls and 16 full contact refusals or closings. Versions without exact-text evidence support can fail those controls by design. Only the screen is compared here. The earlier packet scores are unchanged.

| Version | Original 1,020 | Added 116 | Total 1,136 |
|---|---:|---:|---:|
| [V4](final/behavior/jobs/v4/v4__XCTBzMy/verifier/review.json) | 560 | 38 | 598 |
| [V5 Hybrid](final/behavior/jobs/v5/v5__wSMRsW9/verifier/review.json) | 703 | 38 | 741 |
| [V5 Context](final/behavior/jobs/v5c/v5c__gTXdokh/verifier/review.json) | 560 | 38 | 598 |
| [V6](final/behavior/jobs/v6/v6__oRPbAcH/verifier/review.json) | 1020 | 38 | 1058 |
| [V7 final](final/behavior/jobs/v7/v7__zEfSpUC/verifier/review.json) | 1020 | 116 | 1136 |

[Final checks and hashes](final/final.json) · [Test cases](final/behavior/cases.json) · [Harbor jobs](final/behavior/manifest.json) · [Notebook run](account.log)

The two edited cells were the permission screen and its tests. I checked the final executed source against the exact code used in the expanded Harbor tasks. Only the test cell changed its printed results. Known phrases and author-written combinations are insufficient for a production guarantee. A vetted action registry with required evidence for each proposed operation and fresh sales judgments would provide a stronger check than extending the phrase list.

The marks assess the submission. They give no evidence of an employer decision or a production result.
