# Xenoss · Blind hiring committee rerun

24 December 2026 UTC · Archived simulation · [Ballots and evidence](Ballots.md) · [Results and usage](comparison.json) · [Protocol](protocol.json) · [Input inventory](inventory.json)

**V9 won the one-slot memo comparison with three first choices.** The data scientist preferred V5 Context and named V9 as the alternative. All eight submissions received unanimous walkthrough recommendations when assessed individually. The simulation tests which argument persuades these reviewers. It cannot predict Xenoss's hiring decision or establish an improvement in sales.

## One walkthrough slot

| Reviewer | First | Alternative | Decisive point |
|---|---|---|---|
| Senior data scientist | V5 Context | V9 | Context checks the proposed score against logged signups. V9 tests signup comparators but leaves the final pair rule unvalidated against the business outcome. |
| ML engineer | V9 | Emaks | The memo states exactly when a decision supplies a training pair and which cases leave the loss and its denominator. Emaks makes the stronger case for fold-specific preprocessing. |
| Product lead | V9 | Vlad | V9 surfaces concrete consent bypasses, requires independent enforcement and specifies when to stop. Vlad explains the scope of consent particularly well. |
| Hiring manager | V9 | V5 Hybrid | Dropping an unstable learned component and testing a simpler alternative show how negative results changed the plan. The memo also distinguishes synthetic judgments from human evidence and explains tool choices. |

| Submission | Invite | First choices | Named alternative |
|---|---:|---:|---:|
| [V9](v9/packet.txt) | 4/4 | 3 | 1 |
| [V5 Context](v5c/packet.txt) | 4/4 | 1 | 0 |
| [V5 Hybrid](v5/packet.txt) | 4/4 | 0 | 1 |
| [Vlad](a/packet.txt) | 4/4 | 0 | 1 |
| [Emaks](b/packet.txt) | 4/4 | 0 | 1 |
| [V8](v8/packet.txt) | 4/4 | 0 | 0 |
| [V7](v7/packet.txt) | 4/4 | 0 | 0 |
| [V6](v6/packet.txt) | 4/4 | 0 | 0 |

All 32 full reviews held both training and live display. The alternatives are role-specific, and the ballots give no full ranking. The invitation question produced no separation. The single-slot result comes from the memos alone.

## What to defend in the walkthrough

**Start with the business outcome.** A logged call reveals one response. V5 Context can test association between a scalar score and signup. V9 requires two candidates for the same history. Its +0.037 signup AUC difference (95% interval −0.004 to +0.079) measures the additional information in reply flags over history. It cannot establish the value of substituting a reply.

**Keep the simpler challenger.** The familiar 72/72 includes 36 forced choices. On the 24 clear question pairs, clause similarity got 24 right and V9 got 22 with two holds. On eight decisive indirect examples V9 got one right, missed two and held five. Freeze both methods, compare them on fresh buyer-disjoint histories with blinded human labels and count holds as misses on decisive pairs. Only after passing safety and quality gates would a buyer-randomized display trial against a silent arm estimate the effect of offering a suggestion, including occasions when the agent ignores it.

**Enforce permissions outside generated text.** Both [V8](v8/probe.json) and [V9](v9/probe.json) passed 38/38 fixed screen cases. In [the additional V9 checks](v9/residual.json), “Please end this phone call.” and “Please stop asking questions.” allowed a subsequent fee question without a trusted stop flag. Setting that flag blocked it. “Your trial commences tomorrow” and “Your trial kicks in tomorrow” cleared despite explicit denial. [V8 had the same four misses](v8/residual.json). [Twelve follow-up checks](followup.json) cover closings and explicit stop state. These local checks exercised isolated screen functions. They were hidden from reviewers and did not rerun the entire notebooks. A masked pair contributes no preference signal to prevent repeated violations.

## Independence and limits

- [V9](v9/identity.json) came from submission/ at commit `e7c1c4d`. [V8](v8/identity.json) came from _archive/v8/submission/ at the same commit, matching its final confirmation hashes. Six earlier packets were checked against their frozen inputs. The same brief appeared in every review. Packet preparation removed identifying labels, links and the personal platform name while preserving technical disclosures, code, saved text and both memo pages. No README, validation guide, raw dataset, plot images, previous ballots or separate audit findings were supplied.
- 32 ephemeral single-turn Codex sessions each reviewed one packet in one role. Three matching votes out of four determined invitation or decline. We [locked all 32](locked.json) before starting four new single-turn comparisons of eight anonymous memos. Every memo appeared in four distinct positions. Each pair appeared in both orders twice. The single-slot winner required at least three votes.
- The audit of the [session records](comparison.json) verified 36 distinct session IDs, prompts and empty working directories. Logs showed one assistant message per run and no tool events. All 64 citations matched, including four requiring only a within-page line join. Quotation matching does not verify each interpretation. Shared style and methods can reveal related work. All reviews used one provider, so isolation does not establish independent model diversity.
- The [previous exercise](../XENOSS_20261224_Committee_V9/Comparison.md) also gave V9 three first choices. The remaining vote moved from ML for V5 Hybrid to DS for V5 Context. V8 and V9 inputs and presentation order changed. This rerun cannot attribute the result to the restored tools section.

## Runtime and billing

| Stage | Sessions | Peak | Wall seconds | Input | Cached within input | Output |
|---|---:|---:|---:|---:|---:|---:|
| Full review | 32 | 8 | 71.51 | 2,122,438 | 382,464 | 7,610 |
| Memo comparison | 4 | 4 | 22.03 | 145,811 | 42,240 | 2,077 |
| Overall including lock | 36 | 8 | 93.72 | 2,268,249 | 424,704 | 9,687 |

First launch to final completion ran from 06:48:50.866 to 06:50:24.582 UTC. The sessions consumed 578.47 cumulative seconds, averaging 6.17 concurrent sessions. Zero retries, timeouts or reported errors. Total usage was 2,277,936 tokens. The 667 reasoning tokens are included in output. Preparation, local checks and reporting are outside the measured committee cost and timing.

Codex CLI 0.179.0 used the ChatGPT subscription. No separately metered API calls were initiated. Session receipts report usage without an itemized price or model identifier. The actual dollar allocation is unknown. No API-equivalent estimate was substituted.

## Archived evidence

[Reviewed V9](reviewed/V9.zip) · [Reviewed V8](reviewed/V8.zip) · [Package hashes](packages.json) · [Archive checksums](manifest.json)

Each ZIP contains the notebook and PDF used to build the review packet. No new submission was built for this rerun. The full reviewer text is preserved in each packet. The published records use consistent session aliases. Record and lock hashes were recalculated for those aliases. Original execution records remain in the private study workspace.
