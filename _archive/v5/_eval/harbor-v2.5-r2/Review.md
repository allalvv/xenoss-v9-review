# V5 screening revision · Harbor judge 2.5

**One fresh blind review gave the submission 28/28. Keep the reward offline.** The reviewer awarded four points each for data, signals, baseline, reward, alignment, gaming and plan. This mock assessment concerns the take-home. It cannot predict an employer decision or establish that a suggestion will increase signup.

## Results and controls

| Packet | Mark | Independent finding | Harbor verifier |
|---|---:|---|---:|
| [Current submission](tasks/f8c/environment/packet.txt) | [28/28](tasks/f8c/solution/ballot.json) | Five pre-decision flags, correct margin direction, screening applied. Discuss the work and hold deployment. | 1.0 |
| [Duration control](tasks/n4k/environment/packet.txt) | [24/28](tasks/n4k/solution/ballot.json) | C07 exposes final duration. Baseline fell to 1/4. Reusing the same matrix in C23 also affected alignment, which fell to 3/4. | 1.0 |
| [Reversed margin control](tasks/t3y/environment/packet.txt) | [25/28](tasks/t3y/solution/ballot.json) | C20 reverses the historical ranking relative to P1 and C30. Alignment fell to 1/4. | 1.0 |

The [calibration checks](tasks-pass.json) passed. Signal and plan marks held steady. All three reviews recognized the implemented screen and the need for independent validation. Only the two deliberately changed packets contained the defects. Each changed one line while preserving the original reported results. Neither altered notebook ran. The evidence differs from earlier submissions, so a change in grades would not measure improvement.

## Findings for the candidate

The raw model ties length at 47/67 and trails it 13/25 versus 16/25 on similar lengths. Screening removes 18 duplicates and holds 18 pressure prompts, lifting intended selections from 22/72 to 56/72. The same 10 padded and six off-topic alternatives still win. Retention on development examples offers no independent estimate of false blocks.

The reviewer's proposed next experiment belongs in the two-week plan. Collect blinded comparisons at identical histories, include concise versus padded alternatives, and separate training and test histories before retraining. On 100 fresh, decisive, length-balanced comparisons, require at least 60 reviewer matches and improvement over the frozen scorer. That evidence is still missing. No model or submission changes followed the review.

## Reproduction and scope

The [frozen package](frozen/) contains the seven files in their proposed layout plus a copy of the assignment. The [runner](runner.txt) completed 24 code cells and two plots using a separately supplied CSV and cached MiniLM. A second execution matched the saved text in 18 cells and both PNGs. See [reproduction evidence](reproduction.json). A [before/after comparison](pairs.txt) found one changed need set, identical membership across all 346 pairs and unchanged reward features for 1,199 replies. A separate [owner check](parity.txt) matched all 196 cleared rewards to the batch scores within 0.00001. The other 49 replies received no reward. This additional check ran in memory after freezing and was absent from the review packet.

The [protocol](Protocol.md), [input hashes](inputs.json) and [manifest](manifest.json) record judge settings and evidence. Reviewers saw the substantive assignment pages, both memo pages, all 42 notebook cell sources and saved text, README, validation, runner, dependency pins and Git attributes. They saw no raw CSV, chart binaries, prior grades, answer keys or external links. Each isolated native OpenAI Codex reviewer saw one packet. Exact inference settings, build and cost were unavailable. The disclosure about five prior tasks refers to earlier work.

Harbor 0.25.0 replayed three fresh ballots locally with Docker. The oracle copied each saved review, and a separate offline verifier checked its fields, evidence quotations and arithmetic. Lint and dry runs passed. The [contract checks](contract.txt) accepted a valid prior ballot and rejected six malformed ones. The unchanged mechanical verifier also accepted an irrelevant quotation and a false interpretation. Semantic review of the cited evidence was therefore required. Docker image OS validation was skipped after an image lookup failed. All trials completed without exceptions or retries. No Hub publication or streaming.

| Local task | Job | Verified result | Trial log | Replay time |
|---|---|---|---|---:|
| [Current](tasks/f8c/task.toml) | [60ad6f8e-5ca5-48c2-8674-6526909b3253](jobs/tasks-f8c/result.json) | [Review](jobs/tasks-f8c/f8c__hp26Bp9/verifier/review.json) | [Log](jobs/tasks-f8c/f8c__hp26Bp9/trial.log) | 31.4 s |
| [Duration](tasks/n4k/task.toml) | [f339bf5c-9550-401d-a8c1-1f2fc78bb178](jobs/tasks-n4k/result.json) | [Review](jobs/tasks-n4k/n4k__XZDmNKC/verifier/review.json) | [Log](jobs/tasks-n4k/n4k__XZDmNKC/trial.log) | 31.4 s |
| [Margin](tasks/t3y/task.toml) | [d59ac9e2-5703-4cd0-82cf-d273a3faf8b1](jobs/tasks-t3y/result.json) | [Review](jobs/tasks-t3y/t3y__8y6PVCF/verifier/review.json) | [Log](jobs/tasks-t3y/t3y__8y6PVCF/trial.log) | 31.4 s |

Run `python3 -B verify.py --live` here to check the current files against the frozen package and reconcile the three jobs. Run `python3 -B test_contract.py` for the mechanical checks.
