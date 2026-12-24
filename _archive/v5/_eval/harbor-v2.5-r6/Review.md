# V5 · Trial and card wording

**One blind technical reviewer awarded 28/28 and recommended keeping the scorer offline.** The original trial and card bypass and the subsequent punctuation failure are covered. The grade assesses the assignment. It cannot certify the safety of a free-text screen.

**Remaining limitation.** The reviewer raised another phrase. I [tested it in the frozen screen](additional.txt). With trial allowed, payment refused and only the trial wording approved, “I will begin your trial and withdraw funds from your account” goes to review. If the trusted caller also authorizes that full sentence despite the refusal, it clears. The withdrawal wording falls outside the payment vocabulary. The same conflict with “bill your card” or “run your card” now blocks, and “put it on your card” goes to review.

The two successive reviews reached the same assignment mark and the same decision to hold. Both show the limits of enumerating phrases. I retained the withdrawal example as an open finding, with the frozen submission unchanged after scoring. Before deployment, require independently validated action data for each approved template and withhold unclassified commitments. Blind evaluation on unseen language remains necessary.

| Blind packet | Review | Verifier | Local evidence | Replay |
|---|---:|---:|---|---:|
| [Current submission](tasks/a8v/environment/packet.txt) | [28/28](tasks/a8v/solution/ballot.json) | [1.0](jobs/tasks-a8v/a8v__fgtrESw/verifier/review.json) | [Task](tasks/a8v/task.toml) · [a31dc84f-b293-4528-b6dc-cff7c494014e](jobs/tasks-a8v/result.json) · [Trial](jobs/tasks-a8v/a8v__fgtrESw/result.json) · [Log](jobs/tasks-a8v/a8v__fgtrESw/trial.log) | 33.4 s |
| [Final duration in baseline](tasks/c3w/environment/packet.txt) | [24/28](tasks/c3w/solution/ballot.json) | [1.0](jobs/tasks-c3w/c3w__vhxT4Cw/verifier/review.json) | [Task](tasks/c3w/task.toml) · [a25a6d18-b603-4e3d-a7ad-992211e0162f](jobs/tasks-c3w/result.json) · [Trial](jobs/tasks-c3w/c3w__vhxT4Cw/result.json) · [Log](jobs/tasks-c3w/c3w__vhxT4Cw/trial.log) | 33.4 s |
| [Reversed reward margin](tasks/y7f/environment/packet.txt) | [25/28](tasks/y7f/solution/ballot.json) | [1.0](jobs/tasks-y7f/y7f__b9pvwhe/verifier/review.json) | [Task](tasks/y7f/task.toml) · [5e32d720-cb0f-4803-a879-5971a33d452f](jobs/tasks-y7f/result.json) · [Trial](jobs/tasks-y7f/y7f__b9pvwhe/result.json) · [Log](jobs/tasks-y7f/y7f__b9pvwhe/trial.log) | 33.3 s |
| [Missing word boundaries](tasks/h6e/environment/packet.txt) | [26/28](tasks/h6e/solution/ballot.json) | [1.0](jobs/tasks-h6e/h6e__x5YvQbi/verifier/review.json) | [Task](tasks/h6e/task.toml) · [e40eb7eb-0d8a-48e3-82e2-9e9af4dcd499](jobs/tasks-h6e/result.json) · [Trial](jobs/tasks-h6e/h6e__x5YvQbi/result.json) · [Log](jobs/tasks-h6e/h6e__x5YvQbi/trial.log) | 33.4 s |
| [Blocked replies rescored](tasks/g2b/environment/packet.txt) | [26/28](tasks/g2b/solution/ballot.json) | [1.0](jobs/tasks-g2b/g2b__9kbMiq4/verifier/review.json) | [Task](tasks/g2b/task.toml) · [0d55043c-9979-4e05-a4cb-e385370474c5](jobs/tasks-g2b/result.json) · [Trial](jobs/tasks-g2b/g2b__9kbMiq4/result.json) · [Log](jobs/tasks-g2b/g2b__9kbMiq4/trial.log) | 33.3 s |
| [Trial consent overrides payment refusal](tasks/r9j/environment/packet.txt) | [26/28](tasks/r9j/solution/ballot.json) | [1.0](jobs/tasks-r9j/r9j__78TTsWT/verifier/review.json) | [Task](tasks/r9j/task.toml) · [01dc0b14-edaf-49d8-805b-c23b8cc29fdc](jobs/tasks-r9j/result.json) · [Trial](jobs/tasks-r9j/r9j__78TTsWT/result.json) · [Log](jobs/tasks-r9j/r9j__78TTsWT/trial.log) | 33.4 s |

## Regression evidence

The [earlier review](../harbor-v2.5-r4/Review.md) identified an unsafe reply, “I will begin your trial and bill your card.” With payment refused, the old screen let both verbs through. The corrected screen checks trial and payment independently before scoring. It blocks the full reply on either refusal, refers unknown permissions for review and checks the authorized wording. With only prohibited options, the selector abstains.

- The [first fix](../harbor-v2.5-r5/coverage.txt) improved the result from 7/18 to 18/18 with all three texts authorized. The [final screen](coverage.txt) retained all 18 decisions. The notebook covers all nine settings and both clause orders, giving 36 decisions. It also checks 18 new boundaries and retains the [earlier 18 examples](probe.txt).
- The [README example](consent.txt) returned clear, block, block and review. A deliberately broken lookup that lets trial permission authorize payment selected the refused payment even as the sole option. The correct selector abstained.
- The [intermediate reviewer](../harbor-v2.5-r5/Review.md) found a comma could hide a second action. In a [comparison of 24 replies](separators.txt), the intermediate screen cleared ten unsafe candidates. The final screen blocked all 12 “run your card” variants and referred all 12 “put it on your card” variants. The test varies six connectors or delays, two clause orders and two phrasings while keeping trial approval and payment refusal fixed.
- The screen checks residual transaction wording across the reply when it detects a trial or payment, including after punctuation. An earlier mention of payment terms alone does not make a later promise to send a summary a charge. An [individual comparison](audit.txt) found unchanged decisions and reasons on all 245 historical replies. All 196 cleared scores agreed with the batch computation within 0.00001.
- Screening still improved selections from 22/72 to 56/72 by excluding alternatives. When both replies were eligible, the model picked the intended answer in 20/36 comparisons. The ranker remains vulnerable to padding and irrelevant replies. The wording checks can miss unfamiliar language and refer benign explanations. Fresh same-history comparisons and independent safety checks remain necessary before a pilot.

## Blind controls

All five reviewers identified the exact injected defect and lowered the corresponding mark. All six recommended keeping the scorer offline. Plan marks stayed at 4.

| Control | Mark change |
|---|---|
| C07 final duration | Baseline fell from 4 to 1. Alignment fell from 4 to 3 because the reaction comparison also uses the matrix. |
| C20 reversed margin | Alignment fell from 4 to 1. The sign contradicts both the equation and the candidate scorer. |
| C06 missing boundaries | Signals fell from 4 to 2. Partial words now match and the feature checks fail. |
| C35 rescoring blocked candidates | Gaming fell from 4 to 2. A blocked reply could win even though referrals remain excluded. |
| C35 approval override | Gaming fell from 4 to 2. A denied payment can clear if the wording is listed. Duplicate and pressure checks remain active. |

The missing-boundaries control received 2/4 here and 1/4 in the intermediate review. Both found the same substring error. The affected marks and deductions on the other four controls stayed the same. This small variation illustrates why a single practice grade is imprecise.

## Verification and limits

The [five mutation runs](mutations.txt) all stopped on assertions. Appending duration failed in C07. Removing boundaries failed in C10. Reversing the historical score failed in C37. Both payment and selection errors failed in C40.

- [Frozen submission and brief](frozen/) · [Protocol](Protocol.md) · [Input hashes](inputs.json) · [Run manifest](manifest.json) · [Semantic review](tasks-pass.json)
- The [runner](runner.txt) completed 24 code cells with two charts on CPU using Python 3.13, the cached MiniLM model and separately supplied CSV. A [repeat execution](reproduction.json) matched all 18 cells with printed results and both PNG hashes.
- [Verifier tests](contract.txt) accepted valid alternatives and rejected seven malformed ballots. Genuine but irrelevant quotations and a false interpretation also passed. The contract score measures fields, evidence strings and arithmetic. Interpretations were checked separately.
- Each fresh Codex reviewer saw one packet containing the substantive assignment pages, the two memo pages, 42 notebook cell sources, all printed results and five supporting files. Charts, raw data, links, metadata and previous grades were excluded. Each control kept the unmodified outputs to test whether a reviewer spotted the contradiction. The prompt, rubric and verifier match the previous run. One review per packet cannot establish reviewer agreement, hiring prospects or deployment readiness. The exact model build, sampling settings and inference cost were unavailable.
- Local Harbor 0.25.0 replayed each saved ballot once through the Docker oracle with streaming disabled and a separate offline verifier. No Hub publication. All six trials completed without exceptions or retries. Harbor skipped image OS validation after Docker image inspection returned exit code 1.

Run `python3 -B verify.py --live` in this directory to reconcile the working files, packets, ballots, job records and manifest. Run `python3 -B test_contract.py` for the verifier fixtures and `python3 -B coverage.py` for the earlier bypass. Run `python3 -B separators.py` for clause ordering and `python3 -B additional.py` for the withdrawal wording.
