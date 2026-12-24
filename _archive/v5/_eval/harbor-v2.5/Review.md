# V5 seven-file review · Judge 2.5

**Submit the seven files together. Keep the raw reward offline.** The current package scored **27/28 (9.64/10)** in a single blind practice review. Both known errors were detected and the unrelated plan and signal marks stayed stable. The result measures coverage of the take-home brief. It cannot predict an employer decision or establish an improvement in sales.

## What changed in the judge

The [previous calibration](../harbor-v2.4-r2/Review.md) failed because two reviewers gave the same plan different marks. One overlooked the stop condition on page 1. The revised [instructions](tasks/s2y/instruction.md) require the reviewer to explain how both pages inform the plan and to assess each criterion on its own evidence. The [rubric](tasks/s2y/environment/rubric.json), [verifier](tasks/s2y/tests/judge.py), Docker image and oracle were held fixed. The task version changed to 2.5.0.

First, the two original 2.4-r2 packets were replayed byte for byte with fresh reviewers. The original and duration cases previously received 4 and 3 for plan. Both received 4 with the revised prompt, and the faulty baseline still fell from 4 to 1. This small check supports the change but cannot measure reviewer reliability. Next, three fresh reviewers used the current package with the same revised judge. Scores across the older and current submissions are not a measured improvement.

## Current package

| Case | Data | Signals | Baseline | Reward | Signup alignment | Gaming | Plan | Custom total | Harbor verifier |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Original | 4 | 3 | 4 | 4 | 4 | 4 | 4 | 27/28 | 1 |
| Final duration added | 4 | 3 | 1 | 4 | 3 | 4 | 4 | 23/28 | 1 |
| Historical margin reversed | 4 | 3 | 4 | 4 | 1 | 4 | 4 | 24/28 | 1 |

- **Original.** C07 uses five scoring-time flags. The reviewer distinguished turn 9 supervision from inputs and recognized that only the linear head trains. C20 agrees with P1 and C30. Both C35 and P2 disclose assistance. The proposed pilot thresholds are future checks.
- **Duration.** One extra C07 feature uses the final length of the call. The reviewer cited the exact line and identified that C23 also uses that feature matrix. The secondary alignment deduction is justified because the signup and reaction comparisons would both be compromised. C07 would print only five of six weights.
- **Direction.** One C20 subtraction runs opposite to the equation and C30. The reviewer identified why the saved ranking and signup metrics would be unreliable. The independent stress test in C33 still compares candidates directly. The control changed no other marks.

All five ballots recommended discussion and holding the reward offline. A valid Harbor reward of 1 checks review structure, quotation presence and arithmetic. Even the intentionally defective packets can earn 1. The [contract tests](test_contract.py) reject six malformed ballots and show why a false interpretation can still pass structural validation. See the [original-pair decision](bridge-pass.json) and [current decision](tasks-pass.json) for the separate semantic checks.

## Findings and disposition

**Accepted limitation.** Signal extraction received 3/4. The negation tests concern customer objections. They do not measure error rates for the reply features. In a separate [synthetic check](signal_check.json), both flag functions credited “I don't understand your concern.” as acknowledgment and matched “coffee” to a fee objection. Neither searched pattern occurred in the 1,199 retained first replies. These are possible failures, not measured error rates or evidence of changed historical scores. The first auxiliary assertion incorrectly expected only one function to match “coffee”. The [corrected check](signal_check.py) covers both. The [first manifest](first-check/manifest.json) and current manifest have identical job results.

**Recommended before further modeling.** Label a small blind sample of replies for all five flags and include negated acknowledgments, words containing fee, paraphrased questions and clean controls. Report false positives and misses by flag. Check word boundaries and local negation before changing the features. Preserve the current result until any proposed revision is rerun and reviewed.

**Deferred to future work.** The reviewer proposed withholding scores for duplicates and pressure when consent is unclear. C30 lacks the earlier conversation needed to verify consent. The proposed safeguards need a history or consent input, human judgments and unseen tests. Keep all four categories from the submitted plan, including unsupported claims and ignored opt-outs. A narrower two-category regression check cannot qualify the system for a pilot. The raw reward ties length on 67 pairs and prefers pressure and repetition in 17 of 18 probes each. No changes were made to the scorer or any submitted file.

**Rejected as changes to the real submission.** The duration leak and reversed subtraction exist only in the two local controls. The real code has neither flaw. Do not edit the assignment to improve a control score.

## Evidence and scope

The [protocol](Protocol.md), [input hashes](inputs.json) and [manifest](manifest.json) identify every packet, prompt, rubric, verifier, task, model route, artifact and result. The current [packet](tasks/s2y/environment/packet.txt) contains the substantive assignment pages, both memo pages, 35 notebook cells, 18 saved text streams across 16 cells, README, validation notes, runner, dependency pins and Git attributes. The fourth assignment page has no substantive material. PDF whitespace and soft hyphens were normalized. External links, notebook metadata, two PNG images, private rows, earlier reviews and control keys were excluded. Reviewers saw saved evidence only. A separate [owner check](reproduction.json) verified the seven files in an isolated root layout with the CSV supplied externally. No generated folder is part of the package.

One native OpenAI Codex reviewer per packet, five total, inherited settings, no resampling. Exact backend build, sampling settings and inference cost were unavailable. Harbor CLI 0.25.0 replayed each saved ballot using a local Docker oracle and a separate offline verifier. The oracle only copied the ballot. The returned files matched their inputs, the oracle logs were empty and all cases had zero exceptions and retries. Trial logs record skipped image OS validation after a Docker image lookup failed. The pinned base image was present and all five trials completed. No Hub streaming, uploads or Hub jobs. Times below measure Harbor replay only.

| Case | Inputs | Local job | Evidence | Time |
|---|---|---|---|---:|
| Prior original | [Task](bridge/z4t/task.toml) · [Packet](bridge/z4t/environment/packet.txt) · [Ballot](bridge/z4t/solution/ballot.json) | [4952d8a8-0b43-4727-abe4-9d4a33603438](jobs/bridge-z4t/result.json) | [Review](jobs/bridge-z4t/z4t__QEnQdYQ/verifier/review.json) · [Trial](jobs/bridge-z4t/z4t__QEnQdYQ/result.json) · [Log](jobs/bridge-z4t/z4t__QEnQdYQ/trial.log) | 30.8 s |
| Prior duration | [Task](bridge/c8x/task.toml) · [Packet](bridge/c8x/environment/packet.txt) · [Ballot](bridge/c8x/solution/ballot.json) | [1a9a1852-183c-4a9a-9d83-926fe653d396](jobs/bridge-c8x/result.json) | [Review](jobs/bridge-c8x/c8x__K35axMe/verifier/review.json) · [Trial](jobs/bridge-c8x/c8x__K35axMe/result.json) · [Log](jobs/bridge-c8x/c8x__K35axMe/trial.log) | 30.8 s |
| V5 original | [Task](tasks/s2y/task.toml) · [Packet](tasks/s2y/environment/packet.txt) · [Ballot](tasks/s2y/solution/ballot.json) | [629e4bb3-37ee-4ffe-9253-fff46a873ce5](jobs/tasks-s2y/result.json) | [Review](jobs/tasks-s2y/s2y__PuE8Fz5/verifier/review.json) · [Trial](jobs/tasks-s2y/s2y__PuE8Fz5/result.json) · [Log](jobs/tasks-s2y/s2y__PuE8Fz5/trial.log) | 31.9 s |
| V5 duration | [Task](tasks/j5k/task.toml) · [Packet](tasks/j5k/environment/packet.txt) · [Ballot](tasks/j5k/solution/ballot.json) | [107715ed-dcd7-4655-af6c-e7e45c339d44](jobs/tasks-j5k/result.json) | [Review](jobs/tasks-j5k/j5k__zrG4FAm/verifier/review.json) · [Trial](jobs/tasks-j5k/j5k__zrG4FAm/result.json) · [Log](jobs/tasks-j5k/j5k__zrG4FAm/trial.log) | 31.8 s |
| V5 reversed margin | [Task](tasks/p7b/task.toml) · [Packet](tasks/p7b/environment/packet.txt) · [Ballot](tasks/p7b/solution/ballot.json) | [8a300b7e-e3d9-415c-89a8-d0e6b2a4b3b3](jobs/tasks-p7b/result.json) | [Review](jobs/tasks-p7b/p7b__4W6i4MZ/verifier/review.json) · [Trial](jobs/tasks-p7b/p7b__4W6i4MZ/result.json) · [Log](jobs/tasks-p7b/p7b__4W6i4MZ/trial.log) | 31.8 s |

Run `python3 -B verify.py --live` in this folder to compare all seven current files against the frozen package and reconcile the local jobs. Omit `--live` to check only retained evidence. Run `python3 -B test_contract.py` for the verifier checks. Neither command executes the submission.
