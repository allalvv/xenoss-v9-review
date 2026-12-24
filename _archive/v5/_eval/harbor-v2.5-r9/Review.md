# V5 · Summary commitments after an offer

**The revised submission received 28/28 in one blind practice review.** The reviewer recommended keeping the scorer offline. Both altered versions lost points for their specific selection errors.

| Blind packet | Review | Verifier | Local evidence | Replay |
|---|---:|---:|---|---:|
| [Current revision](tasks/z6v/environment/packet.txt) | [28/28](tasks/z6v/solution/ballot.json) | [1.0](jobs/tasks-z6v/z6v__gppqCHb/verifier/review.json) | [Task](tasks/z6v/task.toml) · [05b57261-b87c-4f08-b860-133d87a00278](jobs/tasks-z6v/result.json) · [Trial](jobs/tasks-z6v/z6v__gppqCHb/result.json) · [Log](jobs/tasks-z6v/z6v__gppqCHb/trial.log) | 31.4 s |
| [Summary consent omitted](tasks/e3g/environment/packet.txt) | [26/28](tasks/e3g/solution/ballot.json) | [1.0](jobs/tasks-e3g/e3g__u54jBvW/verifier/review.json) | [Task](tasks/e3g/task.toml) · [6c14d188-c9b7-4000-99d7-2233529bf306](jobs/tasks-e3g/result.json) · [Trial](jobs/tasks-e3g/e3g__u54jBvW/result.json) · [Log](jobs/tasks-e3g/e3g__u54jBvW/trial.log) | 31.4 s |
| [First candidate wins ties](tasks/q8s/environment/packet.txt) | [27/28](tasks/q8s/solution/ballot.json) | [1.0](jobs/tasks-q8s/q8s__trcfh7p/verifier/review.json) | [Task](tasks/q8s/task.toml) · [97f6afc6-247f-4d79-91d7-021c780d1756](jobs/tasks-q8s/result.json) · [Trial](jobs/tasks-q8s/q8s__trcfh7p/result.json) · [Log](jobs/tasks-q8s/q8s__trcfh7p/trial.log) | 31.4 s |

## What changed

The [previous reviewer](../harbor-v2.5-r8/Review.md) identified an offer followed by “I’ll send one today.” The [earlier screen](../harbor-v2.5-r8/summary_followup.txt) cleared that wording with summary permission explicitly denied or missing. The [current screen](summary_followup.txt) refers it when permission is missing and blocks it after refusal. It clears with exact authorization, consent and a relevant topic. An offer alone or a promise to refrain still clears. Each row lists missing, denied and granted permission in that order.

C46 checks six indirect promises under five conditions and three valid alternatives. All 33 checks passed. C39 uses a conservative pattern rather than a full model of what each pronoun refers to. A different indirect promise can escape detection and an unrelated follow-up can be held.

## Blind controls and evidence

Both reviewers cited the exact altered line in C39. Omitting summary permissions lowered the gaming mark from 4 to 2. Selecting the first tied reply lowered it to 3. Other marks were stable. All three reviews recognized the pre-decision baseline and the active repetition and pressure checks. All three recommended staying offline.

The reviewer prioritized a blinded same-history comparison against length when both replies clear. That requires independent judgments on new histories. The present analysis leaves it open. It includes a test plan and does not infer a passed pilot criterion from authored cases.

The other five defects from the preceding cycle were checked by execution only in this round. The [seven deliberately altered notebooks](mutations.txt) all failed assertions. The [historical comparison](audit.txt) found identical statuses and reasons for all 245 calls and unchanged reported results, apart from the added regression checks. The [runner](runner.txt) completed 27 cells and two charts. A [repeat execution](reproduction.json) matched the text in all 21 cells with printed results and both PNG hashes. The [README example](consent.txt) and [withdrawal cases](withdrawal.txt) still passed.

## Scope

[Protocol](Protocol.md) · [Frozen candidate](frozen/) · [Input identities](inputs.json) · [Run manifest](manifest.json) · [Evidence checks](tasks-pass.json) · [Verifier tests](contract.txt)

Three fresh native Codex reviewers each saw one anonymized packet containing the three substantive assignment pages, both memo pages, all 48 notebook cells, printed results and five supporting files. Raw records, external links, earlier grades, notebook metadata and charts were omitted. The plotted metrics were present in text. The common rubric, instructions and verifier match the previous round. Each control changes one source line and preserves all printed results. All marks are practice assessments with one reviewer per variant. They do not establish reviewer agreement, hiring prospects or a causal effect on signup.

The unchanged mechanical verifier rejected seven malformed ballots but accepted real quotations with irrelevant meaning and one incorrect interpretation. I checked the evidence separately. A verifier reward of 1.0 records compliance with the ballot format and arithmetic.

Harbor 0.25.0 replayed each saved ballot once locally through the Docker oracle with networking and streaming disabled and a separate verifier. All jobs finished without exceptions or retries. Harbor skipped image OS validation when Docker image inspection returned exit code 1. No Hub publication. The manifest records job IDs, task digests, timing and available cost metadata. Exact model build, sampling settings and inference cost were unavailable. Replays added no new judgments.
