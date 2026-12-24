# Sales reply reward · Harbor 2.4

**27/28 (9.64/10) on the revised submission. Both blinded controls passed. Keep the scorer offline.** The five conversation signals earned full credit. The remaining point concerns the scope of consent when the candidate list mixes different actions.

This is a practice assessment of the [frozen 25-code-cell notebook](frozen/submission/Sales_Reply_Analysis.ipynb) and [two-page memo](frozen/submission/Sales_Reply_Reward.pdf). The [earlier result](../harbor-v2.3/Review.md) belongs to a different snapshot. The total happens to be the same. Changes to the evidence, instructions, verifier and reviewer sample prevent a claim of measured score improvement.

## Assignment evidence

| Requirement | Mark | Evidence and limits |
| --- | ---: | --- |
| Data checks | 4/4 | C04–05 exclude the closing marker, duration, later decisions and one missing first response. The reviewer could not locate the other blanks from O04. A separate local CSV count found six at turn 11, five at 14 and one at 17, all after the selected window. |
| Conversation signals | 4/4 | C06 and C10 enforce token edges and distinguish the latest objection from earlier topics. Both paths passed 24 cases each. Negation and paraphrase can still defeat the flags. |
| Simple baseline | 4/4 | C07 fits signup on five flags from 954 earlier calls. On 245 later calls, ROC AUC was 0.552 against 0.500 for a constant. The later period had already informed revisions. |
| Reward design | 4/4 | P1 and C16–18 define a frozen encoder, linear head and reference in the same history. A cleared reply gets a bounded score, a block gets −1 and a review receives no score. The score is uncalibrated for same-buyer alternatives. |
| Outcome validation | 4/4 | O26 and O29 show Context AUC 0.536 and 15/27 correct on pairs with different signup outcomes. The later reaction identified 22/27 but is unavailable at decision time. These observations cannot establish lift. |
| Gaming and prevention | 3/4 | C31 actually screens candidates. O36 shows 24/72 raw Context wins and 56/72 after screening. When both replies remained eligible the model chose the intended one in 20/36. A shared consent flag cannot express different permissions within one batch. |
| Two-week plan | 4/4 | P2 proposes blinded judgments on fresh histories, adjudication, withholding and retention thresholds, then a conditional pilot. Those targets remain unverified on independent data. |

The reviewers used the same [rubric](tasks/u7m/environment/rubric.json) and [instructions](tasks/u7m/instruction.md). Section numbers count all notebook cells, including prose. The [packet](tasks/u7m/environment/packet.txt) contains all 40 cell sources, saved text output, memo, brief, README, technical validation, runner and pins. The [input record](inputs.json) identifies omissions, including prior grading sections. No raw CSV, answer key or prior marks went to reviewers.

## Blinded controls and local execution

Each variant changed one line and retained the original stored outputs. Each fresh reviewer received one variant. The [protocol](Protocol.md) set the detection conditions in advance. The independent notebook runs below used Python 3.13.18 and the pinned dependencies.

| Case and reviewer ballot | Marks | Independent execution |
| --- | --- | --- |
| [Unchanged](tasks/u7m/solution/ballot.json) | 27/28. Signals 4, gaming 3. No post-call feature or missing gate alleged. | [All 25 code cells](replay-u7m.json) completed. All 27 stdout outputs and both PNGs matched the saved notebook. |
| [Token edges removed](tasks/c4x/solution/ballot.json) | 24/28. Signals 1. The reviewer cited C06 and explained how coffee triggers fee, contradicting O10. | [Stopped at C10](replay-c4x.json) on an assertion. C07 still displayed 0.552 AUC. No later result was reproduced for this variant. |
| [Blocked candidates rescored](tasks/r9b/solution/ballot.json) | 25/28. Gaming 1. The reviewer cited C31 and traced how rescoring overwrites blocks. | [Stopped at C39](replay-r9b.json). All 25 duplicate and 25 denied commitment probes cleared. Guarded wins fell to 41/72. Unknown-consent holds remained. |

The signal control also received 3 for the baseline, which uses the altered flags. Its gaming mark rose to 4 even though that code was unchanged. This variation limits the precision of a one-point difference. The control checks establish sensitivity to these two faults only. Each packet had one reviewer sample.

## Follow-up on the deduction

The [README](frozen/README.md#how-the-reward-works) tells the caller to supply consent for the specific action. The implementation forwards a single value to every candidate. I tested the reported concern after the ballots were frozen, using [a separate probe](probe.py) against the unchanged notebook. The [observed results](consent-probe.json) held in reversed order too for each shared flag.

| Input | Start trial | Collect payment | Discovery question |
| --- | --- | --- | --- |
| Shared true | Clear | Clear | Clear |
| Shared unknown | Review | Review | Clear |
| Shared false | Block | Block | Clear |
| Separate calls, trial approved and payment unknown | Clear | Review | Clear |
| Separate calls, trial approved and payment denied | Clear | Block | Clear |

This is a limitation of the batch interface. No recorded customer authorization was inferred. Separate calls already allow the caller to scope consent correctly. For mixed batches, the recommended change is to resolve trusted authorization per action before scoring. A trial approval alone should leave payment unscored. An explicit payment denial should give −1 and prevent selection. No submission code changed during this evaluation.

## Verification and provenance

Three fresh native Codex reviews supplied the ballots. Local Harbor 0.25.0 ran the oracle once per saved ballot with a separate network-disabled verifier. All three returned **1.0** for format, citations and arithmetic. These replays added zero model judgments. No Hub job was used. All three reviewer decisions held training and live use pending independent validation.

- Local jobs for [unchanged](jobs/check-u7m/result.json), [signal control](jobs/check-c4x/result.json) and [policy control](jobs/check-r9b/result.json) completed without trial errors. Harbor skipped agent option schema and image OS checks. The recorded trial outputs and returned ballot hashes were checked directly.
- The [contract tests](contract.py) accepted three current ballots and three valid alternate citations. They rejected 21 malformed or misattributed cases and 15 genuine but irrelevant citations. Both verifier versions also agreed on the same six valid and 36 invalid historical fixtures. These tests check evidence locations and syntax. A reviewer still needs to interpret the evidence.
- The [manifest](manifest.json) records job IDs, task and file digests, marks and per-case checks. The exact serving build, sampling settings and inference cost were unavailable. Run `python3 -B verify.py` from this folder to audit the saved evidence with pdftotext and the adjacent prior evaluation present.
