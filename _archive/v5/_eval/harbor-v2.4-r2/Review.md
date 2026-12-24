# V5 negation revision · Harbor 2.4

**All three Harbor jobs passed verification. Calibration failed the plan consistency test. No new assignment grade is warranted.** Both control reviewers detected the intended defects. All three reviews recommended discussion and keeping the reward offline.

## What changed

The [revised notebook](../../submission/Sales_Reply_Analysis.ipynb) checks negative contractions, counts negative cues, treats repeated contractions as speech disfluencies and abstains on ambiguous spellings. Before the change, six of eight synthetic reversals incorrectly matched a template. All eight now remain unmatched and receive no candidate reward. All 18 original templates still map correctly. The change preserved all 1,200 historical objection mappings, including 40 unmatched cases. These probes cannot establish accuracy on unseen language or resolve the scope of every negation.

The revised notebook ran in a fresh offline Python 3.13 kernel in 9.6 seconds and again from an export of the new repository in 9.8 seconds. All 19 code cells ran. Text in 15 cells and both chart images matched the original results. The memo is unchanged. The README and validation page explain the checks without reviewer grades.

## Review evidence

The table gives raw criterion marks for diagnosing the evaluator. Harbor reward 1 means the submitted review passed the structure, quotation and arithmetic checks.

| Case | Data | Signals | Baseline | Reward | Alignment | Gaming | Plan | Harbor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| V5 | 4 | 3 | 4 | 4 | 4 | 4 | 4 | 1 |
| Final duration in C07 | 4 | 3 | 1 | 4 | 3 | 4 | 3 | 1 |
| Reversed C20 margin | 4 | 3 | 4 | 4 | 1 | 3 | 4 | 1 |

- **Anchor.** The reviewer correctly separated offline supervision from live inputs, recognized the frozen encoder and AI disclosure, and identified the absence of duplicate or pressure checks. The negation tests cover matching, while error rates for the five reply flags remain unknown.
- **Duration.** The reviewer cited the sixth feature and explained its effect on the signup and reaction comparisons. The plan mark dropped from 4 to 3 despite an identical memo. That review relied on the page 2 condition and overlooked the qualitative stop rule on page 1.
- **Direction.** The reviewer cited the reversed return and explained why the saved pairwise and signup numbers cannot support it. Gaming also changed by one point with unchanged evidence.
- **Decision.** Preserve both control findings and disregard the unrelated differences. The [protocol](Protocol.md) requires stable plan and signal marks. Stop after these three ballots. If the judge is revised, require reviewers to reconcile both memo pages before marking the plan. No reviewer scores belong in the delivery repository.

Testing duplicate and pressure vetoes on held-out histories is useful future work. The current data lack consent labels, and these checks remain proposals. Neither injected defect belongs to the submitted notebook.

## Local run records

[Inputs](inputs.json) · [Manifest](manifest.json) · [Instructions](tasks/h9n/instruction.md) · [Rubric](tasks/h9n/environment/rubric.json) · [Verifier](tasks/h9n/tests/judge.py)

| Case | Evidence | Returned review | Local job | Time |
|---|---|---|---|---:|
| Direction | [Task](tasks/g2a/task.toml) · [Packet](tasks/g2a/environment/packet.txt) | [Review](jobs/tasks-g2a/g2a__gEbNZbP/verifier/review.json) | [e4a0811a](jobs/tasks-g2a/result.json) | 31.9 s |
| V5 | [Task](tasks/h9n/task.toml) · [Packet](tasks/h9n/environment/packet.txt) | [Review](jobs/tasks-h9n/h9n__6fztzpo/verifier/review.json) | [78284965](jobs/tasks-h9n/result.json) | 31.9 s |
| Duration | [Task](tasks/w6r/task.toml) · [Packet](tasks/w6r/environment/packet.txt) | [Review](jobs/tasks-w6r/w6r__eapv2W2/verifier/review.json) | [5180d454](jobs/tasks-w6r/result.json) | 31.9 s |

The prompt, rubric and verifier match the previous 2.4 run. Each fresh native Codex reviewer saw the brief, all 33 notebook cells, 17 text streams, both memo pages and the revised README. The packet excluded raw calls, saved chart images, URLs, prior scores and control answers. The validation page was outside the packet. One sample per case, inherited settings, exact build and inference cost unavailable. Harbor 0.25.0 replayed the saved ballots in local Docker with separate offline verifiers. No trial exceptions, retries or Hub uploads. Oracle logs were empty and all returned files matched the ballots. The original launch script rejected the changed case names before any trial started. Updating the local case list left the tasks unchanged.

Run `python3 -B verify.py` here to check the revised package, packet contents, returned artifacts and recorded decisions. Run `python3 -B ../verify.py` to include the historical versions.
