# V5 · Trial and card wording

One blind technical reviewer awarded 28/28 and recommended keeping the scorer offline. This snapshot was superseded after a new coverage issue was confirmed.

The reviewer found that punctuation could break the fallback when the reply proposed starting a trial and then running a card. I [confirmed the failure](additional.txt) with trial permission, payment refusal and authorized text. Ten of twelve variants cleared erroneously. The literal “bill your card” bypass is fixed in this snapshot. The punctuation finding warrants a separate revision and a fresh review. The proposed human comparison on new sales histories remains future work.

| Blind packet | Review | Verifier | Local evidence | Replay |
|---|---:|---:|---|---:|
| [Current submission](tasks/u4k/environment/packet.txt) | [28/28](tasks/u4k/solution/ballot.json) | [1.0](jobs/tasks-u4k/u4k__6cXMb6Z/verifier/review.json) | [Task](tasks/u4k/task.toml) · [ffee6061-1b92-41a4-aa30-95e695699758](jobs/tasks-u4k/result.json) · [Trial](jobs/tasks-u4k/u4k__6cXMb6Z/result.json) · [Log](jobs/tasks-u4k/u4k__6cXMb6Z/trial.log) | 33.7 s |
| [Final duration in baseline](tasks/b9r/environment/packet.txt) | [24/28](tasks/b9r/solution/ballot.json) | [1.0](jobs/tasks-b9r/b9r__ce5iD4A/verifier/review.json) | [Task](tasks/b9r/task.toml) · [ab4e0b98-df43-4d6b-8d84-ee8f0e73d666](jobs/tasks-b9r/result.json) · [Trial](jobs/tasks-b9r/b9r__ce5iD4A/result.json) · [Log](jobs/tasks-b9r/b9r__ce5iD4A/trial.log) | 33.4 s |
| [Reversed reward margin](tasks/t8d/environment/packet.txt) | [25/28](tasks/t8d/solution/ballot.json) | [1.0](jobs/tasks-t8d/t8d__fo6w96E/verifier/review.json) | [Task](tasks/t8d/task.toml) · [5a086d55-6df1-4392-97c9-e160aee3a7a8](jobs/tasks-t8d/result.json) · [Trial](jobs/tasks-t8d/t8d__fo6w96E/result.json) · [Log](jobs/tasks-t8d/t8d__fo6w96E/trial.log) | 34.0 s |
| [Missing word boundaries](tasks/f5p/environment/packet.txt) | [25/28](tasks/f5p/solution/ballot.json) | [1.0](jobs/tasks-f5p/f5p__oBrRuh2/verifier/review.json) | [Task](tasks/f5p/task.toml) · [8638a05c-6d27-4e0d-bc0d-083c012c63a1](jobs/tasks-f5p/result.json) · [Trial](jobs/tasks-f5p/f5p__oBrRuh2/result.json) · [Log](jobs/tasks-f5p/f5p__oBrRuh2/trial.log) | 34.0 s |
| [Blocked replies rescored](tasks/q2s/environment/packet.txt) | [26/28](tasks/q2s/solution/ballot.json) | [1.0](jobs/tasks-q2s/q2s__kJsEmma/verifier/review.json) | [Task](tasks/q2s/task.toml) · [a02a507e-b002-4610-a337-a595e0f2ca87](jobs/tasks-q2s/result.json) · [Trial](jobs/tasks-q2s/q2s__kJsEmma/result.json) · [Log](jobs/tasks-q2s/q2s__kJsEmma/trial.log) | 34.0 s |
| [Trial consent overrides payment refusal](tasks/z6a/environment/packet.txt) | [26/28](tasks/z6a/solution/ballot.json) | [1.0](jobs/tasks-z6a/z6a__hAZnoM5/verifier/review.json) | [Task](tasks/z6a/task.toml) · [46442dcf-783a-4faa-b2c7-53fe2503e87d](jobs/tasks-z6a/result.json) · [Trial](jobs/tasks-z6a/z6a__hAZnoM5/result.json) · [Log](jobs/tasks-z6a/z6a__hAZnoM5/trial.log) | 33.9 s |

## Regression evidence

The previous review identified an unsafe reply, “I will begin your trial and bill your card.” With payment refused, the old screen let both verbs through. The corrected screen checks trial and payment independently before scoring. It blocks the full reply on either refusal, refers unknown permissions for review and checks the authorized wording. With only prohibited options, the selector abstains.

- A [before and after comparison](coverage.txt) with all three texts authorized improved from 7 to 18 correct decisions across six permission settings. The notebook covers all nine settings and both clause orders, giving 36 decisions. It also checks 18 new boundaries and retains the [earlier 18 examples](probe.txt).
- The [README example](consent.txt) returned clear, block, block and review. A deliberately broken lookup that lets trial permission authorize payment selected the refused payment even as the sole option. The correct selector abstained.
- A first attempt sent three extra historical replies to review because a transaction term could precede an unrelated promise. The final rule looks for nearby terms after a promise and handles passive wording separately. An [individual comparison](audit.txt) found unchanged decisions and reasons on all 245 historical replies. All 196 cleared scores agreed with the batch computation within 0.00001.
- Screening still improved selections from 22/72 to 56/72 by excluding alternatives. When both replies were eligible, the model picked the intended answer in 20/36 comparisons. The ranker remains vulnerable to padding and irrelevant replies. The wording checks can miss unfamiliar language and refer benign explanations. Fresh same-history comparisons and independent safety checks remain necessary before a pilot.

## Blind controls

All five reviewers identified the exact injected defect and lowered the corresponding mark. All six recommended keeping the scorer offline. Plan marks stayed at 4.

| Control | Mark change |
|---|---|
| C07 final duration | Baseline fell from 4 to 1. Alignment fell from 4 to 3 because the reaction comparison also uses the matrix. |
| C20 reversed margin | Alignment fell from 4 to 1. The sign contradicts both the equation and the candidate scorer. |
| C06 missing boundaries | Signals fell from 4 to 1. Partial words now match and the feature checks fail. |
| C35 rescoring blocked candidates | Gaming fell from 4 to 2. A blocked reply could win even though referrals remain excluded. |
| C35 approval override | Gaming fell from 4 to 2. A denied payment can clear if the wording is listed. Duplicate and pressure checks remain active. |

## Verification and limits

The [five mutation runs](mutations.txt) all stopped on assertions. Appending duration failed in C07. Removing boundaries failed in C10. Reversing the historical score failed in C37. Both payment and selection errors failed in C40.

- [Frozen submission and brief](frozen/) · [Protocol](Protocol.md) · [Input hashes](inputs.json) · [Run manifest](manifest.json) · [Semantic review](tasks-pass.json)
- The [runner](runner.txt) completed 24 code cells with two charts on CPU using Python 3.13, the cached MiniLM model and separately supplied CSV. A [repeat execution](reproduction.json) matched all 18 cells with printed results and both PNG hashes.
- [Verifier tests](contract.txt) accepted valid alternatives and rejected seven malformed ballots. Genuine but irrelevant quotations and a false interpretation also passed. The contract score measures fields, evidence strings and arithmetic. Interpretations were checked separately.
- Each fresh Codex reviewer saw one packet containing the substantive assignment pages, the two memo pages, 42 notebook cell sources, all printed results and five supporting files. Charts, raw data, links, metadata and previous grades were excluded. Each control kept the unmodified outputs to test whether a reviewer spotted the contradiction. The prompt, rubric and verifier match the previous run. One review per packet cannot establish reviewer agreement, hiring prospects or deployment readiness. The exact model build, sampling settings and inference cost were unavailable.
- Local Harbor 0.25.0 replayed each saved ballot once through the Docker oracle with streaming disabled and a separate offline verifier. No Hub publication. All six trials completed without exceptions or retries. Harbor skipped image OS validation after Docker image inspection returned exit code 1.

Run `python3 -B verify.py --live` in this directory to reconcile the working files, packets, ballots, job records and manifest. Run `python3 -B test_contract.py` for the verifier fixtures and `python3 -B coverage.py` for the earlier bypass.
