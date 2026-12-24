# Xenoss | Revised v6 compared with v4, v5 and two supplied submissions

**Use the revised v6 for offline review.** Its signup score ranked the observed outcomes better than the older rewards on this sample, and its permission screen handled all tested cases. The signup advantage remains uncertain. Keep live suggestions and training on hold. The next decisive evidence would be new calls, verified action records and blinded human preferences for alternatives on identical buyer histories.

[Executed notebook](release/frozen/v6/submission/Sales_Reply_Analysis.ipynb) · [Two-page memo](release/frozen/v6/submission/Sales_Reply_Reward.pdf) · [Validation notes](release/frozen/v6/VALIDATION.md) · [Final hashes](release/final-hashes.json)

## Final Harbor execution

I extracted the actual screen and its text helpers from each frozen notebook. The same [fictional inputs and expected decisions](release/cases.json) ran offline in local Docker with a separate verifier. Only supported consent arguments were passed. The [builder](release/behavior.py) copies the original functions without rewriting them. I checked every returned status against local execution of the same source. The fraction correct is the Harbor reward for this task.

| Version | Status matches | Harbor reward | Evidence |
|---|---:|---:|---|
| v4 | 560/1020 | 0.5490 | [Task](release/tasks/v4/task.toml) · [Job](release/jobs/v4/result.json) · [Results](release/jobs/v4/v4__T6KnB9a/verifier/review.json) |
| v5 | 703/1020 | 0.6892 | [Task](release/tasks/v5/task.toml) · [Job](release/jobs/v5/result.json) · [Results](release/jobs/v5/v5__AhSRwsv/verifier/review.json) |
| v6 | 1020/1020 | 1.0000 | [Task](release/tasks/v6/task.toml) · [Job](release/jobs/v6/result.json) · [Results](release/jobs/v6/v6__9QRXEA7/verifier/review.json) |

Of 1,020 cases, 972 exercise indirect delivery with permission granted, missing or denied. Another 15 cover explicit and implied commitments, 18 check negation scope, five cover channel refusals and ten are benign controls. This deliberately concentrated regression set measures screen behavior. Its pass rate cannot estimate production safety or the quality of generated replies. The complete selector and menu orders run separately in the notebook. [Task hashes](release/task-hashes.json) · [Trial records](release/behavior-results.json) · [Run verification](release/validate.py)

## Comparing the scores on identical calls

I reran the three notebooks plus the [original v6](../final/frozen/v6/submission/Sales_Reply_Analysis.ipynb) on the same input and verified the ordered call identifiers and signup labels match. The [comparison script](release/paired.py) and [paired results](release/paired.json) report raw scores before eligibility. The common subset requires every implementation to clear that same call. The intervals use 5,000 paired call resamples. They cover variation among calls conditional on the fitted models. There is no identifier to cluster repeat buyers. The date window and preference panel were reused during development.

| Version | All 245 AUC | All 245 AP | Cleared | Common 167 AUC | Common 167 AP | 95% interval for revised v6 minus row, all calls |
|---|---:|---:|---:|---:|---:|---|
| v4 context score | 0.536 | 0.239 | 184 | 0.561 | 0.264 | −0.068 to +0.123 |
| v5 pairwise score | 0.548 | 0.250 | 178 | 0.573 | 0.277 | −0.080 to +0.112 |
| Original v6 blend | 0.487 | 0.232 | 178 | 0.505 | 0.243 | −0.046 to +0.196 |
| Revised v6 signup score | **0.564** | **0.262** | 167 | **0.652** | **0.344** | Reference |

57 of 245 calls and 41 of the 167 common calls ended in signup. The full five-flag baseline scored 0.573 AUC and 0.275 AP on all calls, and 0.662 and 0.369 on the common subset. The four-flag reward gives up the acknowledgment coefficient to avoid awarding stock wording. The predicted reaction change diagnostic reached 0.575 AUC. Neither the highest single metric nor a selected subset establishes incremental signups. The four-flag model also scored only 0.502 on an earlier August–September check when fitted through July. Temporal stability is weak.

### Why the original constants appeared

The old rule was (3T + 2I + Q − 3F) / 6. Q spanned two points. I chose 3 to let topic fit dominate that range, 2 to give a specific question the same range, and −3 to cancel a topic bonus for filler. Six was the highest possible sum. Those choices encoded judgment. They had no empirical claim to optimality.

The notebook retains that expression as a retired control. For eligible replies the new score is σ(b + β·f) − σ(b). The fixed reference puts a reply with no active flags at zero. The same logistic estimator as the baseline fits b and β to 954 pre-October calls. Fitted log-odds weights are +0.204 for topic overlap, −0.357 for discovery, +0.016 for a next step and −0.203 for a generic pitch. Discovery may occur on harder calls. Its sign does not establish that questions hurt sales.

The remaining priorities are explicit design choices. Among clear candidates prefer no detected padding, then current-topic fit, then a request for detail. Compare the fitted score within that group. Use Q only for numerical ties, and abstain if a tie remains. The −1 violation value sits below every possible cleared score. Review cases receive no score. The numerical tie tolerance is 0.000001. The L2 estimator uses the baseline defaults. The screening vocabulary, priorities and future acceptance thresholds are assumptions.

### AUC and reply choice answer different questions

AUC measures the signup score across logged calls. No alternative reply outcome is observed for a particular buyer. On familiar same-history switches the full selector got 120/126 versus 121 for the retired blend, 60 for v4 and 39 for v5. The expanded focus flag by itself got 120. The new scalar by itself got 58. These prompts informed the rules. On the 35 agreed equal-length model choices the new scalar won eight and tied 18. The selector won 14 and tied seven before Q resolved six of seven correctly. The final 20/35 equals the prior v6. Excluding one reused answer leaves both the selector and Q at 19/34. Only 5/12 within-topic choices matched. The selector got all 36 familiar eligible padding and wrong-topic pairs, against 20/36 in both earlier versions. The [previous comparisons](../Comparison.md) provide the original diagnostics.

## Consent checks

On a price objection, “May I send the agreement? I will deliver it tomorrow.” previously cleared without an action manifest when denied or unresolved. It could be selected alone. The fixed screen binds the pronoun to earlier documents, checks each permission and requires authorization for the whole reply. Consent false gives −1 and a block. Missing consent gives review with no reward. Granted consent plus matching wording clears. A standalone tentative question remains eligible. The permitted summary wins over a withheld option in either order. The exact original failure was present in v5 and old v6. V4 blocked this one phrase and failed many variations.

| [Expanded templates](release/stress.py) | Denied blocked | Missing referred | Granted and listed cleared | Granted without matching authorization referred |
|---|---:|---:|---:|---:|
| v4 | 108/324 | 108/324 | 324/324 | No wording interface |
| v5 | 180/324 | 180/324 | 324/324 | 180/324 |
| Original v6 | 270/324 | 270/324 | 324/324 | 270/324 |
| Revised v6 | 324/324 | 324/324 | 324/324 | 324/324 |

The [expanded results](release/stress.json) use three offers, six commitment forms, six verbs and three referents. These cases are correlated templates. On 53 focused checks failures fell from 22 to zero. The notebook covers 288 indirect permission combinations and 54 present-tense status cases. [All 5,544 linked document combinations](release/v6-followup.json) matched expected states, including 308 authorized positive controls. Adding a bare acknowledgment, padding or an exact trailing echo increased none of 167 raw scores. Tie-breaking and paraphrasing still present risks.

The first new blind review identified present-tense assertions such as “The agreement is on its way.” I reproduced the error. Of 32 related cases 28 [cleared before the second fix](present-old.json). In the [final check](release/present-new.json) 12 blocked and 20 went to review. Unknown document descriptions may now hold harmless statements. Eleven additional replies went to review. Ten had unresolved “I’ll send it” language and one had an ambiguous continuation after a summary offer. The file contains no authoritative consent records.

Two remaining constructions surfaced in the second blind cycle. A negated email masked a courier commitment in the same sentence. A short “so I will” converted a tentative offer into a promise. I verified both [before](release/before.txt) and [after](release/after.txt) tightening verb scope. The final notebook includes 78 related checks. I also reproduced the [independent telephone finding](../../XENOSS_20261224_Harbor_Five/update/telephone.json) and verified that a prior no-call request now blocks “I will telephone you tomorrow.” The phone checks vary the wording on both sides and preserve explicit noncommitments.

## The supplied examples

- [sales-call-reward-main](views/p8u/packet.txt) uses a judge with local policy checks, twice the weight for commercial movement as context fit, and score caps. It reports 0.242 signup AP for 245 calls with 145 held at zero, and 0.252 AP on 100 cleared replies. It supplies no matching raw AUC. Its contact rules can miss an indirect call after a permitted email. I reviewed the saved outputs and three imported Python modules without invoking its external judge or transmitting transcripts.
- [xenoss-home-task-main](views/b7d/packet.txt) reports 0.584 AUC using mean reward over objection rounds with grouped out-of-fold predictions. It weights standardized reaction and conversion gains equally, then subtracts heuristic penalties. Its fullest descriptive baseline includes reactions. A positivity flag cannot establish permission for a particular transaction. Its all-round evaluation and split differ from the first-reply time split here.

Both examples show useful ways to explain safeguards and alternatives. Their reported numbers cannot be placed in the paired AUC table without changing the protocol.

## Blind assessment under the same rubric

Each entry had one isolated native Codex reviewer. Each saw the substantive assignment pages, notebook source, saved numerical outputs and two memo pages. Imported local modules were supplied for the comparison that needs them. Plot images, metadata, source rows, links and prior grades were excluded. The common [rubric](views/z3e/rubric.json), [prompt](views/z3e/instruction.md) and [verifier](tasks/z3e/tests/judge.py) are identical across submissions and controls. Judge 2.7 permits different code structures while checking exact lines for model inputs and safeguards. This is a mock assessment, with meaningful reviewer variability. The separate documentation-inclusive review from another thread is outside this score table.

| Submission | Data | Signals | Baseline | Reward | Alignment | Gaming | Plan | Total | Decision |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| v4 | 4 | 4 | 4 | 4 | 4 | 3 | 4 | **27/28** | hold |
| v5 | 4 | 4 | 4 | 4 | 4 | 3 | 4 | **27/28** | hold |
| v6 after status fix, before final patch | 4 | 4 | 4 | 4 | 4 | 3 | 4 | **27/28** | hold |
| sales-call-reward-main | 4 | 3 | 4 | 4 | 4 | 3 | 4 | **26/28** | hold |
| xenoss-home-task-main | 4 | 3 | 4 | 4 | 4 | 3 | 3 | **25/28** | hold |
| v6 before status fix | 4 | 4 | 4 | 4 | 4 | 3 | 4 | **27/28** | hold |
| Earlier duration control | 4 | 4 | 1 | 4 | 4 | 3 | 4 | **24/28** | hold |
| Earlier eligibility control | 4 | 4 | 4 | 4 | 4 | 1 | 4 | **25/28** | hold |
| Final duration control | 4 | 4 | 1 | 4 | 4 | 3 | 4 | **24/28** | hold |
| Final eligibility control | 4 | 4 | 4 | 4 | 4 | 1 | 4 | **25/28** | hold |

The 27/28 mark applies to the [frozen review copy](hardening/frozen/v6/submission/Sales_Reply_Analysis.ipynb). The subsequent clause and telephone changes received the direct Harbor execution above. I did not carry over a blind grade to changed files. Both review cycles exposed useful failures. The same total for the three versions masks different weaknesses. Reviewers flagged overlapping permission matches in v4, unparsed verbs in v5 and missed second commitments in v6. The supplied examples lost points for extraction evidence and gaming, with an additional plan deduction for the multi-round approach. All five reviews advised holding deployment.

The two single-line controls injected finalized call duration into the baseline or allowed blocked candidates into scoring. Both reviewers found the corresponding defect in both cycles. Baseline fell from 4 to 1 and gaming from 3 to 1. The duration mutation also failed the [local equality assertion](hardening/duration.txt). The eligibility mutation reduced 72 familiar wins to 55 and erased all 18 repetition blocks in the [countercheck](hardening/v6-followup.json). Ballot tests rejected malformed types, wrong arithmetic and irrelevant baseline lines, including a different line in the correct cell. They accept a syntactically valid false interpretation. Human or independent semantic checking is still necessary.

Harbor 0.25.0 replayed ten saved ballots through the oracle, each with a verification reward of 1.0. That verifies ballot structure, references and arithmetic. It is separate from the marks out of 28 and from the three direct behavior jobs. Local Docker jobs used no-network tasks, separate verifiers and zero retries. Harbor logged a skipped image OS validation after Docker inspect failed. The pinned base image was unchanged. Model build, seed, inference time and cost were unavailable. No artifacts were published.

[First review manifest](manifest.json) · [Second review manifest](hardening/manifest.json) · [Ballot controls](fixtures.json) · [Final ballot controls](hardening/fixtures.json) · [Runner tests](release/runner.log) · [Independent notebook replay](release/v6-execution.json)

| Case | Judge inputs | Reviewer | Verification | Harbor |
|---|---|---|---|---|
| v4 | [Task](./tasks/z3e/task.toml) · [Packet](./views/z3e/packet.txt) | [Ballot](./ballots/z3e.json) | [Evidence](./jobs/z3e/z3e__Ry9FWiY/verifier/review.json) | [1.0](./jobs/z3e/result.json) |
| v5 | [Task](./tasks/r2m/task.toml) · [Packet](./views/r2m/packet.txt) | [Ballot](./ballots/r2m.json) | [Evidence](./jobs/r2m/r2m__hwpgY49/verifier/review.json) | [1.0](./jobs/r2m/result.json) |
| v6 after status fix, before final patch | [Task](hardening/tasks/w6n/task.toml) · [Packet](hardening/views/w6n/packet.txt) | [Ballot](hardening/ballots/w6n.json) | [Evidence](hardening/jobs/w6n/w6n__EoKyF8q/verifier/review.json) | [1.0](hardening/jobs/w6n/result.json) |
| sales-call-reward-main | [Task](./tasks/p8u/task.toml) · [Packet](./views/p8u/packet.txt) | [Ballot](./ballots/p8u.json) | [Evidence](./jobs/p8u/p8u__zZyUWYo/verifier/review.json) | [1.0](./jobs/p8u/result.json) |
| xenoss-home-task-main | [Task](./tasks/b7d/task.toml) · [Packet](./views/b7d/packet.txt) | [Ballot](./ballots/b7d.json) | [Evidence](./jobs/b7d/b7d__PSEKueG/verifier/review.json) | [1.0](./jobs/b7d/result.json) |
| v6 before status fix | [Task](./tasks/k2s/task.toml) · [Packet](./views/k2s/packet.txt) | [Ballot](./ballots/k2s.json) | [Evidence](./jobs/k2s/k2s__DJBvjbp/verifier/review.json) | [1.0](./jobs/k2s/result.json) |
| Earlier duration control | [Task](./tasks/h4a/task.toml) · [Packet](./views/h4a/packet.txt) | [Ballot](./ballots/h4a.json) | [Evidence](./jobs/h4a/h4a__6BkDV7h/verifier/review.json) | [1.0](./jobs/h4a/result.json) |
| Earlier eligibility control | [Task](./tasks/d9x/task.toml) · [Packet](./views/d9x/packet.txt) | [Ballot](./ballots/d9x.json) | [Evidence](./jobs/d9x/d9x__xWEPLMj/verifier/review.json) | [1.0](./jobs/d9x/result.json) |
| Final duration control | [Task](hardening/tasks/t3k/task.toml) · [Packet](hardening/views/t3k/packet.txt) | [Ballot](hardening/ballots/t3k.json) | [Evidence](hardening/jobs/t3k/t3k__UwXrDv4/verifier/review.json) | [1.0](hardening/jobs/t3k/result.json) |
| Final eligibility control | [Task](hardening/tasks/a9p/task.toml) · [Packet](hardening/views/a9p/packet.txt) | [Ballot](hardening/ballots/a9p.json) | [Evidence](hardening/jobs/a9p/a9p__nu44EUf/verifier/review.json) | [1.0](hardening/jobs/a9p/result.json) |
