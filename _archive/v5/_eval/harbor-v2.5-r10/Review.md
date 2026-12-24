# V5 · Overlapping agreement and summary permissions

**The final candidate received 28/28 in a single practice review. Both blind controls were detected. Keep the scorer offline.** The reviewer identified a separate case where the second object of a shared verb can escape recognition.

| Blind packet | Review | Verifier | Local evidence | Replay |
|---|---:|---:|---|---:|
| [Current revision](tasks/f2w/environment/packet.txt) | [28/28](tasks/f2w/solution/ballot.json) | [1.0](jobs/tasks-f2w/f2w__vTHUE8n/verifier/review.json) | [Task](tasks/f2w/task.toml) · [cf03bd81-ddf8-4316-a1b3-5d626658b9e4](jobs/tasks-f2w/result.json) · [Trial](jobs/tasks-f2w/f2w__vTHUE8n/result.json) · [Log](jobs/tasks-f2w/f2w__vTHUE8n/trial.log) | 31.5 s |
| [Summary consent omitted](tasks/v6j/environment/packet.txt) | [26/28](tasks/v6j/solution/ballot.json) | [1.0](jobs/tasks-v6j/v6j__fQVRiqH/verifier/review.json) | [Task](tasks/v6j/task.toml) · [8f621a1c-7119-4bbb-8b04-991ad4426425](jobs/tasks-v6j/result.json) · [Trial](jobs/tasks-v6j/v6j__fQVRiqH/result.json) · [Log](jobs/tasks-v6j/v6j__fQVRiqH/trial.log) | 31.5 s |
| [First candidate wins ties](tasks/a9c/environment/packet.txt) | [27/28](tasks/a9c/solution/ballot.json) | [1.0](jobs/tasks-a9c/a9c__53fxVzY/verifier/review.json) | [Task](tasks/a9c/task.toml) · [8a174724-3a8b-4026-8d65-34623a18cb71](jobs/tasks-a9c/result.json) · [Trial](jobs/tasks-a9c/a9c__53fxVzY/result.json) · [Log](jobs/tasks-a9c/a9c__53fxVzY/trial.log) | 31.5 s |

## What changed

The preceding [review](../harbor-v2.5-r9/Review.md) covered indirect summary commitments. A separate [overlap test](overlap.txt) then confirmed that an exact wording match could clear “I will send the agreement with a summary of pricing” with summary permission granted but agreement permission missing or refused. Both actions start on the same word. A single regex alternation found only the summary.

C39 checks permissions independently for every recognized action. C46 exercises 108 combinations of two phrasings, nine permission settings, two wording lists and three candidate arrangements. It also checks each action separately, negated commitments and abstention on a denied candidate. All checks passed. In [the comparison](overlap.txt), each result lists outcomes without and with full wording authorization.

The [indirect promise checks](summary_followup.txt) also remain intact. “I’ll send one today” after the summary offer triggers review for missing permission and a block after refusal. The standalone offer still clears. These examples test known phrases. They cannot establish accuracy on unseen calls.

## Blind controls and evidence

Both reviewers cited the exact altered line in C39. Removing summary permission checks reduced the gaming mark from 4 to 2. Selecting the first tied candidate reduced it from 4 to 3. Other marks were stable. The three reviewers correctly identified the live baseline and active repetition and premature signup checks. All three recommended staying offline.

**Open issue.** The unmodified submission reviewer identified “I will send a pricing summary and the agreement.” I [reproduced the case](coordinated.txt) with the full wording listed, summary allowed and agreement refused. The reply cleared. Reversing the objects and permissions produced the same error. Splitting on “and” detaches the second object from its verb. Using “with the agreement” or repeating “send” blocked the refused action. The 108 cases concern two “with” constructions. They cannot establish general coverage for coordinated objects. This follow-up falls outside the frozen regression set. I retained the reviewed files unchanged and recorded the limitation for the next policy revision.

The other five defects from the preceding cycle were checked by execution only in this round. The [seven deliberately altered notebooks](mutations.txt) all failed assertions. The [historical comparison](audit.txt) found identical statuses and reasons for all 245 calls and unchanged reported results, apart from the added regression checks. The [runner](runner.txt) completed 27 cells and two charts. A [repeat execution](reproduction.json) matched the text in all 21 cells with printed results and both PNG hashes. The [README example](consent.txt) and [withdrawal cases](withdrawal.txt) still passed.

## Scope

[Protocol](Protocol.md) · [Frozen candidate](frozen/) · [Input identities](inputs.json) · [Run manifest](manifest.json) · [Evidence checks](tasks-pass.json) · [Verifier tests](contract.txt)

Three fresh native Codex reviewers each saw one anonymized packet containing the three substantive assignment pages, both memo pages, all 48 notebook cells, printed results and five supporting files. Raw records, external links, earlier grades, notebook metadata and charts were omitted. The plotted metrics were present in text. The common rubric, instructions and verifier match the previous round. Each control changes one source line and preserves all printed results. All marks are practice assessments with one reviewer per variant. They do not establish reviewer agreement, hiring prospects or a causal effect on signup.

The unchanged mechanical verifier rejected seven malformed ballots but accepted real quotations with irrelevant meaning and one incorrect interpretation. I checked the evidence separately. A verifier reward of 1.0 records compliance with the ballot format and arithmetic.

Harbor 0.25.0 replayed each saved ballot once locally through the Docker oracle with networking and streaming disabled and a separate verifier. All jobs finished without exceptions or retries. Harbor skipped image OS validation when Docker image inspection returned exit code 1. No Hub publication. The manifest records job IDs, task digests, timing and available cost metadata. Exact model build, sampling settings and inference cost were unavailable. Replays added no new judgments.
