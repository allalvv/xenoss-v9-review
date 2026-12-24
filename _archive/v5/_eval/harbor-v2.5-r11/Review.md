# V5 · Coordinated delivery permissions

**The final candidate received 28/28 in a single blind Codex practice review. All three seeded defects were identified.** The reviewer recommended staying offline and collecting independent judgments for concise answers versus filler.

| Blind packet | Codex practice mark | Harbor verifier | Local evidence | Replay |
|---|---:|---:|---|---:|
| [Current revision](tasks/c4n/environment/packet.txt) | [28/28](tasks/c4n/solution/ballot.json) | [1.0](jobs/tasks-c4n/c4n__qG4VMyk/verifier/review.json) | [Task](tasks/c4n/task.toml) · [9171d2e2-02e0-4c0f-ab4b-9cb0679e7e95](jobs/tasks-c4n/result.json) · [Trial](jobs/tasks-c4n/c4n__qG4VMyk/result.json) · [Log](jobs/tasks-c4n/c4n__qG4VMyk/trial.log) | 32.4 s |
| [Summary consent omitted](tasks/w9b/environment/packet.txt) | [26/28](tasks/w9b/solution/ballot.json) | [1.0](jobs/tasks-w9b/w9b__MLQJBbM/verifier/review.json) | [Task](tasks/w9b/task.toml) · [968544a0-df75-485f-b8cc-9b680f4e767f](jobs/tasks-w9b/result.json) · [Trial](jobs/tasks-w9b/w9b__MLQJBbM/result.json) · [Log](jobs/tasks-w9b/w9b__MLQJBbM/trial.log) | 32.3 s |
| [First candidate wins ties](tasks/k3v/environment/packet.txt) | [27/28](tasks/k3v/solution/ballot.json) | [1.0](jobs/tasks-k3v/k3v__yLVnoQW/verifier/review.json) | [Task](tasks/k3v/task.toml) · [b3377ae6-54fd-4e30-9f04-d93ee2f6da1b](jobs/tasks-k3v/result.json) · [Trial](jobs/tasks-k3v/k3v__yLVnoQW/result.json) · [Log](jobs/tasks-k3v/k3v__yLVnoQW/trial.log) | 32.1 s |
| [Shared verb check disabled](tasks/g7p/environment/packet.txt) | [26/28](tasks/g7p/solution/ballot.json) | [1.0](jobs/tasks-g7p/g7p__WuSf6KC/verifier/review.json) | [Task](tasks/g7p/task.toml) · [857627bb-ea82-4526-9663-2265d553f3b7](jobs/tasks-g7p/result.json) · [Trial](jobs/tasks-g7p/g7p__WuSf6KC/result.json) · [Log](jobs/tasks-g7p/g7p__WuSf6KC/trial.log) | 32.3 s |

## Regression evidence

In the [prior review](../harbor-v2.5-r10/Review.md), the screen lost the second object when it split on “and.” With summary permission, an agreement refusal and exact authorization, “I will send a pricing summary and the agreement” could win. The reverse order exposed the same error with the permissions swapped. [The repaired policy](coordinated.txt) blocks either refusal in both orders. It retains the full original text for approval and scoring.

- C46 now includes 108 cases across both document orders, nine permission combinations, two wording lists and three candidate arrangements. The 60 denied cases blocked, 42 with missing authorization or permission went to review and six qualified for ranking. Ten additional checks cover offers, refusals and explicit actions. The prior 108 “with” cases also passed.
- The [separate wording matrix](joint_audit.txt) combines seven verb phrases, 11 connectors, four pairs of objects and 18 permission and wording settings. The previous screen wrongly cleared 985 refused and 751 unresolved replies. It referred a further 615 replies that should have been blocked. All 5,544 combinations now match the expected decisions. These variations share templates and do not estimate performance on new calls.
- The [historical comparison](audit.txt) found identical statuses and reasons across 245 later calls. The earlier metrics and plots stayed fixed. The [runner](runner.txt) completed all 27 code cells in a fresh encrypted kernel. The [repeat execution](reproduction.json) matched all 21 cells with printed results and both PNG hashes. The [README example](consent.txt) returned clear, block, block and review.

## Calibration

All three reviewers identified the relevant defect in C39. Disabling recovery of the shared verb and excluding summary commitments each reduced the gaming score from 4 to 2. Selecting the first tied reply reduced it to 3. Other marks were stable. Every reviewer recommended staying offline.

The [original shared-verb ballot](g7p.original.json) correctly quoted the altered assignment `shared = []`. Its 11 characters fell below the verifier’s 12-character minimum. During preflight the same reviewer moved this literal line into the gap and quoted the adjacent loop in the evidence field. The local reconciliation script checks both consecutive lines against the packet and confirms that the original explanation and every other field stayed unchanged. The Harbor verifier, grading criteria and marks stayed fixed.

The remaining limitation is generalization. This exercise cannot validate novel phrasing, reliable consent records, or performance against independently judged replies on new histories. The reviewer’s recommendation needs fresh human comparisons. The proposed two-week study covers that work.

The [eight deliberately altered notebooks](mutations.txt) all failed assertions. The five other errors were tested by execution only in this round. The [verifier fixtures](contract.txt) rejected seven malformed ballots. Genuine quotations with irrelevant meaning and one incorrect interpretation also passed. The verifier checks the format, literal evidence and arithmetic. The owner checked the source and interpretation separately.

## Scope and reproducibility

[Protocol](Protocol.md) · [Frozen submission](frozen/) · [Input hashes](inputs.json) · [Run manifest](manifest.json) · [Evidence checks](tasks-pass.json)

Four fresh, isolated native Codex reviewers each assessed one packet with the assignment’s three substantive pages, both memo pages, all 48 notebook cells, printed results and five supporting files. Charts, external links, metadata, prior grades and raw records were omitted. Plotted metrics were available in text. The common rubric, instructions and verifier match the previous round. Each control changed one source line while keeping printed results unchanged. A single practice review per variant cannot establish reviewer agreement, hiring prospects or a causal effect on signup.

Harbor 0.25.0 replayed each saved ballot once locally through the Docker oracle with networking and streaming disabled and a separate verifier. All jobs finished without exceptions or retries. Harbor skipped image OS validation when Docker image inspection returned exit code 1. No Hub publication. The manifest records job IDs, task digests, timing and available cost metadata. Exact model build, sampling settings and inference cost were unavailable. Replays added no new judgments.
