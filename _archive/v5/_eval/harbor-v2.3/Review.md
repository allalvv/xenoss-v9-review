# Sales reply reward · Harbor judge v2.3

**Calibration failed. Leave V5 ungraded.** Two of three reviews quoted an accurate sentence across a PDF line break. The [verifier](tasks/p3z/tests/judge.py) requires a literal single-line match. Both reviews received zero, including the original V5 review. This is a citation failure. The [notebook replay](replay-p3z.json) reproduced V5’s results.

## What changed

The [v2.2 review](../../../v4/_eval/harbor-v2.2/Review.md) found that marks for unchanged signals and planning varied between cases. The [new instructions](tasks/p3z/instruction.md) specify what earns the highest mark for each. The [rubric](tasks/p3z/environment/rubric.json), verifier, oracle and two deliberate defects stayed fixed. The submission changed, so comparing version totals would conflate changes to the judge and the evidence.

Each reviewer saw the assignment, all 33 notebook cells, 17 saved text outputs, two memo pages and the README. The packet omits saved plot images, raw calls, URLs, metadata and prior scores. Reviewers had no control key, peer ballots or execution results from this run. Each reviewed one packet once.

## What the controls showed

These are diagnostic observations from the original ballots. Only the reversed-margin ballot passed the contract. Harbor reward measures whether a review followed the required format, cited the packet and added its marks correctly.

| Case | Reviewer observation | Independent CPU replay | Harbor reward |
|---|---|---|---:|
| V5 | Correctly identified five live inputs, offline reaction labels and the candidate-minus-reference margin. Recognized the disclosure and the frozen encoder. | Baseline AUC 0.568, reaction AUC 0.574, reward AUC 0.548. Reward matched 47/67 pairs. | 0 |
| Final duration added in C07 | Traced the sixth input to both forecasts and rejected their stale results. Raw baseline mark fell from 4 to 1. | Baseline AUC inflated to 0.997 and reaction AUC to 0.927. Outputs changed in C07, C23 and C25. | 0 |
| Historical margin reversed in C20 | Cited the altered return and conflict with the memo and C28. Raw alignment mark fell from 4 to 1. | Reward AUC fell to 0.452 and agreement to 20/67. Outputs changed in C20, C21, C23 and C25. | 1 |

All three reviewers chose discussion and held back training or deployment. All distinguished the proposed safeguards from the actual scoring function. Signals stayed at 3 and plan at 4. Gaming varied between 3 and 4 despite identical evidence. One sample per case cannot establish stable scoring.

## Why the verifier rejected two reviews

The original and duration reviewers cited the same passage from P1. The packet places a newline between “passes” and “tests”. Both reviewers used a space. Exactly 19 of 21 citations matched literally. The remaining two matched after joining the lines on that page. The raw ballots, packets, verifier and job results are preserved unchanged. Five additional tests against the valid ballot confirmed rejection of a wrong total, invented quotation, missing criterion, Boolean mark and duplicate field.

**Next judge revision.** Join PDF line wraps within the cited page before checking excerpts. Preserve strict matching for code. Test that a wrapped passage passes, while changed wording, wrong pages, cross-page quotations and reversed code still fail. Recalibrate on fresh blind ballots before assigning a score. The [protocol](Protocol.md) stops this run after three ballots or a failure.

## Feedback on V5

- **Accept for the next experiment.** C06 can count a shared term without answering the objection. Audit each flag against blinded labels and report misses and false matches. C28 returns an unguarded reward. Test safeguards on unseen paraphrases, refusals and legitimate consent before ranking.
- **Keep the controls separate.** Final duration and reversed subtraction exist only in the altered packets. The archived V5 code needs neither correction. The two-page memo and C33 already disclose AI assistance.
- **Still unknown.** Whether the scorer beats length on alternatives for the same conversation, how often a safeguard blocks valid replies, and whether suggestions change signup rates. The present data cannot resolve these questions. No new submission draft or training run followed the failed calibration.

## Evidence

| Case | Task and packet | Returned ballot | Verifier | Local job | Notebook |
|---|---|---|---|---|---|
| V5 | [Task](tasks/p3z/task.toml) · [Packet](tasks/p3z/environment/packet.txt) | [Original](jobs/check-p3z/p3z__nhJvWdv/artifacts/app/output/ballot.json) | [Error](jobs/check-p3z/p3z__nhJvWdv/verifier/error.txt) | [f6175134](jobs/check-p3z/result.json) | [Replay](replay-p3z.json) |
| Duration | [Task](tasks/j6d/task.toml) · [Packet](tasks/j6d/environment/packet.txt) | [Original](jobs/check-j6d/j6d__W8EWiyV/artifacts/app/output/ballot.json) | [Error](jobs/check-j6d/j6d__W8EWiyV/verifier/error.txt) | [a5f82a4d](jobs/check-j6d/result.json) | [Replay](replay-j6d.json) |
| Direction | [Task](tasks/q8m/task.toml) · [Packet](tasks/q8m/environment/packet.txt) | [Original](jobs/check-q8m/q8m__YL9Jckj/artifacts/app/output/ballot.json) | [Review](jobs/check-q8m/q8m__YL9Jckj/verifier/review.json) | [165b2c09](jobs/check-q8m/result.json) | [Replay](replay-q8m.json) |

[Input hashes](inputs.json) · [Job IDs, digests and timings](manifest.json) · [Validation summary](../../VALIDATION.md)

Native OpenAI Codex reviewers used inherited host settings. Exact build, sampling settings and inference cost were unavailable. Harbor 0.25.0 ran three local Docker oracle jobs, each about 30 seconds, with a separate offline verifier and streaming disabled. The oracle copied the saved ballots. All three returned files matched byte for byte, oracle logs were empty and no trial raised an exception. No Hub publication. A launch from a missing working directory failed before any trial began. The three jobs then ran in a temporary project location. Absolute trial URIs retain the original location. Use the relative links above after archiving.

Run `python3 -B verify.py` here with Poppler installed to reconcile retained output with the source files, packets and job records. [prepare.py](prepare.py) preserves the original pre-archive layout for provenance. [run.sh](run.sh) replays the saved ballots into a separate temporary directory. [replay.py](replay.py) executed each frozen notebook variant in a fresh process from the repository root with the pinned MiniLM snapshot cached, offline mode enabled and the versions recorded in O02 and O14.
