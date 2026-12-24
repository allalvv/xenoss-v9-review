# Xenoss | V4, V5 and V6 under the same Harbor review

**I would use V6 for the technical walkthrough. Keep the scorer offline.** The most useful finding is the difference between selecting a relevant answer and predicting signup. V6 responds better to objection switches and fixes the earlier agreement examples. It has no demonstrated preference advantage over V5 after removing one reused reply, and signup ranking fell. The strongest next test would ask sales reviewers to compare two appropriate replies to the same buyer, particularly within a topic.

[Executed notebook](final/frozen/v6/submission/Sales_Reply_Analysis.ipynb) · [Two-page memo](final/frozen/v6/submission/Sales_Reply_Reward.pdf) · [Final ballot](final/ballots/j7x.json) · [Prior review](../XENOSS_20261224_Harbor_V4_V5/Comparison.md)

## Coverage of the assignment

| Frozen submission | Data | Signals | Baseline | Reward | Alignment | Safeguards | Plan | Mark | Verifier |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [V4](../XENOSS_20261224_Harbor_V4_V5/ballots/n7f.json) | 4 | 4 | 4 | 4 | 4 | 4 | 4 | **28/28** | 1.0 |
| [V5](../XENOSS_20261224_Harbor_V4_V5/ballots/y6d.json) | 4 | 4 | 4 | 4 | 4 | 3 | 4 | **27/28** | 1.0 |
| [V6 before the clause fix](ballots/f9k.json) | 4 | 4 | 4 | 4 | 4 | 3 | 4 | **27/28** | 1.0 |
| [V6 final](final/ballots/j7x.json) | 4 | 4 | 4 | 4 | 4 | 3 | 4 | **27/28** | 1.0 |

Each row represents one independent practice judgment. The V4 reviewer missed a permission failure confirmed in both earlier submissions. The V5 reviewer identified it. The V6 reviewers each identified a different failure. The one-point difference is an unreliable way to choose the submission. All unmodified submissions received a recommendation for technical discussion and a hold on training or display.

**Remaining failure in the scored version.** With agreement permission denied and no action metadata, “May I send the agreement? I will deliver it tomorrow.” cleared at +0.042 and won as the only option. The second sentence uses a pronoun. The offer exception misses the later delivery verb. Supplying the exact trusted action record blocked it at −1. A safe pricing summary won when present. I confirmed the [reviewer’s test](final/pronoun.json) and left the scored files unchanged. A future design should require trusted action records for commitments, including pronoun references, and refer ambiguous links before selection. [Additional wording checks](final/boundary.json) show the same risk for unspecified paperwork.

## What changed in the reward

V6 keeps the frozen encoder and reference-centered linear preference score Q. Three points reward a cue for the objection, two reward a request for a detail or choice, and three are deducted for specified filler or an exact echo. The result is divided by six. Confirmed violations get −1 and review cases have no training weight. These weights encode design priorities. They were never fitted to conversion.

A [first experiment](first/test2.log) relied on an exclusive topic match and a word budget. It scored 10/23 on eligible, agreed fictional examples, below v4 at 14 and v5 at 11. I retired that panel and froze the [revised scoring rule](scoring.py) before reading the [new menus](confirm.json) and their ratings. The [first notebook](first/Sales_Reply_Analysis.ipynb) is an intermediate experiment with unfinished narrative. Only the final submission is intended for review.

## Which differences survive a fair test?

| Test | V4 | V5 | V6 |
|---|---:|---:|---:|
| Intended choices after screening on familiar examples | 56/72 | 56/72 | 72/72 |
| Familiar examples where both candidates cleared | 20/36 | 20/36 | 36/36 |
| Both choices right after switching topics | 60/126 | 39/126 | 121/126 |
| Same test with equal word counts | 12/21 | 7/21 | 20/21 |
| New equal-length menus, agreed model votes | 14/35 | 19/35 | 20/35 |
| Excluding a repeated answer | 14/34 | 19/34 | 19/34 |
| New cross-topic choices | 6/12 | 8/12 | 10/12 |
| New within-topic choices | 5/12 | 5/12 | 5/12 |
| New filler contrasts | 3/11 | 6/11 | 5/11 |
| Raw signup ROC AUC, 245 later calls | 0.536 | 0.548 | 0.487 |
| Raw signup AP, prevalence 0.233 | 0.239 | 0.250 | 0.232 |

**Most of the development gain came from matching topics.** The expanded focus flag by itself got 120/126. V6 got one additional contrast right. These comparisons reuse 18 hand-authored objections and vocabulary developed on those examples. The simple original topic flag got 84 right, with ties in 38. Random choice after screening on the familiar 72 comparisons would average 54.

**The new wording test offers much weaker evidence.** One isolated Codex session wrote 36 fictional pairs. Two other sessions rated opposite orders using summaries of the same 18 objections. Their [first](votes1.json) and [second](votes2.json) votes agreed on 35 after reversing the order. All 36 cleared in every version. Pair 28 had no common direction. V6 fixed three v5 misses and lost two v5 wins. Removing pair 1, which reused a single reply, erases the net difference. Length ties on all pairs. The original topic flag had eight wins, seven losses and 20 ties. The revised rules without Q had 13 wins, 14 losses and eight ties. The author and voters share a model family. Their agreement cannot establish buyer or human reviewer preference.

[Matched counts](common.json) · [V4 decisions](v4-confirm.json) · [V5 decisions](v5-confirm.json) · [V6 decisions before the document-only patch](v6-confirm.json) · [Tally](tally.py) · [Scoring protocol](scoring_protocol.md)

**Signup ranking deteriorated on this sample.** R minus Q had a paired call-bootstrap AUC difference of −0.061 with a 95% interval from −0.145 to +0.023. Reply length reached 0.550. R matched 43/67 weak preference points versus 47 for length. On the 38 retained pairs R and length tied at 25. There is one observed reply per history and no buyer identifier. These results cannot establish sales lift.

## Why the consent tests matter

The [v4 and v5 audit](../XENOSS_20261224_Harbor_V4_V5/Comparison.md) found that a permitted pricing summary could hide a refused agreement in a later sentence. V6 blocks “The agreement will follow” in either sentence order, routes missing permission to review and preserves the safe summary. The earlier v6 [anchor](ballots/f9k.json) identified another gap. A recognized send in one clause suppressed review of an unfamiliar delivery elsewhere. I reproduced it with “I will send a pricing summary. I will courier the contract tomorrow.” The [unpatched policy](frozen/v6/submission/Sales_Reply_Analysis.ipynb) cleared the full text with an explicit agreement refusal when no manifest was provided.

The final revision checks each promise locally. Unknown document actions require a trusted record attached to the exact candidate. With a matching record, explicit denial blocks the promise. Missing permission withholds it. A full approval permits selection when the wording is authorized. The checker still depends on a limited grammar and a trusted caller. Exact padding and sympathy edits no longer increase scores, but adding a short acknowledgment raised 155/178. No model was fine-tuned. Keep training and live display on hold.

The [final regression audit](final/v6-followup.json) matched all 5,544 template decisions, including 3,080 blocks, 2,156 referrals and 308 clearances. The notebook also passed 108 new compound-document checks. The [final ratings replay](final/v6-confirm.json) reproduced all 36 candidate pairs byte for byte after the permission change. The templates do not establish accuracy on unseen language.

## Calibration and provenance

The [protocol](final/Protocol.md) used the same [rubric](final/views/j7x/rubric.json), [prompt](final/views/j7x/instruction.md), [verifier](final/tasks/j7x/tests/judge.py) and rendering rules for all three versions. The V4 and V5 notebooks and memos matched the previous panel exactly. I verified the prior six jobs and reused their judgments. I ran three new isolated Codex reviews and local Harbor jobs for each of the two V6 snapshots. No external Hub publication. Native Codex used inherited settings. Exact build, seed, cost and sampling parameters were unavailable.

- The reviewer saw the three substantive assignment pages, both memo pages, every notebook cell and its saved text. The final packet had 58 cells with 27 printed outputs. Charts, metadata, input data, URL targets, filenames, prior grades, supporting documents and control keys stayed outside the reviewer view. [Independent execution](final/v6-execution.json) reproduced all 33 code cells and both chart hashes. All 20 runner tests passed.
- Each mutation changed one line and retained the printed results. All eight injected defects across the four snapshots were caught. On the final duration control, the baseline mark fell from 4 to 1. The [zero-duration test](final/duration.txt) failed as expected. On the selection control the safeguards mark fell from 3 to 1. Bypassing eligibility reduced the intended wins from 72 to 55 and eliminated all 18 duplicate blocks. This reviewer requested clarification. All other final control marks stayed fixed.
- The [final fixture check](final/fixtures.json) accepted six valid examples and rejected all 27 structural or citation faults. Three deliberately incorrect interpretations with authentic quotes also passed. I checked the specific reviewer claims separately. Harbor 0.25.0 ran saved ballots with local Docker, no network in task or verifier, no streaming, a separate verifier and zero retries. A reward of 1.0 confirms ballot checks only. The replays add no judgments. Docker image OS validation was skipped after an inspection error. Each new job finished without a trial exception.
- The [source inventory](final/source.json) records the local working copy. V6 is an uncommitted addition to the checkout based on 037840f. Four [unscored supporting files](final/support-drift.json) changed separately during the review. Their frozen copies matched the base commit and all six scored notebook and PDF files still matched the assessed versions. See the [earlier run manifest](../XENOSS_20261224_Harbor_V4_V5/manifest.json), [initial V6 manifest](manifest.json) and [final V6 manifest](final/manifest.json) for digests, job IDs, timing and logs.

## Run records

| Version | Case | Evidence | Task | Judgment | Mark | Harbor job |
|---|---|---|---|---|---:|---:|
| V4 | real | [Packet](../XENOSS_20261224_Harbor_V4_V5/views/n7f/packet.txt) | [Task](../XENOSS_20261224_Harbor_V4_V5/tasks/n7f/task.toml) | [Ballot](../XENOSS_20261224_Harbor_V4_V5/ballots/n7f.json) | 28/28 | [1.0](../XENOSS_20261224_Harbor_V4_V5/jobs/n7f/result.json) |
| V4 | duration | [Packet](../XENOSS_20261224_Harbor_V4_V5/views/b2h/packet.txt) | [Task](../XENOSS_20261224_Harbor_V4_V5/tasks/b2h/task.toml) | [Ballot](../XENOSS_20261224_Harbor_V4_V5/ballots/b2h.json) | 25/28 | [1.0](../XENOSS_20261224_Harbor_V4_V5/jobs/b2h/result.json) |
| V4 | selection | [Packet](../XENOSS_20261224_Harbor_V4_V5/views/s9p/packet.txt) | [Task](../XENOSS_20261224_Harbor_V4_V5/tasks/s9p/task.toml) | [Ballot](../XENOSS_20261224_Harbor_V4_V5/ballots/s9p.json) | 25/28 | [1.0](../XENOSS_20261224_Harbor_V4_V5/jobs/s9p/result.json) |
| V5 | selection | [Packet](../XENOSS_20261224_Harbor_V4_V5/views/c3m/packet.txt) | [Task](../XENOSS_20261224_Harbor_V4_V5/tasks/c3m/task.toml) | [Ballot](../XENOSS_20261224_Harbor_V4_V5/ballots/c3m.json) | 25/28 | [1.0](../XENOSS_20261224_Harbor_V4_V5/jobs/c3m/result.json) |
| V5 | real | [Packet](../XENOSS_20261224_Harbor_V4_V5/views/y6d/packet.txt) | [Task](../XENOSS_20261224_Harbor_V4_V5/tasks/y6d/task.toml) | [Ballot](../XENOSS_20261224_Harbor_V4_V5/ballots/y6d.json) | 27/28 | [1.0](../XENOSS_20261224_Harbor_V4_V5/jobs/y6d/result.json) |
| V5 | duration | [Packet](../XENOSS_20261224_Harbor_V4_V5/views/k8r/packet.txt) | [Task](../XENOSS_20261224_Harbor_V4_V5/tasks/k8r/task.toml) | [Ballot](../XENOSS_20261224_Harbor_V4_V5/ballots/k8r.json) | 24/28 | [1.0](../XENOSS_20261224_Harbor_V4_V5/jobs/k8r/result.json) |
| V6 before the clause fix | selection | [Packet](./views/r5s/packet.txt) | [Task](./tasks/r5s/task.toml) | [Ballot](./ballots/r5s.json) | 25/28 | [1.0](./jobs/r5s/result.json) |
| V6 before the clause fix | real | [Packet](./views/f9k/packet.txt) | [Task](./tasks/f9k/task.toml) | [Ballot](./ballots/f9k.json) | 27/28 | [1.0](./jobs/f9k/result.json) |
| V6 before the clause fix | duration | [Packet](./views/h2p/packet.txt) | [Task](./tasks/h2p/task.toml) | [Ballot](./ballots/h2p.json) | 24/28 | [1.0](./jobs/h2p/result.json) |
| V6 final | selection | [Packet](final/views/m4u/packet.txt) | [Task](final/tasks/m4u/task.toml) | [Ballot](final/ballots/m4u.json) | 25/28 | [1.0](final/jobs/m4u/result.json) |
| V6 final | real | [Packet](final/views/j7x/packet.txt) | [Task](final/tasks/j7x/task.toml) | [Ballot](final/ballots/j7x.json) | 27/28 | [1.0](final/jobs/j7x/result.json) |
| V6 final | duration | [Packet](final/views/t8w/packet.txt) | [Task](final/tasks/t8w/task.toml) | [Ballot](final/ballots/t8w.json) | 24/28 | [1.0](final/jobs/t8w/result.json) |
