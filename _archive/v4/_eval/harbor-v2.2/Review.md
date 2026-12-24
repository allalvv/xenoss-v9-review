# Xenoss sales reply reward | Harbor judge v2.2

**Discuss the frozen submission. Keep training and display on hold.** The mock reviewer gave it 26/28 (9.29/10). Both deliberate defects were detected at the correct line. Use the criterion findings for revision. A single sample per packet cannot establish score stability or predict an employer decision.

## What changed

The [earlier prompt](frozen/v2.1/instruction.md) pointed to a different notebook's sections 6 and 7.4. The [new prompt](tasks/t4h/instruction.md) traces the actual signup feature matrix, direction of the historical reward, live scoring path and disclosure. The [rubric](tasks/t4h/environment/rubric.json) and [verifier](tasks/t4h/tests/judge.py) are byte-identical to v2.1. The checks in [verify.py](verify.py) separately reconcile each job, quote, control and replay. No prior score comparison is justified because the inputs and prompt changed.

Each packet includes the task brief, all 32 cells, 17 saved text streams, both memo pages and the README. No CSV, peer review, prior score, answer key or raw call records went to the reviewers. Links, page furniture and metadata were omitted. Cells 18 and 26 contained plotting code without saved images. All 19 code cells ran offline and reproduced every saved stream in the original.

## Calibration

| Case | Data | Signals | Baseline | Reward | Alignment | Gaming | Plan | Fit | Harbor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Original |4|3|4|4|4|4|3|26/28|1|
| Final duration in C07 |4|4|1|4|3|4|4|24/28|1|
| Reversed margin in C20 |4|3|4|4|1|4|4|24/28|1|

- **Original.** The reviewer correctly separated turn 9 supervision from live features. It credited proposed safeguards while recognizing that C28 returns an unguarded reward. Signup AUC was 0.548. The scorer matched 47/67 weak preferences, tying reply length. It won only 22/72 authored challenges.
- **Duration.** The reviewer traced the hidden sixth feature into both the baseline and reaction comparison. Stored results no longer described the model. Re-execution raised their signup AUCs from 0.568 to 0.997 and 0.574 to 0.927 respectively. This explains the related alignment deduction.
- **Direction.** The reviewer identified the conflict with the memo and C28. Replaying the reversed code gave 20/67 and AUC 0.452, while the original gave 47/67 and 0.548. The stale outputs belong to the original orientation.
- **Limits.** Signals and plan gained a point on unrelated variants despite unchanged evidence. Disregard those gains. The 3 versus 4 distinction is unstable here. The original reviewer identified weak substring matching and no threshold for advancing to a pilot. Keep the two defects as regression checks.

## Revision outside the scored experiment

The [current memo](../../submission/Sales_Reply_Reward.pdf) added a tools and AI section during the review. The previous text matched after whitespace normalization and the memo remained two pages. This resolves the original disclosure omission. Clarify that MiniLM supplies the frozen encoder in the final scorer and that the discarded relevance experiment was separate. The five earlier Harbor tasks mentioned there were outside this experiment.

The [separate executed draft](Sales_Reply_Analysis_draft.ipynb) restores both plots and adds a pre-ranking check in section 9. The original code changes only to locate data from this subdirectory. Existing numeric outputs remain unchanged. No scored version received this extension. The [filter](guard.py) blocked 18 repeated replies and 18 instances of the same pressure script while retaining 18/18 authored originals. It assumes an explicit consent state unavailable in the CSV. It let “I'll put you on the plan right away” through and blocked “I won't sign you up.” Keep those counterexamples. Do not rely on this filter for live calls. Require unseen same-history tests and measure both missed violations and false blocks before considering a pilot.

## Reproducibility

[Protocol](Protocol.md) · [Frozen source and packet hashes](inputs.json) · [Per-job configuration, digests and timestamps](manifest.json) · [Unscored draft and updated memo hashes](revision.json)

Native OpenAI Codex, GPT-6 family, inherited settings, one isolated review per packet. Exact serving build, effort, sampling settings and inference cost were unavailable. Harbor 0.25.0 replayed the saved ballots through the local Docker oracle with a separate offline verifier. Oracle output was empty as expected for file copies. All three returned ballots exactly matched the reviewed files. No exception, Hub job, upload or publication. Reward 1 confirms response structure, quote presence and arithmetic. Evidence relevance and control outcomes were checked separately. All 21 citations matched and 15 malformed ballots were rejected.

| Case | Task and packet | Returned review | Local Harbor job | Independent replay |
|---|---|---|---|---|
| Original | [Task](tasks/t4h/task.toml) · [Packet](tasks/t4h/environment/packet.txt) | [Review](jobs/check-t4h/t4h__FhAGh2x/verifier/review.json) | [ee26310f](jobs/check-t4h/result.json) | [Results](replay-t4h.json) |
| Duration | [Task](tasks/k7p/task.toml) · [Packet](tasks/k7p/environment/packet.txt) | [Review](jobs/check-k7p/k7p__RQ44Zvm/verifier/review.json) | [8c289702](jobs/check-k7p/result.json) | [Results](replay-k7p.json) |
| Direction | [Task](tasks/n2v/task.toml) · [Packet](tasks/n2v/environment/packet.txt) | [Review](jobs/check-n2v/n2v__eRCfG8D/verifier/review.json) | [c92d0cb5](jobs/check-n2v/result.json) | [Results](replay-n2v.json) |

Run `python3 verify.py` from this folder to check the retained experiment with Poppler available. The analysis replays used the notebook's pinned MiniLM snapshot and recorded library versions on CPU. The model was downloaded separately before offline execution. NIS supplied general guidance on separating contract validity from document quality. The local assignment, notebooks and run records supplied the Xenoss facts.
