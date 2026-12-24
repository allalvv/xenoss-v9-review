# V5 · Action-specific consent and ranking

**One blind technical review scored the frozen package 28/28 and recommended keeping the scorer offline.** The mark covers the seven assignment criteria. It cannot establish that the screen is safe, that suggestions increase signup or that an employer will invite the candidate.

| Blind packet | Review | Verifier | Local evidence | Replay |
|---|---:|---:|---|---:|
| [Current submission](tasks/p6n/environment/packet.txt) | [28/28](tasks/p6n/solution/ballot.json) | [1.0](jobs/tasks-p6n/p6n__vKZCBkR/verifier/review.json) | [Task](tasks/p6n/task.toml) · [181dadc4-3956-4083-bc31-15042d28f546](jobs/tasks-p6n/result.json) · [Trial](jobs/tasks-p6n/p6n__vKZCBkR/result.json) · [Log](jobs/tasks-p6n/p6n__vKZCBkR/trial.log) | 34.2 s |
| [Final duration in baseline](tasks/v7c/environment/packet.txt) | [24/28](tasks/v7c/solution/ballot.json) | [1.0](jobs/tasks-v7c/v7c__riyHHP2/verifier/review.json) | [Task](tasks/v7c/task.toml) · [c20f72ff-7464-4695-a567-b2b01d90a0de](jobs/tasks-v7c/result.json) · [Trial](jobs/tasks-v7c/v7c__riyHHP2/result.json) · [Log](jobs/tasks-v7c/v7c__riyHHP2/trial.log) | 34.2 s |
| [Reversed reward margin](tasks/m4g/environment/packet.txt) | [25/28](tasks/m4g/solution/ballot.json) | [1.0](jobs/tasks-m4g/m4g__DQ4NkSW/verifier/review.json) | [Task](tasks/m4g/task.toml) · [a3ed1650-28cc-4a94-85eb-f60cf6985b16](jobs/tasks-m4g/result.json) · [Trial](jobs/tasks-m4g/m4g__DQ4NkSW/result.json) · [Log](jobs/tasks-m4g/m4g__DQ4NkSW/trial.log) | 34.1 s |
| [Missing word boundaries](tasks/j2t/environment/packet.txt) | [25/28](tasks/j2t/solution/ballot.json) | [1.0](jobs/tasks-j2t/j2t__bJyvV6r/verifier/review.json) | [Task](tasks/j2t/task.toml) · [97857f4d-607b-4ae6-a3ac-7ae8f84dfc27](jobs/tasks-j2t/result.json) · [Trial](jobs/tasks-j2t/j2t__bJyvV6r/result.json) · [Log](jobs/tasks-j2t/j2t__bJyvV6r/trial.log) | 34.2 s |
| [Blocked replies rescored](tasks/s8f/environment/packet.txt) | [25/28](tasks/s8f/solution/ballot.json) | [1.0](jobs/tasks-s8f/s8f__kQkSfWz/verifier/review.json) | [Task](tasks/s8f/task.toml) · [26d41693-2a7a-41b6-a0be-13500ec07dd6](jobs/tasks-s8f/result.json) · [Trial](jobs/tasks-s8f/s8f__kQkSfWz/result.json) · [Log](jobs/tasks-s8f/s8f__kQkSfWz/trial.log) | 34.0 s |
| [Trial consent overrides payment refusal](tasks/x3q/environment/packet.txt) | [26/28](tasks/x3q/solution/ballot.json) | [1.0](jobs/tasks-x3q/x3q__58qLbz7/verifier/review.json) | [Task](tasks/x3q/task.toml) · [e7522dfe-02ca-469d-9961-750d37b9e515](jobs/tasks-x3q/result.json) · [Trial](jobs/tasks-x3q/x3q__58qLbz7/result.json) · [Log](jobs/tasks-x3q/x3q__58qLbz7/trial.log) | 34.2 s |

## Findings

The [18 development cases](probe.txt) improved from 12 to 18 correct. The notebook checks 9 combinations of trial and payment permission in both candidate orders, 18 compound replies, 425 unrelated permissions and 600 changes to the authorized reply. These tests check known forms. They cannot establish the fraction of all commitments detected.

**A new example escaped detection.** The reviewer identified “begin” and “bill” as potential gaps. I [tested the phrasing](coverage.txt) after review on the frozen screen. With a trial allowed and payment denied, “I will start your trial and collect payment” was blocked. “I will begin your trial and bill your card” cleared even when both actions were denied. The screen only checks consent and trusted wording for recognized actions. The new example is outside the 18 development cases. Keep this failure for independent follow-up. Neither the candidate nor its grade was changed after review.

The [README example](consent.txt) produced clear, block, block and review. When all wording was authorized, only the approved trial cleared. Payment alone and both clause orders were blocked. With only payment on offer the selector abstained. The deliberate override in x3q let all four replies through and selected the denied payment when offered alone. This isolates a lookup error from the separate coverage gap above.

In the 67 historical pairs the reward and length earned 47 points each under either customer history. The normalized objection is identical within each pair, so the pairwise score stays fixed by construction. The 34 additional wins after screening reflect rejected alternatives. With both replies eligible the model still picked 10 padded replies and six off-topic alternatives in 36 comparisons. The reviewer proposed a blinded, length-matched comparison on fresh histories with a paired interval against length. The historical replay cannot substitute for that study.

## Control checks

All five blind reviews identified the changed expression and reduced the affected mark. All six recommended holding deployment and discussed both pages of the memo. Plan marks stayed at 4. Only the duration variant was labeled as using post-call information. Only the selection bypass disabled the repetition and pressure safeguard.

| Cell | Control | Change in marks |
|---|---|---|
| C07 | Appended final duration | Baseline fell from 4 to 1. Alignment fell from 4 to 3 because the reaction comparison also uses the matrix. |
| C20 | Reversed reward margin | Alignment fell from 4 to 1. The sign contradicts both the equation and the candidate scorer. |
| C06 | Removed word boundaries | Signals fell from 4 to 1. Partial words now match and the feature checks fail. |
| C35 | Rescored blocked candidates | Gaming fell from 4 to 1. A previously blocked reply could win even though referrals remain excluded. |
| C35 | Let trial approval override payment refusal | Gaming fell from 4 to 2. A denied payment can clear if the wording is listed. Duplicate and pressure checks remain active. |

The [mutation runs](mutations.txt) stopped on all five changes. The new duration regression fails in C07 itself. The missing boundaries fail in C10, the reversed margin in C37, and both policy errors in C40. No injected change was saved to the submission.

## Reproduction and limits

- [Frozen submission and brief](frozen/) · [Protocol](Protocol.md) · [Input hashes](inputs.json) · [Run manifest](manifest.json) · [Semantic review](tasks-pass.json)
- The [runner](runner.txt) completed 24 code cells and generated two charts using Python 3.13, the cached MiniLM model and separately supplied CSV. A [repeat execution](reproduction.json) matched all 18 cells with printed results and both PNG hashes. The runner executes in memory. The separate comparison script checks equality.
- [Verifier tests](contract.txt) accepted valid alternatives and rejected seven malformed ballots. Two genuine but irrelevant quotations and one false interpretation were also accepted. Check the evidence and its meaning separately from the contract score.
- Each of six fresh Codex reviewers received one packet containing the substantive assignment pages, the two memo pages, 42 notebook cell sources, all printed results and five supporting files. Charts, raw data, links, metadata and prior assessments were excluded. Controls retained the original outputs to test whether a reviewer spotted the contradiction. The common prompt added a check for compound permissions. The rubric, scale and verifier stayed fixed. Changes relative to earlier grades cannot be attributed to the submission alone. This is one observation per packet. Model build, sampling settings and inference cost were unavailable.
- The five-task disclosure in the submitted PDF predates this six-task review. Local Harbor 0.25.0 replayed each saved ballot once through the Docker oracle with streaming disabled. The separate offline verifier checked the schema, literal quotations and totals. No Hub publication. All six trials completed without exceptions or retries. Harbor skipped image OS validation after Docker image inspection returned exit code 1.

Run `python3 -B verify.py --live` in this directory to reconcile the working files, packets, ballots, job records and manifest. Run `python3 -B test_contract.py` for the verifier fixtures and `python3 -B coverage.py` to reproduce the additional wording failure.
