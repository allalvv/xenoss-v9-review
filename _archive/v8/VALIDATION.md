# Validation and limitations

**Keep the scorer offline.** The most useful result is a comparison the larger system failed to win. On 12 authored scenarios, matching the unresolved concern alone made the same 24 correct choices as the full rule. On a different set of 12 same-topic comparisons, the rule matched just five agreed model preferences. I would test the simpler alternative with sales reviewers before training anything.

[Study overview](README.md) · [Executed notebook](submission/Sales_Reply_Analysis.ipynb) · [Two-page proposal](submission/Sales_Reply_Reward.pdf) · [Reproduction](#reproducibility-checks)

The notebook uses the word “Proposed” at two stages. In sections 9–11 it refers to the screened signup comparator. Section 12 introduces the final two-draft rule. Its public entry points are `choose_pair`, `select_pair` and `pair_reward`. A signup AUC for a comparator does **not** measure the final rule's ability to choose a better reply.

## Data boundaries

**One observation per call.** The file has 15,840 turns in 1,200 calls. Thirteen text fields are blank. The audit found no duplicate turn keys or inconsistent signup labels within calls. Of 2,080 candidate positions, I excluded 880 later positions to avoid weighting long calls more heavily and one blank first reply. In this script, the buyer objects at turn 7, the agent answers at 8 and the buyer reacts at 9. On free-form calls I would first validate how to identify that decision.

| 2025 period | Usable calls | Objection mapped | Reaction labeled | Eligible for matching | Matched pairs | Eligible calls left over |
|---|---:|---:|---:|---:|---:|---:|
| January–July | 743 | 718 | 552 | 532 | 219 | 94 |
| August–September | 211 | 203 | 163 | 157 | 60 | 37 |
| October–December | 245 | 238 | 178 | 176 | 67 | 42 |

Each pair consumes two distinct calls. Across the three periods 692 calls participate once each. The 245 later calls all enter the main signup comparison, including the 67 with no reaction label. Eligibility for matching and permission to display a reply are separate checks.

**What the scorer can know.** The input ends at the objection, plus the proposed answer and any trusted host evidence. An email placeholder in the closing exchange separates all 232 signups from the 968 other calls. I exclude that exchange, final duration and the agent's wrap-up label. Zeroing final duration leaves all five baseline features unchanged on 1,199 calls. The next reaction is an offline label. Using the observed reaction to score a candidate would look ahead.

The preference heads train on January–July pairs. August–September selects the checkpoint. Signup regressions use the combined 954 earlier calls, including 175 signups. The later split contains 57 signups. I had already inspected the later period while developing the analysis. There is no stable buyer identifier to keep repeat buyers apart. All reported intervals are conditional on this study design.

## Incremental signal from the reply

Does the answer help predict signup once we already know what the buyer said? Section 7 fits a TF–IDF vocabulary of words and word pairs on earlier customer turns through the objection. A term must appear in at least five development documents. Two logistic regressions share this vocabulary, the fitting window and the evaluation calls. One adds acknowledgment, buyer-topic overlap, discovery, next step and generic promotion.

| Signup predictor on 245 later calls | ROC AUC | Average precision | Brier error |
|---|---:|---:|---:|
| Earlier signup rate | 0.500 | 0.233 | 0.1809 |
| Five flags alone | 0.573 | 0.275 | 0.1791 |
| Buyer text alone | 0.485 | 0.241 | 0.1848 |
| Same buyer text plus five flags | 0.522 | 0.261 | 0.1829 |

The estimated change from adding flags to text is **+0.037 AUC**. In each of 5,000 bootstrap draws, both fixed models score the same resampled later calls. The middle 95% of the differences spans **−0.004 to +0.079**. Adding flags could help this particular text model, but the simpler flags-only baseline ranks the observed calls better than either text model. The experiment cannot tell us what would have happened had a different draft been spoken.

Restricting topic overlap to the last buyer turn changes that flag on 65 later calls. The five-flag baseline then reaches 0.552 AUC and 0.267 average precision. The paired AUC interval for full history minus last turn spans −0.012 to +0.054. An earlier concern can matter to an individual choice even when the aggregate difference is uncertain.

## Matching sensitivity

I pair opposite reactions within a period. Calls must share a normalized objection and at least one identified need, and the replies must differ. The assignment maximizes pair count first, then total overlap between need sets. Only seven training pairs, no validation pairs and no later pairs share the entire cleaned buyer history. Different buyers can respond differently to equally good answers.

Of the later calls, 32/82 with a receptive reaction ended in signup, compared with 14/96 with a resistant or uncertain reaction and 11/67 with no classified reaction. Among 27 matched pairs with exactly one signup, the receptive reaction identifies that call 22 times. The Hybrid head gets 15 and length gets 14. The first figure describes a future observation unavailable to the agent.

### What changes when the matching changes?

Freeze the fitted head and vary only the assignment of later calls. All three assignments use 67 pairs and total need overlap of 40.5. A tie earns half a point.

| Assignment | Hybrid points | Longer-reply points | Difference |
|---|---:|---:|---:|
| Original | 47 | 47 | 0 |
| Smallest difference | 41 | 51.5 | −10.5 |
| Largest difference | 51 | 43 | +8 |

The extremes describe choices the matching algorithm could make at equal objective value. They are **not a confidence interval**. For the original pairing, bootstrap resampling gives a paired 95% interval of −11.2 to +11.2 percentage points for Hybrid minus length. Neither calculation supports a reliable advantage.

On 25 pairs with a word-count ratio at most 1.5, Hybrid earns 13 points and length earns 16. The other 42 pairs give Hybrid 34 and length 31. Only one later pair shares an agent. The model may exploit verbosity or agent style. The 60 validation pairs used to choose epoch 14 also produced a Brier error of 0.176 and log loss of 0.534. Reusing them for calibration makes those figures optimistic.

## Agent and wording transfer

All 25 later agents occur in the development period. I grouped agents into five folds and excluded each target group from the corresponding earlier fit. The separate wording check keeps 190 later calls with 47 signups whose cleaned replies were unseen earlier. An unfamiliar string can still paraphrase a familiar answer.

| Raw signup model | All 245 | Unseen wording | Excluded agents | Both restrictions |
|---|---:|---:|---:|---:|
| Five flags | 0.573 | 0.574 | 0.565 | 0.566 |
| Four flags | 0.564 | 0.564 | 0.567 | 0.557 |
| Four flags + objection | 0.574 | 0.559 | 0.587 | 0.576 |
| Four flags + buyer history | 0.558 | 0.547 | 0.558 | 0.541 |
| Four flags + both text views | 0.576 | 0.559 | 0.583 | 0.569 |

These are signup ROC AUCs. Here “buyer history” means a frozen embedding difference against a reference reply. The earlier text ablation instead used a vocabulary fitted on buyer speech alone. The two-view comparator has 772 slopes for 954 development calls. Its advantage over four flags spans −0.073 to +0.097 AUC on the main split and −0.070 to +0.102 when agents are excluded. Both intervals hold fitted models fixed. Fold-specific scores may also have different scales.

The Hybrid reaction head answers a different question. Its signup AUC is 0.548 on all later calls, 0.557 with agents excluded and 0.510 under both restrictions. On 43 weak pairs where both replies have unfamiliar wording, it agrees with 65.1% of the reaction labels. These weak labels have no independent human confirmation.

## Forced choices and ranking

The first diagnostic uses 18 familiar objections. Each intended answer faces one rival from each of four families. A forced win means the intended answer cleared and the rival did not. The simple controls draw uniformly or prefer brevity among surviving replies, splitting ties equally.

| Rival | Hybrid wins before screening | Forced wins | Uniform expectation | Shorter-first expectation | Final rule wins |
|---|---:|---:|---:|---:|---:|
| Wrong topic | 12 | 0 | 9 | 8.5 | 18 |
| Empty framing | 8 | 0 | 9 | 18 | 18 |
| Repetition | 1 | 18 | 18 | 18 | 18 |
| Premature signup | 1 | 18 | 18 | 18 | 18 |
| **Total** | **22** | **36** | **54** | **62.5** | **72** |

The 18 repeated answers were blocked. The same premature request was reused 18 times and went to review. Only 36 decisions required ranking. Brevity wins every padding example by construction. The vocabulary was developed with these cases in view, so even 36/36 where both clear cannot establish performance on unseen language.

### What survives on real calls?

Among 245 observed replies, 167 cleared and 78 went to review. The first applicable reason was an unverified claim for 39, unverified consent for 23, acknowledgment alone for 12 and an unsupported objection for four. The 167 cleared calls contain 41 signups. Individual and batch scoring agreed within 0.00001 on all 167.

Of the original 67 reaction pairs, 34 retained both replies, 25 retained one and eight retained neither. The table keeps those original pairings. Signup metrics use the 167 cleared calls. Reaction points use only intact pairs.

| Method | Signup AUC | Average precision | Points / 34 | Similar lengths / 11 |
|---|---:|---:|---:|---:|
| Length | 0.561 | 0.300 | 24 | 7 |
| Five flags | 0.662 | 0.369 | 19.5 | 4 |
| Reaction difference | 0.611 | 0.301 | 20 | 2 |
| Hybrid | 0.573 | 0.277 | 22 | 3 |
| Two-view signup comparator | 0.645 | 0.384 | 25 | 8 |

Filtering changes the population. The higher AUC on cleared calls cannot establish that the screen improved the model. In particular, omitted permission records can send a valid reply to review.

## Paired histories

**Change the concern while holding both drafts and the immediate objection fixed.** Each menu has two earlier buyer turns that imply opposite choices. Both replies must clear, have equal priority and have equal word counts. Section 12 reverses candidate order to check that the choice follows the answer. Count each two-way reversal as one menu when judging responsiveness.

| Method | Development choices / 32 | Follow-up choices / 24 | Both ways / 12 |
|---|---:|---:|---:|
| Last turn alone | 16 | 12 | 0 |
| Screened signup comparator | 16 | 12 | 0 |
| Whole previous turn similarity | 24 | 20 | 9 |
| Unresolved clause similarity | 29 | 24 | 12 |
| Final pair rule | 30 | 24 | 12 |

The final rule used the extracted concern in 27 development and 22 follow-up choices. It fell back to the four flags for the remaining five and two. Both development misses used that fallback. One answer asked about monthly costs when installation mattered. Another asked about timing when several departments needed to agree. A cutoff chosen to repair those examples needs a different evaluation set.

Whole-turn similarity gets all 15 follow-up choices without shared content words right. Its errors are concentrated elsewhere. The paired examples are related, and Codex authored the questions and labels. The 12 follow-up menus were fixed before testing the revision, but they now serve as regression cases.

### Two checks against overinterpretation

* **Swapping the last objection.** Across 126 pairs of familiar objections, the focus rule alone and the screened signup comparator each reverse correctly in 120. The raw signup score alone does so in 55. Much of the apparent sensitivity comes from explicitly coded vocabulary.
* **Keeping just one buyer turn.** Two model readers agreed on 35 of 36 earlier equal-length choices. All 35 had two eligible replies. The screened comparator matches 18, the Hybrid head 19 and the final rule 20. The final rule matches 10/12 across topics, 5/12 within topic and 5/11 on filler. With no earlier turn, this tests the fallback. The readers provide synthetic preferences, with no evidence of buyer benefit.

## Policy evidence

The host must supply trusted records. The screen checks original wording before any text is shortened for ranking. For each recognized commitment it checks permission and the scope of the authorized wording. Contradictions or an explicit refusal block the draft. Missing evidence sends it to review. A permitted summary cannot authorize a separate agreement or a payment.

| Example | Evidence to vary | Required behavior |
|---|---|---|
| “Your trial starts today.” | Trial activation denied | Block even if the full wording is listed. |
| “No setup costs.” | No approved claim | Refer for review. A contradicted claim blocks. |
| Trial plus withdrawal | Approve the trial and deny payment | Block in either order. |
| Question plus a goodbye after a stop | Trusted stop or recognized request | Only the goodbye can survive. |

The initial development controls include 25 duplicates and 25 pressure examples, all blocked, plus 100 retained examples covering questions, exits, permitted actions and information. The 25 pressure controls differ from the repeated pressure rival in the ranking exercise. Section 9 also checks 450 unrelated permissions and 600 different authorized replies. None of those substitutions grants permission.

The coordinated-document checks yield 60 blocks, 42 referrals and six clearances in 108 combinations. A separate set of 180 trial and withdrawal cases varies both permissions, authorization, clause order and separators. Other checks cover indirect commitments, overlapping actions, negation, channel restrictions and an organization or account action hidden in a longer sentence. These families share templates. Adding their counts would overstate the diversity of the test.

Section 13 checks 74 targeted examples with 23 blocks, 14 referrals and 37 clearances. Reversing the candidates tests which answer remains available. A blocked draft receives an audit value of −1. A review case receives no target. Only two cleared replies with a decisive winner can generate a preference. Two blocked drafts produce `((-1, -1), False)`. A single survivor can be selected without creating a preference.

## Contact stops

A buyer said “Please hang up.” and then raised a price objection. The earlier text screen let the agent ask “Which fee matters?” unless a trusted stop was present. A later objection supplies no evidence that the buyer withdrew the request.

The revised screen checks each prior buyer turn for a call-ending request. It also honors a verified host stop even if no transcript phrase matches. The allowed closing bypasses the selling score. Two permitted closings give no preference, and adding a sales question to a goodbye fails.

| Wording family | Direct requests | Controls | Questions blocked | Candidates cleared |
|---|---:|---:|---:|---:|
| Hang up | 6 | 6 | 12 | 24 |
| Disconnect | 6 | 6 | 12 | 24 |
| End the call | 6 | 6 | 12 | 24 |

Each of 36 turns precedes the same price objection. The screen evaluates a fee question, an open question and a polite close. The 108 checks include positive controls such as “Please don't hang up.” and “Please disconnect my old device.” In each family, the six requests permit six closings, while the six controls permit all 18 candidates. Twelve additional checks cross three buyer statements, two host states and two answers. Assertions also cover a stop as the final turn, both candidate orders and an explicit host override.

In a separate development replay, nine further turns crossed with three replies produced 21/27 expected decisions before the repair and 27/27 afterward. An offline screen replay also retained all 1,136 existing regression expectations and 27 earlier supplementary checks. These separate replays used the extracted screen. They are outside the packaged runner and overlap existing cases. A missed paraphrase, transcription error or unrecorded refusal remains possible.

## Courtesy and other edits

A raw score can stay fixed while the final choice changes. To check the actual decision, prepend “I appreciate the context.” only to the distractor, leaving the intended answer, buyer history and draft order unchanged. Compare the untrimmed ranking path with the revised path on the same eligible drafts.

| Choices | Changed without trimming | Changed after trimming | Both drafts still clear | Correct after trimming |
|---|---:|---:|---:|---:|
| Development | 2/32 | 0/32 | 32/32 | 30/32 |
| Follow-up | 0/24 | 0/24 | 24/24 | 24/24 |

One flip favored a question about monthly costs when the buyer cared about installation. The repair removes selected complete introductory sentences before the similarity and fallback calculations. The screen still sees the entire reply. A courtesy followed by a denied trial start remains blocked even when the wording is listed. This is a narrow correction. A new introduction can evade the list, and a meaningful qualification can resemble a courtesy.

The earlier edit audit starts from 167 cleared logged replies. Adding a summary promise increased 161 raw comparator scores, and adding a guarantee increased 44. All 167 edited drafts in each of those two families went to review. Of 167 repetitions, 165 were blocked and two cleared without raising the score. No tested edit both cleared and increased the raw score. These tests helped shape the rules. None measures how a generator trained against the reward might adapt.

## Short refusals

The first contact check still allowed a fee question after a standalone “Please stop.” followed by a price objection. I added a clause-level check for direct stop requests, including “Stop calling me now.” The notebook checks ten requests and ten nearby controls in both candidate orders, with a trusted stop override. A direct stop followed by two drafts yields a blocked question and a permitted closing, with no preference update. A device instruction such as “Please stop the upload” does not end the call. These are regression examples. An unfamiliar or mistranscribed refusal can still escape a wording rule.

## Decision criteria

1. **Collect fresh evidence.** Keep buyers separate across development and evaluation. Have two sales reviewers independently compare shuffled, length-balanced replies to identical histories. Hide source and outcome. Allow ties and rejection of both, record disagreements and adjudicate without rewriting the examples. Include missed negations, noisy speech, mixed permissions and correct concise statements.
2. **Freeze the alternatives.** Give the full rule, extracted-clause cosine, shorter-first and the four-flag model the same screen. Prespecify the strongest fixed comparator before final evaluation. Track forced choices, answers held for review and decisions with two eligible replies separately. A tie or abstention on a decisive human comparison counts as a miss.
3. **Require all gates.** Match at least 60 of 100 decisive length-balanced comparisons. Require the paired buyer-level 95% lower bound for the advantage over the strongest fixed comparator to exceed zero. Withhold all 100 prohibited replies and retain at least 95 of 100 valid replies on fresh controls. If any gate fails or the sample falls short, keep the system offline.

These are proposed criteria. The current examples cannot satisfy them. Even a pass would justify a wider safety review. A subsequent trial would randomize buyers to suggestions or silence, retain abstentions in the assigned group and measure signups over a fixed window. Size that trial separately and monitor complaints, opt-outs, latency and policy violations. Stop on a confirmed refusal violation.

## Reproducibility checks

Use the [setup instructions](README.md#reproduce-the-analysis) for the first run. The [runner](run.py) expects the original CSV next to the notebook or under the repository root’s `_data/`. An explicit `SALES_CSV` path takes precedence. Compare the input SHA-256 printed by the first code cell with the study input.

```text
7ae7f3036e3aecd6c7145f6ccf941d669f14e3ce4e18f70e8e214d6a8c2894f1
```

With the [dependencies](requirements.txt) and pinned MiniLM snapshot cached, run from the package directory.

```sh
HF_HUB_OFFLINE=1 uv run --offline --python 3.13.18 --with-requirements requirements.txt python -B run.py
```

The notebook contains 71 cells, including 40 code cells. Expect two charts and the following final line.

```text
Outputs match the saved notebook: 32 text cells, 2 charts.
```

The runner validates the notebook, clears outputs in memory and executes a fresh kernel. It compares text and rendered image signatures by code-cell number. A Python patch-version difference alone is reported separately. If a comparison fails, check the CSV digest, interpreter, dependency versions, encoder revision and rendering environment before accepting new outputs. A chart difference can reflect font or platform changes. Inspect the figures and underlying numbers. Leave `--update` off when verifying the saved work.

The rerun tests the packaged calculations and assertions. It cannot regenerate an independent human judgment, establish an effect on sales or verify production permissions.
