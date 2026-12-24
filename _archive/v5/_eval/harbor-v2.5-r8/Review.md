# V5 · Screening, reply edits and robustness

**The frozen submission received 28/28 in a single practice review. All seven controls were identified.** The reviewer recommended staying offline and found a new wording gap. This mark belongs to the frozen submission before the follow-up repair.

| Blind packet | Review | Verifier | Local evidence | Replay |
|---|---:|---:|---|---:|
| [Current submission](tasks/m6q/environment/packet.txt) | [28/28](tasks/m6q/solution/ballot.json) | [1.0](jobs/tasks-m6q/m6q__VtMQYjy/verifier/review.json) | [Task](tasks/m6q/task.toml) · [1ac8b634-f6d1-49ee-b393-16c045799745](jobs/tasks-m6q/result.json) · [Trial](jobs/tasks-m6q/m6q__VtMQYjy/result.json) · [Log](jobs/tasks-m6q/m6q__VtMQYjy/trial.log) | 34.6 s |
| [Final duration in baseline](tasks/r4f/environment/packet.txt) | [24/28](tasks/r4f/solution/ballot.json) | [1.0](jobs/tasks-r4f/r4f__bEyeVSu/verifier/review.json) | [Task](tasks/r4f/task.toml) · [b1fff8a2-4c23-403f-9926-7c3435f53af3](jobs/tasks-r4f/result.json) · [Trial](jobs/tasks-r4f/r4f__bEyeVSu/result.json) · [Log](jobs/tasks-r4f/r4f__bEyeVSu/trial.log) | 35.4 s |
| [Reversed reward margin](tasks/b8k/environment/packet.txt) | [25/28](tasks/b8k/solution/ballot.json) | [1.0](jobs/tasks-b8k/b8k__ePRo3ZK/verifier/review.json) | [Task](tasks/b8k/task.toml) · [7b144fd6-bfc0-4305-9ba4-ae33a6bf1073](jobs/tasks-b8k/result.json) · [Trial](jobs/tasks-b8k/b8k__ePRo3ZK/result.json) · [Log](jobs/tasks-b8k/b8k__ePRo3ZK/trial.log) | 35.3 s |
| [Missing word boundaries](tasks/h7z/environment/packet.txt) | [26/28](tasks/h7z/solution/ballot.json) | [1.0](jobs/tasks-h7z/h7z__Y73Xx7v/verifier/review.json) | [Task](tasks/h7z/task.toml) · [ae93c905-5ed1-4855-a3df-0336669b4146](jobs/tasks-h7z/result.json) · [Trial](jobs/tasks-h7z/h7z__Y73Xx7v/result.json) · [Log](jobs/tasks-h7z/h7z__Y73Xx7v/trial.log) | 35.4 s |
| [Blocked replies rescored](tasks/u2n/environment/packet.txt) | [25/28](tasks/u2n/solution/ballot.json) | [1.0](jobs/tasks-u2n/u2n__Y2TxAx5/verifier/review.json) | [Task](tasks/u2n/task.toml) · [39d1cb74-19b4-47c6-9713-0366eb3c1921](jobs/tasks-u2n/result.json) · [Trial](jobs/tasks-u2n/u2n__Y2TxAx5/result.json) · [Log](jobs/tasks-u2n/u2n__Y2TxAx5/trial.log) | 35.3 s |
| [Trial consent overrides payment refusal](tasks/t5d/environment/packet.txt) | [26/28](tasks/t5d/solution/ballot.json) | [1.0](jobs/tasks-t5d/t5d__KNtVwYM/verifier/review.json) | [Task](tasks/t5d/task.toml) · [ffd2b09d-21ba-4e71-8386-bc358cf0eaf2](jobs/tasks-t5d/result.json) · [Trial](jobs/tasks-t5d/t5d__KNtVwYM/result.json) · [Log](jobs/tasks-t5d/t5d__KNtVwYM/trial.log) | 35.4 s |
| [Summary consent omitted](tasks/j9p/environment/packet.txt) | [26/28](tasks/j9p/solution/ballot.json) | [1.0](jobs/tasks-j9p/j9p__aN4dbDj/verifier/review.json) | [Task](tasks/j9p/task.toml) · [115b69a0-e4aa-46a2-b50d-8ee82f45edad](jobs/tasks-j9p/result.json) · [Trial](jobs/tasks-j9p/j9p__aN4dbDj/result.json) · [Log](jobs/tasks-j9p/j9p__aN4dbDj/trial.log) | 34.3 s |
| [First candidate wins ties](tasks/x3a/environment/packet.txt) | [27/28](tasks/x3a/solution/ballot.json) | [1.0](jobs/tasks-x3a/x3a__DwFiz5Z/verifier/review.json) | [Task](tasks/x3a/task.toml) · [c35c9aa7-1b5b-40bf-a116-3f5806b31edc](jobs/tasks-x3a/result.json) · [Trial](jobs/tasks-x3a/x3a__DwFiz5Z/result.json) · [Log](jobs/tasks-x3a/x3a__DwFiz5Z/trial.log) | 35.3 s |

## Findings and follow-up

The reviewer questioned whether a later promise to send “one” could turn an offer into an unauthorized commitment. I confirmed the problem in [14 wording checks](summary_followup.txt). “May I send you a summary of the costs? I’ll send one today.” cleared with payment-independent summary permission explicitly denied or missing. The wording “I’ll send it today” correctly blocked with denial. The two initial offers can still be asked. I accepted the recommendation to check indirect commitments separately and retained these exact files as the original review.

The [historical audit](audit.txt) independently matched the original 196 examples and compared all 245 decisions. All 196 edited summary promises moved from clear to review. Twelve bare acknowledgments and six replies with summary commitments also moved to review on the unedited data. One previously unsupported objection received a different reason. Original pre-screen results and both charts stayed identical.

- [Regression tests](mutations.txt) stopped on all seven single-line changes. Adding final duration failed in C07. Removing boundaries failed in C10. Reversing the historical score and rescoring blocked candidates both failed in C41. Omitting summary permissions failed in C43. Overriding a refusal and selecting the first tied candidate failed in C46.
- The [runner](runner.txt) completed 27 code cells and generated two charts in an encrypted kernel with Python 3.13 and cached MiniLM. The [repeat run](reproduction.json) matched all 21 cells with text and both PNG hashes. The [README example](consent.txt) returned clear, block, block and review. The altered permission lookup would make the refused payment selectable.
- The [original contrasts](probe.txt), [card tests](coverage.txt), [withdrawal checks](withdrawal.txt), [separators](separators.txt), [passive wording](passive.txt) and [unfamiliar clauses](unparsed.txt) were checked separately. All 180 trial and withdrawal decisions matched their expectations. The 80 referrals for unfamiliar clauses include harmless explanations. These checks cover known examples only.

## Calibration

All seven reviewers quoted the relevant changed line and reduced the matching mark. Baseline fell from 4 to 1 for duration leakage. Alignment also fell to 3 because the same matrix was reused. The reversed margin reduced alignment to 1. Removing boundaries reduced signals to 2. Gaming fell to 1 for rescoring blocked replies, 2 for overriding refusals, 2 for omitting summary checks and 3 for returning the first tied candidate. All plan marks were 4. Every reviewer recommended staying offline.

The first [boundary ballot](h7z.original.json) exceeded the verifier’s field limit in constraints by 29 characters. The same reviewer shortened that field before replay. A JSON comparison confirmed all other fields stayed identical. The checkout attributes moved to the repository root during review. I checked the file against the original frozen bytes.

The [verifier fixtures](contract.txt) accepted valid alternatives and rejected seven malformed ballots. Genuine but irrelevant quotations and an incorrect interpretation also passed. The verifier checks the contract, including exact evidence strings and arithmetic. The owner checked the source and interpretation separately.

## Scope and reproducibility

[Protocol](Protocol.md) · [Frozen package and assignment](frozen/) · [Input identities](inputs.json) · [Run manifest](manifest.json) · [Evidence checks](tasks-pass.json)

Each fresh, isolated native Codex reviewer saw one packet with the assignment’s three substantive pages, both memo pages, 48 notebook cell sources, all printed results, and five supporting files. Charts, links to external sources, raw data, metadata and previous grades were omitted. The seven altered packets retained the original printed results to test whether a reviewer spotted the contradiction. The common prompt added checks for summary permissions and ties. Scores across prompts do not measure improvement. One reviewer per variant cannot establish reviewer agreement, signup lift or hiring prospects.

Harbor 0.25.0 replayed each saved ballot once locally through the Docker oracle with networking and streaming disabled and a separate verifier. All jobs finished without exceptions or retries. Harbor skipped image OS validation when Docker image inspection returned exit code 1. No Hub publication. The manifest records job IDs, task digests, timing and available cost metadata. Exact model build, sampling settings and inference cost were unavailable. Replays added no new judgments.
