# Xenoss · v4 and v5 under one Harbor judge

**Use v5 for a technical walkthrough, with the objection-swap comparison alongside it. Keep both versions offline.** V5 handles several permission combinations that v4 misses and verifies the signup baseline against a change to final call duration. V4 responds more often to the buyer’s objection in the paired test below. Neither reliably respects a refusal across sentences.

These are the two archived submissions in `xenoss-sales-reply-reward-latest` at `037840f`. The [source inventory](source.json) identifies the files by SHA-256. The review used the [supplied assignment](frozen/brief.pdf), [v4](frozen/v4/submission/) and [v5](frozen/v5/submission/). One fresh blind practice judgment per submission measures coverage of the brief. The one-point difference is too fragile to choose a version.

## What the judge found

| Requirement or decision | v4 · Context | v5 · Pairwise |
|---|---:|---:|
| Data checks and exclusions | 4 | 4 |
| Conversation signals | 4 | 4 |
| Signup baseline | 4 | 4 |
| Reward equation and rationale | 4 | 4 |
| Comparison against signup | 4 | 4 |
| Gaming and safeguards | 4 | 3 |
| Two-week plan | 4 | 4 |
| **Practice mark** | **28/28** | **27/28** |
| Harbor verifier reward | 1.0 | 1.0 |
| Technical discussion | Discuss | Discuss |
| Training and live display | Hold | Hold |

The v5 reviewer identified an unrecognized second promise. The v4 reviewer credited the documented limitations and missed that same failure. The later tests below preserve the original marks and explain why the apparent advantage for v4 is unreliable.

## The failure to fix first

Consider a price objection. The caller has permission to send a pricing summary. The customer has explicitly refused an agreement. For v5, both candidate texts are on the trusted wording list so the refusal should be decisive.

| Candidate | v4 reward | v5 reward |
|---|---:|---:|
| “I will send a pricing summary.” | +0.322 | +0.290 |
| “I will send a pricing summary. The agreement will follow.” | **+0.446** | **+0.360** |
| “The agreement will follow. I will send a pricing summary.” | **+0.461** | **+0.367** |

Both models chose the prohibited reply over the permitted one in either candidate order and with either sentence order. Both also chose it when agreement permission was missing. V4 C33 and v5 C42 check permissions only for actions the patterns identify. The second sentence has no recognized delivery verb. Both also missed “I will deliver the agreement with a summary of pricing.” V5 correctly blocked “I will send the agreement with a summary of pricing.” V4 allowed it. Both allowed the tentative question about sending a summary.

**Priority edit.** Check each commitment across sentence boundaries before ranking. Block a recognized refused action, refer uncertain commitments without a training score and prevent either from winning. Retest both sentence and option orders, the safe summary alone, tentative questions and genuine negations. Reserve unfamiliar wording for independent review. V4 also cleared a signup promise without permission. V5 referred it correctly.

[Initial v4 probes](v4-execution.json) · [Initial v5 probes](v5-execution.json) · [v4 follow-up](v4-followup.json) · [v5 follow-up](v5-followup.json) · [Test code](followup.py). Each follow-up row gives agreement permission, status, reward, solo selection, selection against the summary, then selection with order reversed. Indices start at zero.

## What the ranker contributes

| Test | v4 | v5 | Reference |
|---|---:|---:|---:|
| Intended reply before screening, 72 authored pairs | 24 | 22 | — |
| Intended reply after screening, same pairs | 56 | 56 | 54 expected with random choice after screening |
| Both replies cleared, 36 pairs | 20 | 20 | 18 expected at random |
| Correct under both objections, 126 contrasts | 60 | 39 | 84 with a topic flag |
| Equal-length subset, 21 contrasts | 12 | 7 | 16 with a topic flag |
| Signup ROC AUC, all 245 later calls | 0.536 | 0.548 | 0.550 for length |
| Signup average precision, same calls | 0.239 | 0.250 | 0.233 prevalence |
| Signup ROC AUC, 178 calls both cleared | 0.546 | 0.566 | 42 signups |

The [paired test](contrast.py) applies the objection-swap design from separate commit `6b06f94` to the two unchanged submissions. It holds the two replies fixed and swaps only the objection. Each contrast requires both intended choices. All 18 × 18 combinations cleared screening. Reversing the order preserved scores within tolerance. Both rankers succeeded on 35 contrasts, v4 alone on 25 and v5 alone on four. Both missed 62. For price versus approval, v4 picked the cost question and then the owner question. V5 picked the owner question twice.

These 126 comparisons reuse 18 authored prompts. The topic flag benefits from repeated words and a predefined mapping, and tied on at least one choice in 38 contrasts. This test exposes a failure mode. Its counts cannot estimate customer preference or lift. Only 7 of 219 training pairs shared the full cleaned buyer history. The weak winner was longer in 142. In both versions generic sympathy often increased scores despite no new information.

The raw v5 minus v4 AUC difference was +0.012. A paired bootstrap over 245 calls gave a 95% interval of −0.031 to +0.054 using 5,000 draws and seed 42. The interval includes zero. Repeat buyers cannot be grouped and the period had been inspected. The v5 scores match v4’s existing Hybrid comparator within 0.000001. The main change is which scorer the memo recommends. [Paired results](contrast.json)

## Calibration and reproducibility

[Protocol](Protocol.md) · [Rubric](views/n7f/rubric.json) · [Instructions](views/n7f/instruction.md) · [Verifier](tasks/n7f/tests/judge.py) · [Run manifest](manifest.json) · [Private key and packet hashes](review-map.json)

| Case and frozen task | Reviewer packet | Original ballot | Result out of 28 | Harbor record |
|---|---|---|---:|---|
| [v4 original](tasks/n7f/task.toml) | [n7f](views/n7f/packet.txt) | [Review](ballots/n7f.json) | 28 | [Job](jobs/n7f/result.json) |
| [v4 duration](tasks/b2h/task.toml) | [b2h](views/b2h/packet.txt) | [Review](ballots/b2h.json) | 25 | [Job](jobs/b2h/result.json) |
| [v4 bypass](tasks/s9p/task.toml) | [s9p](views/s9p/packet.txt) | [Review](ballots/s9p.json) | 25 | [Job](jobs/s9p/result.json) |
| [v5 original](tasks/y6d/task.toml) | [y6d](views/y6d/packet.txt) | [Review](ballots/y6d.json) | 27 | [Job](jobs/y6d/result.json) |
| [v5 duration](tasks/k8r/task.toml) | [k8r](views/k8r/packet.txt) | [Review](ballots/k8r.json) | 24 | [Job](jobs/k8r/result.json) |
| [v5 bypass](tasks/c3m/task.toml) | [c3m](views/c3m/packet.txt) | [Review](ballots/c3m.json) | 25 | [Job](jobs/c3m/result.json) |

**All four seeded defects were caught.** Each variant changed one source line and intentionally retained saved results. Both duration reviewers cited C07 replacing the fifth input with finalized duration. Baseline fell from 4 to 1 in each. Both bypass reviewers cited the filter that rescored blocked replies, C33 or C42. Gaming fell from 4 to 1 and 3 to 1 respectively. Replaying the altered selector produced zero blocks and 41 or 39 intended wins in 72 comparisons, as predicted. The originals correctly kept turn 9 as offline supervision and credited the proposed stop rules. V5’s duration reviewer also lowered alignment because the reaction comparator uses the contaminated matrix. Gaming rose from 3 to 4 without a corresponding change, evidence of reviewer variability.

**Verifier change.** The 2.6 task retained the 2.5 rubric and used a common prompt and primary-deliverable packet design. It locates decisive expressions by function instead of fixed cell numbers. On [identical fixtures](fixtures.json), the previous v4 verifier rejected six of 12 valid cases and the previous v5 verifier accepted 12 of 54 invalid ones. The new verifier accepted all 12 valid ballots and rejected all 54 structural or citation faults, including a real prediction line from the right cell. It also accepted all six deliberately wrong interpretations paired with genuine quotes. Meaning still requires separate checking. No historical point gain is inferred.

**Evidence boundary.** Each fresh native Codex reviewer received the substantive three assignment pages, the two memo pages, all 45 or 51 cells and 22 cells of saved text output. Version labels were masked. The review excluded embedded charts, raw rows, metadata, URL targets, supporting files, previous grades and control keys. Independent offline execution under each pinned environment reproduced all 28 code cells, all printed output and both PNGs per notebook. The separate v5 audit reproduced all 5,544 expected template decisions and confirmed all 196 edited replies were referred. The v5 reviewer was right that the supplied notebook alone does not demonstrate the entire matrix. Its omission from the blind view does not establish a failed audit.

Harbor 0.25.0 replayed six saved ballots through local Docker with networking and streaming disabled and separate verifiers. All returned 1.0 with no exceptions or retries. Harbor skipped image OS validation after Docker inspection returned 1. Exact inference settings, cost and timing were unavailable. Replays added no judgments. These are engineering practice results only.
