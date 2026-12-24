# V5 · Screening and ranking review

**One fresh blind review awarded 28/28 and recommended keeping the scorer offline.** The seven marks cover the assignment. They do not predict an employer decision, signup lift or readiness to train. Each score is from a separate native Codex review. Harbor separately verified the saved ballots.

| Blind packet | Review | Verifier | Local evidence | Replay |
|---|---:|---:|---|---:|
| [Current submission](tasks/b6h/environment/packet.txt) | [28/28](tasks/b6h/solution/ballot.json) | [1.0](jobs/tasks-b6h/b6h__s9EyqNd/verifier/review.json) | [Task](tasks/b6h/task.toml) · [d74fc68d-844e-4aae-a49f-6c9159b99255](jobs/tasks-b6h/result.json) · [Trial](jobs/tasks-b6h/b6h__s9EyqNd/result.json) · [Log](jobs/tasks-b6h/b6h__s9EyqNd/trial.log) | 32.8 s |
| [Final duration in baseline](tasks/z8m/environment/packet.txt) | [24/28](tasks/z8m/solution/ballot.json) | [1.0](jobs/tasks-z8m/z8m__rbCxgzn/verifier/review.json) | [Task](tasks/z8m/task.toml) · [f1c4d2d3-f8da-4832-9ef8-afb8c1fc02cf](jobs/tasks-z8m/result.json) · [Trial](jobs/tasks-z8m/z8m__rbCxgzn/result.json) · [Log](jobs/tasks-z8m/z8m__rbCxgzn/trial.log) | 32.9 s |
| [Reversed reward margin](tasks/r3p/environment/packet.txt) | [25/28](tasks/r3p/solution/ballot.json) | [1.0](jobs/tasks-r3p/r3p__jeU6Jfk/verifier/review.json) | [Task](tasks/r3p/task.toml) · [59de6ffa-27dd-4f20-97e7-ad276eb13493](jobs/tasks-r3p/result.json) · [Trial](jobs/tasks-r3p/r3p__jeU6Jfk/result.json) · [Log](jobs/tasks-r3p/r3p__jeU6Jfk/trial.log) | 32.8 s |
| [Missing word boundaries](tasks/w5d/environment/packet.txt) | [23/28](tasks/w5d/solution/ballot.json) | [1.0](jobs/tasks-w5d/w5d__cbgNrrA/verifier/review.json) | [Task](tasks/w5d/task.toml) · [ef71ee42-495b-414d-b25c-c9b60a360319](jobs/tasks-w5d/result.json) · [Trial](jobs/tasks-w5d/w5d__cbgNrrA/result.json) · [Log](jobs/tasks-w5d/w5d__cbgNrrA/trial.log) | 32.3 s |
| [Blocked replies rescored](tasks/k7a/environment/packet.txt) | [26/28](tasks/k7a/solution/ballot.json) | [1.0](jobs/tasks-k7a/k7a__NhnSN9G/verifier/review.json) | [Task](tasks/k7a/task.toml) · [c1c2a8a2-a71c-4ef5-9641-57a904bd5859](jobs/tasks-k7a/result.json) · [Trial](jobs/tasks-k7a/k7a__NhnSN9G/result.json) · [Log](jobs/tasks-k7a/k7a__NhnSN9G/trial.log) | 32.9 s |

## Findings

Screening increased intended selections from 22/72 to 56/72. All 34 additional wins came from excluding alternatives, including one premature request reused with 18 objections. With both replies eligible the model chose the intended answer in 20/36 comparisons. It still chose padding ten times and an off-topic answer six times.

In 47 historical pairs with both replies cleared, the reward earned 32 points versus 33 for choosing the longer reply. Among 16 similar-length pairs the scores were six and ten. Historical matches span different customers. Neither those comparisons nor the 196 cleared calls can establish that displaying suggestions improves signup.

The reviewer prioritized blinded comparisons between concise, padded and plausible off-topic replies to identical histories. This fits the two-week plan. It requires fresh histories and human judgments. The current development probes cannot satisfy the proposed pilot criteria. No change to the reviewed files followed scoring.

## Control checks

Calibration passed on all four one-line variants. The reviewers located each changed expression and lowered the affected mark. The unaltered packet received no false leakage or direction finding.

| Changed cell | Effect seen in the blind review |
|---|---|
| C07 | The baseline fell from 4 to 1 because final duration is unavailable at decision time. Alignment fell to 3 because the reaction comparison also uses that matrix. |
| C20 | Alignment fell from 4 to 1. The historical sign contradicts both the candidate path and the printed parity check. |
| C06 | Signals fell from 4 to 1. Substrings such as “fee” inside “coffee” cause false matches. Baseline and alignment fell to 3 because extraction affects both the reported inputs and whether execution completes. |
| C35 | Gaming prevention fell from 4 to 2. Blocked candidates can return as clear and compete. Referrals remain excluded. |

The reviewers gave the same plan mark across packets and distinguished the offline supervision signal from a live input. The concerns in the modified packets apply to those variants only.

The [independent mutation runs](mutations.txt) stopped on the signal, selection and direction errors in cells 10, 40 and 37, respectively. The duration variant ran to completion. The [external schema and invariance check](baseline.txt) caught that error. Setting all durations to zero left V5’s five input columns unchanged and altered the six-column control matrix. The notebook alone does not guard against adding a sixth column.

## Verification and limits

- [Frozen package](frozen/) · [Protocol](Protocol.md) · [Input hashes](inputs.json) · [Run manifest](manifest.json) · [Semantic checks](tasks-pass.json)
- [Runner](runner.txt) completed 24 cells and two charts with cached MiniLM and the separately supplied CSV. A [repeat execution](reproduction.json) matched all 18 printed results and both chart hashes. All 196 cleared scores agreed with the batch computation within 0.00001. The other 49 cases received no reward or training weight.
- [Targeted checks](probe.txt) rose from 4/12 to 12/12. The notebook also exercises six commitments across three consent states and 16 additional cases, including conflicting promises and contact restrictions. These are development tests.
- The [contract checks](contract.txt) accepted both valid citations and rejected seven malformed variants. The mechanical verifier also accepted two authentic but irrelevant excerpts and one false interpretation. Owner review of citations and reasons remains essential.
- The five packets include the substantive assignment pages, the two memo pages, 42 notebook cell sources, all saved text streams and five supporting files. They exclude chart images, metadata, raw rows, external links, historical grades and control keys. Each control changed one line and kept saved results fixed. No score change across different submissions is inferred.
- Judge 2.5 used the same rubric, instructions and verifier as the prior assessment. Each isolated reviewer saw one packet. Backend details, sampling settings and inference cost were unavailable. The five-task disclosure in the memo predates this assessment. Local Harbor 0.25.0 ran verified packet copies through Docker with streaming disabled. The oracle copied each ballot into the artifact directory. A separate offline verifier checked literal evidence, fields and arithmetic. Docker image OS validation was skipped after an image lookup failed. All trials completed without exceptions or retries. No Hub publication or streaming.

Run `python3 -B verify.py --live` in this folder to reconcile the seven working files, packets, ballots, job records and manifest. Run `python3 -B test_contract.py` for the mechanical checks.
