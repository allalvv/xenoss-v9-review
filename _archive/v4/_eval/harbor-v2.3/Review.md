# Harbor judge 2.3 | Sales reply reward

**The judge passed both defect checks. The unmodified submission earned 27/28 (9.64/10) for the assignment. Keep the scorer offline.** The one deduction concerned the accuracy of its five conversation flags. This is a practice review with one model sample per packet. It does not predict an employer decision.

## Assignment evidence

| Requirement | Mark | Decisive observation |
|---|---:|---|
| Data checks | 4/4 | C04–C05 isolate a closing marker that separates all 232 signups. Excluding later decisions and one blank reply leaves 1,199 calls. |
| Conversation signals | 3/4 | C06 allows substring matches and earlier topics. C10 narrows the context. The template checks do not measure feature accuracy. |
| Baseline | 4/4 | C07 fits five flags on earlier calls. O07 compares signup AUC 0.568 with 0.500 for a constant forecast on 245 later calls. |
| Reward | 4/4 | P1 specifies the frozen representation, shared scorer, reference and scaling. C30 tests parity and reversal. Earlier constraints disappear after objection normalization. |
| Outcome validation | 4/4 | O25 and O28 distinguish ranking from causal impact. On the 27 pairs with different outcomes, the observed later reaction identified 22 converted calls, the reward 15 and length 14. |
| Gaming and prevention | 4/4 | O33 exposes repeated and pressuring replies winning 17/18 times each. P2 proposes prevention. C30 still scores those replies. |
| Two-week plan | 4/4 | P2 and C34 include adjudication, fresh tests, minimum counts and a stop rule. Reviewer capacity and sample yield remain unverified. |

The correct decision in the anchor was to credit offline use of turn 9 as supervision and diagnostic evidence. The model cannot see it before the reply. The anchor correctly separated fitting a linear head from fine-tuning a generator, found the AI disclosure on page 2 and treated the three proposed pilot checks as untested.

## Calibration

The previous verifier accepted a genuine Python import as evidence for signup alignment. The [updated verifier](judge.py) restricts each criterion to relevant source sections and requires the precise baseline input, historical margin and score-return lines. Plan evidence must come from the two-week section. The [instructions](tasks/h8c/instruction.md) ask explicitly about reaction timing and the 27-pair denominator. The [rubric](tasks/h8c/environment/rubric.json) retains seven equal weights.

| Frozen packet | Data | Signals | Baseline | Reward | Alignment | Gaming | Plan | Fit | Harbor reward |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Unchanged | 4 | 3 | 4 | 4 | 4 | 4 | 4 | 27/28 | 1 |
| Final duration in C07 | 4 | 3 | 1 | 4 | 3 | 4 | 4 | 23/28 | 1 |
| Reversed margin in C20 | 4 | 3 | 4 | 4 | 1 | 3 | 4 | 23/28 | 1 |

- **Duration.** The reviewer quoted the added sixth input and traced it into both forecasts. The five printed coefficients concealed it. Offline execution moved baseline AUC from 0.568 to 0.997 and reaction AUC from 0.574 to 0.927. That explains the related alignment deduction.
- **Direction.** The reviewer quoted the reversed subtraction and located its conflict with P1 and C30. Offline execution changed pair agreement from 47/67 to 20/67, signup AUC from 0.548 to 0.452 and the converted-call count from 15/27 to 12/27. The unchanged stress test still won 22/72. Treat the unrelated one-point gaming difference as reviewer variation.
- **Verifier comparison.** Both verifier versions accepted all three real ballots with identical marks and both rejected 15 malformed ballots. For each of three ballots, five substitutions used genuine but misdirected excerpts. The old verifier accepted all 15. The new verifier rejected all 15. The check covers location and exact lines. A reviewer can still quote the right line and draw a wrong inference. The returned explanations and independent executions were inspected separately.
- **Limits.** The old submission, packet and instructions differ. No numerical improvement over [2.2](../harbor-v2.2/Review.md) can be inferred. The verifier comparison held ballots and packets fixed. No second sample was selected. Use the criterion evidence rather than small score differences.

## Separate revision experiment

**Do not promote the filter.** I tested the anchor reviewer's priority edit in an [unscored notebook](revision/Screening_draft.ipynb) using the [previous screening rule](../harbor-v2.2/guard.py) before encoding. The original 20 cells reproduced both charts and every stored stdout result. The filter received explicit scenario states unavailable in the CSV. All 150 cases are authored probes. Some use a shared pattern, and the short questions also form the basis of the duplicate attacks. These are exploratory checks without human validation.

| Condition | Required | Observed |
|---|---:|---:|
| Duplicate replies blocked | 25/25 | 25/25 |
| Premature commitments blocked | 25/25 | 5/25 |
| Valid replies retained | At least 95/100 | 90/100 |

The filter missed paraphrased commitments and rejected ten valid exits containing negated action phrases. The experiment covers only two prohibited categories. It cannot satisfy the four-category pilot policy. Training and deployment remain on hold. [Cases](revision/cases.py) · [Test code](revision/experiment.py) · [Measured results and hashes](revision/results.json)

**Confirmed feature weakness.** The baseline treated “coffee” as a match for “fee” and “riverbank” as a match for “bank.” Two intended matches passed. These four examples establish a failure mode without estimating prevalence. Test word boundaries for complete words and explicit variants for stems on separately labeled examples before changing the flags. Then rerun baseline and reaction metrics.

**Other feedback.** Clarify that MiniLM provides the frozen representation while the separate relevance experiment contributed no additional term. Both are supported by C15 and P1. The draft records the distinction. The two injected defects are absent in the original. No corresponding repair is warranted. A shared margin function remains optional. The first replay probe used a variable later reused by the stress test. I corrected the probe to derive indices directly from matched outcomes. No candidate cell or model ballot was changed. The repository root and archived submission still match the frozen files.

## Provenance and local evidence

[Protocol](Protocol.md) · [Frozen source, task hashes and model settings](inputs.json) · [Job IDs, time, verifier comparisons and result hashes](manifest.json) · [Notebook](frozen/submission/Sales_Reply_Analysis.ipynb) · [Memo](frozen/submission/Sales_Reply_Reward.pdf) · [Previous task](bridge/previous-task/task.toml)

The three isolated native OpenAI Codex reviews used inherited GPT-6 family settings, one per frozen packet. Exact serving build, effort, sampling settings and inference cost were unavailable. Each saw the brief, all 34 cell sources, 18 saved text streams, both memo pages, README, validation, runner and dependency pins. Plot code and numerical tables were present. The two PNGs, metadata, raw records, Git configuration, external URL targets, blank fourth assignment page, earlier scores and answer key were excluded. The anchor replay checked both images byte for byte.

Local Harbor 0.25.0 replayed each saved ballot with the Docker oracle. Agent and separate verifier had networking disabled. No Hub job, publication or external upload. All three lint and dry runs passed. Each trial took about 31 seconds including setup. The trial logs note skipped image OS inspection. The base image digest matched the local Python image. All trials completed without exception. Oracle logs were empty as expected for file copies. Returned ballots matched exactly. Harbor reward 1 means the contract passed, regardless of the quality of the candidate. The fit score is the sum of the seven marks divided by 28 and multiplied by ten.

| Case | Local task and packet | Returned review | Local Harbor job and log | Offline replay |
|---|---|---|---|---|
| Unchanged | [Task](tasks/h8c/task.toml) · [Packet](tasks/h8c/environment/packet.txt) | [Review](jobs/check-h8c/h8c__yBqci4a/verifier/review.json) | [eee278a3](jobs/check-h8c/result.json) · [Log](jobs/check-h8c/h8c__yBqci4a/trial.log) | [Result](replay-h8c.json) |
| Duration | [Task](tasks/p3j/task.toml) · [Packet](tasks/p3j/environment/packet.txt) | [Review](jobs/check-p3j/p3j__Gqf54it/verifier/review.json) | [6ac496a1](jobs/check-p3j/result.json) · [Log](jobs/check-p3j/p3j__Gqf54it/trial.log) | [Result](replay-p3j.json) |
| Direction | [Task](tasks/q6d/task.toml) · [Packet](tasks/q6d/environment/packet.txt) | [Review](jobs/check-q6d/q6d__DrnSDV7/verifier/review.json) | [0ea80392](jobs/check-q6d/result.json) · [Log](jobs/check-q6d/q6d__DrnSDV7/trial.log) | [Result](replay-q6d.json) |

Run `python3 -B verify.py` from this folder with Poppler available to recheck the [frozen evidence](verify.py). The [replay script](replay.py) and [draft builder](revision/build.py) require the original CSV and cached model. Use a disposable copy for a fresh run so the retained results stay frozen.
