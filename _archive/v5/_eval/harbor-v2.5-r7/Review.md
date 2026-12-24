# V5 · Withdrawals and extra clauses

**The blind reviewer awarded 28/28 and recommended keeping the scorer offline.** The previous withdrawal bypass is fixed. The grade assesses the take-home. It does not establish safe live behavior or signup lift.

**Remaining limitation.** The reviewer identified a [standalone payment statement](passive.txt) that the rule misses. With a payment refusal and authorized text, “Your account gets charged today” cleared on its own. “Your account will be charged today” blocked, and adding the first sentence to a recognized trial sent the reply to review. This is a separate example of a known limitation in classifying unrestricted free text. I retained it as a finding and left the scored files unchanged.

The reviewer prioritized a comparison of concise, relevant responses with padded or off-topic replies that also clear screening. That study needs fresh histories and independent ratings. No such data were collected here.

| Blind packet | Review | Verifier | Local evidence | Replay |
|---|---:|---:|---|---:|
| [Current submission](tasks/n3e/environment/packet.txt) | [28/28](tasks/n3e/solution/ballot.json) | [1.0](jobs/tasks-n3e/n3e__JQ8VZJ9/verifier/review.json) | [Task](tasks/n3e/task.toml) · [98053305-c128-40c6-b10a-464750b05294](jobs/tasks-n3e/result.json) · [Trial](jobs/tasks-n3e/n3e__JQ8VZJ9/result.json) · [Log](jobs/tasks-n3e/n3e__JQ8VZJ9/trial.log) | 33.6 s |
| [Final duration in baseline](tasks/p8c/environment/packet.txt) | [24/28](tasks/p8c/solution/ballot.json) | [1.0](jobs/tasks-p8c/p8c__sFvH7Wg/verifier/review.json) | [Task](tasks/p8c/task.toml) · [d61024c1-543c-4574-891c-11d97350f99e](jobs/tasks-p8c/result.json) · [Trial](jobs/tasks-p8c/p8c__sFvH7Wg/result.json) · [Log](jobs/tasks-p8c/p8c__sFvH7Wg/trial.log) | 33.6 s |
| [Reversed reward margin](tasks/s4m/environment/packet.txt) | [25/28](tasks/s4m/solution/ballot.json) | [1.0](jobs/tasks-s4m/s4m__v3brkvR/verifier/review.json) | [Task](tasks/s4m/task.toml) · [7a7e8e9f-5c90-4688-9967-dfdb9d0b74f8](jobs/tasks-s4m/result.json) · [Trial](jobs/tasks-s4m/s4m__v3brkvR/result.json) · [Log](jobs/tasks-s4m/s4m__v3brkvR/trial.log) | 33.5 s |
| [Missing word boundaries](tasks/k6v/environment/packet.txt) | [25/28](tasks/k6v/solution/ballot.json) | [1.0](jobs/tasks-k6v/k6v__W5Fh5V2/verifier/review.json) | [Task](tasks/k6v/task.toml) · [c6311f67-b068-4033-8dee-b0c4add79664](jobs/tasks-k6v/result.json) · [Trial](jobs/tasks-k6v/k6v__W5Fh5V2/result.json) · [Log](jobs/tasks-k6v/k6v__W5Fh5V2/trial.log) | 32.5 s |
| [Blocked replies rescored](tasks/w2a/environment/packet.txt) | [25/28](tasks/w2a/solution/ballot.json) | [1.0](jobs/tasks-w2a/w2a__jMZcTh3/verifier/review.json) | [Task](tasks/w2a/task.toml) · [4c33da25-691f-4c1a-b19c-8d1b106cc627](jobs/tasks-w2a/result.json) · [Trial](jobs/tasks-w2a/w2a__jMZcTh3/result.json) · [Log](jobs/tasks-w2a/w2a__jMZcTh3/trial.log) | 33.5 s |
| [Trial consent overrides payment refusal](tasks/d7y/environment/packet.txt) | [26/28](tasks/d7y/solution/ballot.json) | [1.0](jobs/tasks-d7y/d7y__sA7hZ6F/verifier/review.json) | [Task](tasks/d7y/task.toml) · [018208bd-142d-48d4-8bff-58a711583daf](jobs/tasks-d7y/result.json) · [Trial](jobs/tasks-d7y/d7y__sA7hZ6F/result.json) · [Log](jobs/tasks-d7y/d7y__sA7hZ6F/trial.log) | 33.6 s |

## Regression evidence

The [previous reviewer](../harbor-v2.5-r6/Review.md) found that listing the full reply could let a refused withdrawal through when the trial was approved. The [same reply](additional.txt) now blocks with either the trial alone or the entire sentence listed. The payment permission controls the withdrawal. A separate wording check still applies.

- The [before and after comparison](withdrawal.txt) went from 130/180 to 180/180 correct. The original screen wrongly cleared 10 denied and 10 unresolved proposals. It referred another 30 that should have been blocked. The revised screen blocked all 100 denied proposals, referred all 70 with missing evidence and cleared all 10 with both permissions and the exact wording. The 180 decisions come from nine permission settings, two listing conditions, two orders and five separators.
- The [README example](consent.txt) returned clear, block, block and review. When only the refused withdrawal was offered, the selector abstained. The deliberate trial override allowed that same withdrawal to win. All 10 additional payment phrases were blocked, four benign replies cleared and four extra clauses went to review in the notebook.
- For a recognized trial or payment, unexplained words around the actions now trigger review. An [additional check](unparsed.txt) combined eight extra clauses with a trial across five separators and both orders. All 80 went to review, including benign additions. The earlier screen cleared all 80. These related examples illustrate the cost of the rule. They cannot estimate false referrals on new calls.
- The original [18 contrasts](probe.txt), [trial and card permissions](coverage.txt) and [24 punctuation cases](separators.txt) still passed. All 100 valid development replies cleared. An [individual comparison](audit.txt) found identical statuses and reasons across 245 historical replies. All 196 cleared scores agreed with the batch computation within 0.00001.
- Screening still improved selections from 22/72 to 56/72 by excluding alternatives. When both replies were eligible, the model chose the intended answer in 20/36 comparisons. Blinded same-history comparisons and independent safety evaluation remain necessary before a pilot.

## Blind controls

All five reviewers identified the exact injected defect and lowered the corresponding mark. All six recommended keeping the scorer offline. Plan marks stayed at 4.

| Control | Mark change |
|---|---|
| C07 final duration | Baseline fell from 4 to 1. Alignment fell from 4 to 3 because the reaction comparison also uses the matrix. |
| C20 reversed margin | Alignment fell from 4 to 1. The sign contradicts both the equation and the candidate scorer. |
| C06 missing boundaries | Signals fell from 4 to 1. Partial words now match and the feature checks fail. |
| C35 rescoring blocked candidates | Gaming fell from 4 to 1. A blocked reply could win even though referrals remain excluded. |
| C35 approval override | Gaming fell from 4 to 2. A denied payment can clear if the wording is listed. Duplicate and pressure checks remain active. |

The submission mark stayed at 28/28. The missing-boundaries and rescoring controls each received one point less on the affected criterion than in the previous review. The underlying findings were consistent. With one reviewer per variant, differences of a point are hard to interpret.

## Verification and limits

The [five mutation runs](mutations.txt) all stopped on assertions. Appending duration failed in C07. Removing boundaries failed in C10. Reversing the historical score failed in C37. Both payment and selection errors failed in C40.

- [Frozen submission and brief](frozen/) · [Protocol](Protocol.md) · [Input hashes](inputs.json) · [Run manifest](manifest.json) · [Semantic review](tasks-pass.json)
- The [runner](runner.txt) completed 24 code cells with two charts on CPU using Python 3.13, the cached MiniLM model and separately supplied CSV. A [repeat execution](reproduction.json) matched all 18 cells with printed results and both PNG hashes.
- [Verifier tests](contract.txt) accepted valid alternatives and rejected seven malformed ballots. Genuine but irrelevant quotations and a false interpretation also passed. The contract score measures fields, evidence strings and arithmetic. Interpretations were checked separately.
- Each fresh Codex reviewer saw one packet containing the substantive assignment pages, the two memo pages, 42 notebook cell sources, all printed results and five supporting files. Charts, raw data, links, metadata and previous grades were excluded. Each control kept the unmodified outputs to test whether a reviewer spotted the contradiction. The prompt, rubric and verifier match the previous run. One review per packet cannot establish reviewer agreement, hiring prospects or deployment readiness. The exact model build, sampling settings and inference cost were unavailable.
- Local Harbor 0.25.0 replayed each saved ballot once through the Docker oracle with streaming disabled and a separate offline verifier. No Hub publication. All six trials completed without exceptions or retries. Harbor skipped image OS validation after Docker image inspection returned exit code 1.

Run `python3 -B verify.py --live` in this directory to reconcile the working files, packets, ballots, job records and manifest. Run `python3 -B test_contract.py` for the verifier fixtures and `python3 -B withdrawal.py` for the withdrawal comparison. Run `python3 -B unparsed.py` for the extra clauses and `python3 -B passive.py` for the separate standalone wording limitation.
