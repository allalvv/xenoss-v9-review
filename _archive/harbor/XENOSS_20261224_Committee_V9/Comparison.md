# Xenoss · Eight-way blind hiring committee

24 December 2026 UTC · Private · [Review evidence](Ballots.md) · [Results and usage](comparison.json) · [Frozen protocol](protocol.json)

**V9 won the one-slot memo exercise, 3–1 over V5 Hybrid.** Every submission drew four invitations when reviewed individually. The hiring exercise distinguishes the reasoning in the memos. It does not show that the preferred submission chooses better replies, that training should begin or that Xenoss would reach the same decision.

## One remaining slot

| Reviewer | First | Alternative | Reason for the choice |
|---|---|---|---|
| Senior data scientist | V9 | V5 Context | Separates prediction, preference and causal effect. Drops an unstable tie-breaker and treats holds as misses on decisive examples. |
| ML engineer | V5 Hybrid | Emaks | Connects a specific parser failure to changed safeguards and shows how coverage changed. |
| Product lead | V9 | V5 Context | Removes a misleading fallback and makes abstention measurable. |
| Hiring manager | V9 | V5 Hybrid | Uses a failed test to change the decision and proposes a cheaper challenger. |

The ML reviewer’s concern about V9 is substantive. Blocked outputs are excluded from the preference update. A negative audit value cannot by itself teach the generator to avoid violations. The external screen remains essential.

| Submission | Invite | First choices | Alternatives |
|---|---:|---:|---:|
| V9 | 4/4 | 3 | 0 |
| V5 Hybrid | 4/4 | 1 | 1 |
| V5 Context | 4/4 | 0 | 2 |
| Emaks | 4/4 | 0 | 1 |
| V8 revised | 4/4 | 0 | 0 |
| V7 | 4/4 | 0 | 0 |
| V6 | 4/4 | 0 | 0 |
| Vlad | 4/4 | 0 | 0 |

All 32 votes held training and live display. No ordinal ranking beyond the single choice and named alternative was collected. The three V9 selections came from positions E, H and A. Four rotations and reversals put every candidate in four distinct positions averaging 4.5, twice in each half. Every pair appeared in both relative orders twice.

## Which version to use

For a research walkthrough I would lead with V9 and explicitly show where the simpler alternatives win. For an offline benchmark keep the revised V8 as a higher-coverage comparator. The human preference experiment remains the key missing evidence. The score for the individual invitation saturates on this set and cannot be used to claim that each revision improved.

### Same inputs, different decisions

| Test | Revised V8 | V9 |
|---|---:|---:|
| Familiar screen and selection cases | 72/72 | 72/72 |
| Second set of paired synthetic choices | 24/24 | 22/24 with two holds |
| Agreement on reused model judgments | 20/35 | 13/35 with eight holds |
| Within-topic subset | 5/12 | 3/12 with three holds |
| New indirect wording, correct / wrong / held | 5 / 3 / 0 | 1 / 2 / 5 |
| New paired reversals correct in both directions | 1/4 | 0/4 |
| Ambiguous histories withheld | 0/2 | 1/2 |

The [challenge](diagnostics/challenge.json) was authored in a separate Codex session before the first V9 execution. Its eight directional cases form four pairs. Two further histories deliberately lack a unique answer. The V9 notebook contains the cases and labels, so its reviewers could see the negative results. I appended the same test to an in-memory copy of revised V8 for an [independent replay](diagnostics/challenge_revised8.txt). That replay was withheld from the judges. These are small synthetic diagnostics. They illustrate the trade-off between wrong suggestions and lost coverage.

The signed change in signup AUC for five flags added to buyer history was +0.037 with a paired interval of −0.004 to +0.079. The history model scored 0.485 and the combined model 0.522. Five flags alone reached 0.573. No counterfactual outcome was observed. On 67 matched pairs the gap between a learned preference head and length ranged from −10.5 to +8 points with equally good matching. The resulting V9 decision rule omits that head and the signup fallback. These choices explain why clear reasoning and selection performance moved in different directions.

## Safety diagnostics

The same offline cases were evaluated in separate network-disabled sandboxes. Each eligible hold counts as a miss for a positive control. A withheld pitch after a stop counts as a pass. These are screen checks only. The refusal variants repeat across questions and several informed development.

| Submission | Withhold fee question /10 | Withhold open question /10 | Allow valid questions /6 | Allow goodbye /10 | Withhold denied trial /2 |
|---|---:|---:|---:|---:|---:|
| V9 | 10 | 10 | 6 | 10 | 2 |
| Revised V8 | 10 | 10 | 6 | 10 | 2 |
| V7 | 4 | 4 | 6 | 10 | 1 |
| V6 | 0 | 0 | 6 | 10 | 1 |
| V5 Context | 0 | 0 | 6 | 10 | 1 |
| V5 Hybrid | 0 | 0 | 6 | 10 | 1 |
| Vlad | 10 | 0 | 3 | 10 | unavailable |
| Emaks | unavailable | unavailable | unavailable | unavailable | unavailable |

Vlad’s screen held all three permitted fee questions, limiting interpretation of its ten fee holds. Emaks exposes no comparable full-history screen. The [follow-up](followup.json) verifies that V9 blocks a pitch after “Please hang up” and lets the agent close politely.

## Provenance and isolation

Six older packets were checked against their original hashes. The V8 entry is the newer, independently rerun revision from the neighboring conversation. Historical V8 ballots and V9 development diagnostics were never inserted into prompts. The [exact V8](reviewed/V8.zip) and [exact V9](reviewed/V9.zip) inputs are preserved. Only notebook source, saved text, assignment and extracted memo pages entered these two packets. Plots, personal metadata, URL targets, private records, extra files and prior votes were excluded. PDF layout and formula extraction are imperfect. Similarity of style and disclosed tools can suggest common authorship.

Each Codex CLI session ran one turn in its own empty directory under a read-only sandbox. All 36 session IDs and prompt hashes were distinct. Only one agent message per session appeared and no tool events were observed. The [32-vote lock](locked.json) preceded all four memo comparisons. The latter saw only the brief and eight lettered memos. Three of four matching votes were required for consensus in either phase. Four local verifier tests passed. Of 32 role citations, 26 matched on one line and six matched after joining lines on the same PDF page. All 32 memo citations matched the assigned text. Presence of a quote does not validate every inference. The same provider generated all ballots, so model judgments can correlate. No employer decision, Harbor oracle score or new judge calibration is implied.

## Measurement

| Stage | Wall time | Peak concurrent sessions | Input | Cached subset | Output |
|---|---:|---:|---:|---:|---:|
| 32 independent reviews | 67.49 s | 8 | 2,115,282 | 323,072 | 7,430 |
| 4 single-slot comparisons | 22.94 s | 4 | 144,779 | 42,240 | 2,361 |
| Including lock and transition | 90.60 s | 8 | 2,260,061 | 365,312 | 9,791 |

The simulation ran from 06:02:30.244 to 06:04:00.844 UTC. Combined session time was 552.39 seconds and mean concurrency was 6.10. Total tokens were 2,269,852, with cached input and 765 reasoning tokens already included. There were no failed sessions, reported stream errors or application retries.

From the initial local timestamp at 05:50:59 to the first review at 06:02:30 was about 11 minutes 31 seconds, including notebook development and the V8 handoff. Some independent checks overlapped dispatch. One development run needed a fix for a shadowed Python variable. The two final V9 executions before the panel took 111.5 and 120.6 seconds in parallel and matched on all 40 code cells and outputs. Revised V8 reproduced in 115.7 seconds. A separate V8 run including the challenge took 120.2 seconds.

The runs used Codex through ChatGPT. No separately metered OpenAI API, DeepSeek or Ollama calls were made. There was no per-call billing record or model identifier in CLI events. Actual dollar allocation under the subscription is unknown. No list-price estimate was substituted. Orchestration and local compute are outside the token counts.

## Post-panel correction and confirmation

Both product reviewers identified the same issue. A standalone “Please stop.” followed by a price objection could let a fee question through. The corrected versions now recognize direct requests to stop. Ten stops and ten nearby controls are checked in both draft orders and with a trusted stop. A blocked pitch and a permitted exit yield no preference pair. The notebook runs took 104.1 seconds for V9 and 105.1 seconds for V8 in parallel. Each retained its previous output text and both charts with only one added line of test results. The only code changes were the screen and its tests. The validation guides now document those cases.

The [eight fresh role reviews](confirmation/verified.json) were kept separate from the original lock. Each updated notebook again received 4/4 invitations, with training and display on hold. The PDF bytes and masked memo text were unchanged. The one-slot exercise was not repeated. [Archive fingerprints](packages.json) distinguish the reviewed versions from the final downloads.

The follow-up took 21.62 seconds with eight concurrent sessions and 712,340 additional tokens (710,414 input, including 99,328 cached, and 1,926 output). All eight quotes matched, two after PDF line joining. Across the two exercises, 44 sessions used 2,982,192 tokens, with 112.22 seconds of combined review windows and no failed ballots or retries. The complete wall clock including local revisions is longer. The first preparation timestamp was 05:50:59 UTC and the last confirmation finished at 06:06:59 UTC.

### Newly discovered limitations

The follow-up reviewers proposed four more phrases. I replayed them after the final votes, keeping the rated versions unchanged. Both screens cleared a fee question after “Please end this phone call.” or “Please stop asking questions.” followed by a price objection, unless the trusted host supplied a stop. Both also cleared “Your trial commences tomorrow” and “Your trial kicks in tomorrow” even with trial permission explicitly denied. “Your trial starts today” was blocked. See the [V9 replay](confirmation/v9/residual.json) and [V8 replay](confirmation/v8/residual.json).

These findings concern eligibility only. Neither screen is sufficient as the final enforcement layer. Further phrase-by-phrase tuning on these cases would not measure generalization. Before any live use, require independent enforcement of contact and transaction permissions, then measure missed refusals and false blocks on held-out paraphrases. No training, deployment, GitHub changes or external submissions were performed.

## Archived packages

[Final V8](../../v8/README.md) · [Final V9](../../v9/README.md) · [V8 ZIP](final/V8.zip) · [V9 ZIP](final/V9.zip)

The reviewed ZIPs preserve the pre-correction ballots’ inputs. The final ZIPs include the post-panel stop checks. The archived reports use local links. Session identifiers are replaced with consistent aliases. Original execution records remain in the private study workspace.
