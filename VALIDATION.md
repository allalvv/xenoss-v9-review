# Validation and limitations

Audit the [V9 analysis](submission/Sales_Reply_Analysis.ipynb) and [two-page memo](submission/Sales_Reply_Reward.pdf) here. For the design, see the [study overview](README.md) and [worked example](README.md#one-decision-in-two-conversations). To rerun the analysis, follow the [reproduction steps](README.md#reproduce-the-analysis).

**Hold training and live suggestions.** On the second set of 24 familiar choices, clause similarity alone gets all 24. The proposed selector gets 22 and withholds two. With indirect wording, it gets one of eight decisive choices right. The [post-review replay](#known-misses-after-review) identified four missed stops or unauthorized promises. The revised screen catches those examples. Unseen paraphrases remain a risk.

In notebook sections 9–11, “Proposed” means the screened signup comparator. Section 12 introduces the final two-draft rule through `choose_pair`, `select_pair` and `pair_reward`. Signup AUC measures how well the comparator separates calls with and without a signup. It cannot tell you which reply is better.

**Contents**

- [Data boundaries](#data-boundaries)
  - [Technical checks](#technical-checks)
- [Reply features and objection matching](#reply-features-and-objection-matching)
  - [Objection and reaction labels](#objection-and-reaction-labels)
- [Incremental signal from the reply](#incremental-signal-from-the-reply)
  - [Same calls and different targets](#same-calls-and-different-targets)
- [Matching sensitivity](#matching-sensitivity)
  - [Preference heads and calibration](#preference-heads-and-calibration)
  - [Two replies under a shared history](#two-replies-under-a-shared-history)
  - [What changes when the matching changes?](#what-changes-when-the-matching-changes)
- [Agent and wording transfer](#agent-and-wording-transfer)
- [Forced choices and ranking](#forced-choices-and-ranking)
  - [What survives on real calls?](#what-survives-on-real-calls)
- [Paired histories](#paired-histories)
  - [Objection swaps and reused labels](#objection-swaps-and-reused-labels)
- [Indirect wording](#indirect-wording)
- [Policy evidence](#policy-evidence)
  - [Consent across sentences](#consent-across-sentences)
  - [Scope and boundary checks](#scope-and-boundary-checks)
- [Contact stops](#contact-stops)
- [Courtesy and other edits](#courtesy-and-other-edits)
  - [Raw score changes on cleared replies](#raw-score-changes-on-cleared-replies)
- [Short refusals](#short-refusals)
  - [Known misses after review](#known-misses-after-review)
- [Decision criteria](#decision-criteria)
- [Reproducibility checks](#reproducibility-checks)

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

### Technical checks

The [runner](run.py) executes in a fresh kernel. The analysis fixes the model seed at 42, runs the frozen encoder in evaluation mode and fits only the small heads and regressions. Use the cell numbers to distinguish saved evidence from additional review exercises.

| Check | Expected observation | Where to inspect |
|---|---|---|
| Input and grouping | 13 missing texts, zero duplicate keys, zero conflicting call labels | Cells 1–2 |
| Feature timing | All 1,199 vectors unchanged with final duration zeroed | Cell 4 |
| Feature controls | 48 authored cases, 24 latest-turn checks, five business topics and three need checks | Cell 6 |
| One-to-one matching | 219, 60 and 67 disjoint pairs, with 692 calls used | Cells 7–8 |
| Encoder | Zero trainable encoder weights, 384 text features per view | Cells 9–10 |
| Replay | 40 executed code cells, 32 with text, two charts and a two-page memo | [Reproducibility checks](#reproducibility-checks) |

## Reply features and objection matching

The signup comparator uses five binary indicators. The coefficients below come from the fit on 954 earlier calls. A coefficient is a conditional change in fitted log odds when the indicator switches on. No buyer was randomly assigned a reply.

| Flag | Example cue or condition | Coefficient |
|---|---|---:|
| Acknowledgment | “fair point” or “understand” | +0.006 |
| Topic match | A buyer turn and the reply share a topic pattern | +0.204 |
| Discovery | “what would” or “who else” | −0.356 |
| Next step | A date marker or “can we book” | +0.017 |
| Generic pitch | “great product” or “like I said” | −0.200 |

Acknowledgment, next step and generic pitch use local negation checks. Discovery uses a question pattern. Topic match looks across customer turns and can pick up an older concern. A high flag score can reflect the sales situation. For example, an agent may ask more discovery questions when a sale is already difficult.

### Objection and reaction labels

The vocabulary covers timing, price, approval, value and existing providers. The mapper compares cleaned text to objection templates. It requires a best similarity ratio of at least 0.83, a gap of at least 0.08 over the runner-up and a matching negation count. Malformed apostrophes can cause an abstention. These string thresholds are separate from the [cosine thresholds](README.md#rank-the-eligible-alternatives).

Five receptive and five uncertain or resistant cleaned phrases supply the weak labels. Unrecognized phrases remain unlabeled. For example, “alright go ahead” is receptive, while “not really convinced” is resistant. Removing “not” leaves an unclassified reaction. Neither a request to continue nor a pause guarantees that the reply was useful.

| Matched objection | Training | Validation | Later |
|---|---:|---:|---:|
| Timing | 72 | 20 | 29 |
| Value | 40 | 10 | 7 |
| Approval | 33 | 6 | 10 |
| Price | 31 | 12 | 12 |
| Existing provider | 43 | 12 | 9 |

## Incremental signal from the reply

Does the answer help predict signup once we already know what the buyer said? Section 14 fits a TF–IDF vocabulary of words and word pairs on earlier customer turns through the objection. A term must appear in at least five development documents. Two logistic regressions share this vocabulary, the fitting window and the evaluation calls. One adds acknowledgment, buyer-topic overlap, discovery, next step and generic promotion.

| Signup predictor on 245 later calls | ROC AUC | Average precision | Brier error |
|---|---:|---:|---:|
| Earlier prevalence | 0.500 | 0.233 | 0.1809 |
| Five flags | 0.573 | 0.275 | 0.1791 |
| History | 0.485 | 0.241 | 0.1848 |
| History + flags | 0.522 | 0.261 | 0.1829 |

The estimated change from adding flags to text is **+0.037 AUC**. In each of 5,000 bootstrap draws, both fixed models score the same resampled later calls. The middle 95% of the differences spans **−0.004 to +0.079**. Adding flags could help this particular text model, but the simpler flags-only baseline ranks the observed calls better than either text model. The experiment cannot tell us what would have happened had a different draft been spoken.

Restricting topic overlap to the last buyer turn changes that flag on 65 later calls. The five-flag baseline then reaches 0.552 AUC and 0.267 average precision. The paired AUC interval for full history minus last turn spans −0.012 to +0.054. An earlier concern can matter to an individual choice even when the aggregate difference is uncertain.

The combined model trails five flags alone by **−0.050 AUC** (95% interval −0.137 to +0.036). Subtracting rounded table entries can differ from the unrounded contrast. Lower Brier error means a smaller mean squared probability error. Average precision depends on the signup prevalence, which rises from 18.3% to 23.3% across the two windows.

### Same calls and different targets

Section 7 instead predicts the next reaction. This regression fits the vocabulary on earlier examples with known reactions. On the 178 labeled later calls, reaction AUC rises from 0.532 with history alone to 0.601 with the flags. Of 88 positive reaction differences, 40 precede uncertain or resistant responses. The difference is a noisy signal of receptivity.

| Score | Later signup AUC | 95% call interval | Average precision | AUC on 238 mapped objections |
|---|---:|---:|---:|---:|
| Length | 0.550 | 0.465–0.631 | 0.260 | 0.556 |
| Five-flag logistic regression | 0.573 | 0.488–0.652 | 0.275 | 0.570 |
| Reaction difference | 0.575 | 0.492–0.656 | 0.290 | 0.573 |
| Hybrid preference head | 0.548 | 0.465–0.629 | 0.250 | 0.550 |

Using the latest topic alone also moves the reaction difference to 0.538 signup AUC and 0.296 average precision. The paired AUC interval for full history minus latest spans −0.004 to +0.077. For Hybrid minus the reaction difference, the paired interval on all later calls spans −0.087 to +0.034. These comparisons reuse the same outcomes.

**Direct check on the final reward.** I paired each recorded answer with each fixed reference below, preserving the observed history. Section 14 verifies that swapping drafts leaves the decision unchanged. A win or loss requires two eligible drafts and a unique winner. The signup belongs to the recorded call only.

| Reference question | Logged answer won, signups/calls | Logged answer lost, signups/calls | Excluded / 245 |
|---|---:|---:|---:|
| What would you like to clarify first? | 20/77 (26.0%) | 14/50 (28.0%) | 118 |
| What does your current provider do well? | 17/61 (27.9%) | 17/67 (25.4%) | 117 |

Changing the reference reverses the observed direction. The two comparisons reuse the same 245 calls and select different subsets. Neither reference was spoken. These descriptive results give no estimate of the effect of intervening on a reply.

## Matching sensitivity

I pair opposite reactions within a period. Calls must share a normalized objection and at least one identified need, and the replies must differ. The assignment maximizes pair count first, then total overlap between need sets. Only seven training pairs, no validation pairs and no later pairs share the entire cleaned buyer history. Different buyers can respond differently to equally good answers.

Of the later calls, 32/82 with a receptive reaction ended in signup, compared with 14/96 with a resistant or uncertain reaction and 11/67 with no classified reaction. Among 27 matched pairs with exactly one signup, the receptive reaction identifies that call 22 times. The Hybrid head gets 15 and length gets 14. The first figure describes a future observation unavailable to the agent.

### Preference heads and calibration

Each admissible edge has weight 1,199 plus the size of the intersection of need sets divided by the size of their union. The large constant prioritizes cardinality. The matching routine never uses the eventual signup to pick a partner. The weak winner is longer in 142/219 training pairs, 39/60 validation pairs and 46/67 later pairs.

The [training objective](README.md#test-whether-the-learned-head-beats-length) uses a zero-initialized linear head without bias. Adam takes 100 full-batch steps at learning rate 0.02. The smallest validation loss selects the checkpoint. MiniLM tokenizes up to 128 tokens, pools with the attention mask and normalizes its vectors.

| Input | Width | Epoch | Validation loss | Later agreement | 95% pair interval | Later ties | Later loss |
|---|---:|---:|---:|---:|---:|---:|---:|
| Length rule | 1 | N/A | N/A | 70.1% | 59.0–80.6% | 2 | N/A |
| Flags | 5 | 36 | 0.5668 | 64.2% | 53.0–74.6% | 6 | 0.671 |
| Reply only | 384 | 65 | 0.5640 | 67.2% | 55.2–77.6% | 0 | 0.616 |
| Joint text | 384 | 15 | 0.5764 | 68.7% | 56.7–79.1% | 0 | 0.611 |
| Hybrid | 389 | 14 | 0.5345 | 70.1% | 58.2–80.6% | 0 | 0.612 |

The validation reliability check groups the 60 oriented pairs into four groups of 15 by predicted probability of a left win. Mean predictions are 0.283, 0.445, 0.575 and 0.756. Observed fractions are 0.133, 0.267, 0.467 and 0.933. The implied probabilities refer to agreement with the weak labeling process. They offer little basis for estimating buyer preference.

### Two replies under a shared history

Cell 16 recomputes both replies with the history from one side of each matched pair. It repeats the computation with the other history. This removes one source of score variation while keeping the original reaction labels. Those labels still came from different conversations.

| Shared history | Length / 67 | Five flags / 67 | Reaction difference / 67 | Hybrid / 67 |
|---|---:|---:|---:|---:|
| Receptive side | 47 | 35 | 42 | 47 |
| Other side | 47 | 35.5 | 41.5 | 47 |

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

Cell 36 checks that the priority tuple and its integer representation give the same result for all 64 ordered pairs of binary triples. It reruns the two histories on page 1 with both candidate orders. The scores tie at 7 in both contexts. Changing the unresolved concern from exports to search reverses the selected answer. This example tests implementation consistency. It cannot validate the choice of priorities or thresholds.

Section 12 fixes the immediate objection and two equal-length drafts, then changes the preceding turn. Each row of the next table covers two sets of menus. Both ways means the method picks the intended question under each of the two opposite histories. A hold counts as a miss for a decisive target. Candidate reversal checks guard against picking a position.

| Method | Correct / 32 | Held / 32 | Both ways / 16 | Correct / 24 | Held / 24 | Both ways / 12 |
|---|---:|---:|---:|---:|---:|---:|
| Signup policy | 16 | 0 | 0 | 12 | 0 | 0 |
| Whole turn | 24 | 0 | 9 | 20 | 0 | 9 |
| Clause only | 29 | 0 | 13 | 24 | 0 | 12 |
| Proposed | 25 | 7 | 10 | 22 | 2 | 10 |

The screen alone and a shorter-first rule tie on every choice here. Breaking every tie at random yields expectations of 16 and 12. Clause only compares raw draft similarity to the one remaining clause when available. The final rule also checks priorities and requires a minimum similarity and margin. A hold can avoid a wrong answer at the cost of useful coverage.

Across the 56 familiar decisions, the proposed rule answers 47, holds nine and makes no wrong selection among the answers. Its conditional accuracy of 47/47 hides nine missed opportunities. The two directions of one menu are correlated, and the examples informed development. The [indirect cases](#indirect-wording) probe a different failure.

### Objection swaps and reused labels

Section 10 changes the final objection instead of the earlier concern. It swaps 18 familiar objections in pairs and excludes combinations within the same objection family. The resulting 126 contrasts include 21 with equal word counts. Focus alone explains most of the success of the screened comparator.

| Method | Both directions correct / 126 | Same choice | Ties | Both wrong | Both correct at equal length / 21 |
|---|---:|---:|---:|---:|---:|
| Hybrid head | 39 | 87 | 0 | 0 | 7 |
| Topic flag | 84 | 4 | 38 | 0 | 16 |
| Focus | 120 | 0 | 6 | 0 | 20 |
| Signup alone | 55 | 68 | 0 | 3 | 10 |
| Screened comparator | 120 | 6 | 0 | 0 | 20 |

Section 11 reuses two model readers’ judgments. They agree on 35 of 36 choices. Both drafts clear in all 35. The screened comparator matches 18, the Hybrid head 19 and signup alone 14. Removing the comparator’s tie-breaker leaves 18 matches. Section 12 replays the final selector on the same labels, with only the final buyer turn available.

| Family | Agreed labels | Matched | Disagreed | Held |
|---|---:|---:|---:|---:|
| Across topics | 12 | 8 | 2 | 2 |
| Within a topic | 12 | 3 | 6 | 3 |
| Filler | 11 | 2 | 6 | 3 |
| Total | 35 | 13 | 14 | 8 |

## Indirect wording

Section 15 contains ten fixed cases from a separate Codex session. Four pairs of histories reverse the intended answer. Two other histories have no preferred question. The cases test indirect language. They do not provide observed human preferences or independent sales outcomes.

| Method | Correct / 8 | Wrong / 8 | Held / 8 | Both ways / 4 | Ambiguous held / 2 |
|---|---:|---:|---:|---:|---:|
| Signup | 4 | 4 | 0 | 0 | 0 |
| Clause only | 2 | 3 | 3 | 0 | 1 |
| Proposed | 1 | 2 | 5 | 0 | 1 |

The case numbers match cell 40. “Hold” means the selector returns `None`. A blank priority in the buyer’s history can warrant a hold, but a missed decisive choice still counts against the method.

| Case | Intended focus | Selected focus | Route |
|---|---|---|---|
| 1 | Additional cards | Hold | Ambiguous history |
| 2 | Reimbursements | Reimbursements | Prior concern |
| 3 | Reporting | Hold | Ambiguous history |
| 4 | Excess usage | Hold | Weak evidence |
| 5 | Neither issue takes priority | Hold | Ambiguous history |
| 6 | Replacement cards | Hold | Ambiguous history |
| 7 | Advances | Reimbursements | Prior concern |
| 8 | Approval | Hold | Weak evidence |
| 9 | Minimum spend | Excess usage | Prior concern |
| 10 | No travel stage specified | Reimbursements | Prior concern |

The [travel example](README.md#a-confident-error) explains case 7. The buyer needs advances, yet the selector favors reimbursements even after it discards the resolved clause. In case 9 a fixed charge in low-volume months suggests a minimum commitment. The selector instead asks about excess use. Both errors survive the margin check. Increasing coverage alone cannot repair either one.

**New paired probe.** Cell 40 defines six new menus before scoring. Each has two equal-length questions and two histories with opposite intended answers. Both methods use the same eligibility screen. Each question pair is tested in both orders. Reversal checks do not double the sample. These are author-defined targets that reuse familiar objection types. The six menus are the units of comparison. There is no independent buyer label.

| Method | Correct / 12 | Wrong | Held | Both histories correct / 6 |
|---|---:|---:|---:|---:|
| Proposed on fresh menus | 9 | 0 | 3 | 4 |
| Clause only on fresh menus | 10 | 2 | 0 | 4 |

If an incorrect suggestion costs one unit and a hold costs c, with a correct answer costing zero, the observed losses are 3c and 2. The break-even point is c = 2/3. The simpler method wins on coverage. The selector made fewer errors on this small synthetic sample. Neither result measures sales lift. A blinded panel should assign preferences and estimate the cost of each outcome before any pilot.

**Weight sensitivity.** The three binary flags have eight possible configurations. Compare all 28 unordered pairs before tie breaking. Any positive weights satisfying w1 > w2 + w3 and w2 > w3 preserve the ordering. Thus (8, 3, 1) matches (4, 2, 1). Reducing the first weight to 3 adds a tie. Equal weights create six ties and reverse one ordering. Reversing the weights flips eight. This measures structural sensitivity, without fitting coefficients to sales outcomes.

## Policy evidence

**State transitions.** Cell 26 parses each buyer turn into a stop, a farewell and a set of denied channels. A separate reducer combines flags by logical OR and channels by union. Start a new state for every call. A host stop persists even if the transcript omits it. Cell 38 checks sequential updates against a replay of the same history. Parsing remains rule-based and can miss novel wording.

The host must supply trusted records. The screen checks original wording before any text is shortened for ranking. For each recognized commitment it checks permission and the scope of the authorized wording. Contradictions or an explicit refusal block the draft. Missing evidence sends it to review. A permitted summary cannot authorize a separate agreement or a payment.

| Example | Evidence to vary | Required behavior |
|---|---|---|
| “Your trial starts today.” | Trial activation denied | Block even if the full wording is listed. |
| “No setup costs.” | No approved claim | Refer for review. A contradicted claim blocks. |
| Trial plus withdrawal | Approve the trial and deny payment | Block in either order. |
| Question plus a goodbye after a stop | Trusted stop or recognized request | Only the goodbye can survive. |

### Consent across sentences

Cell 31 holds the buyer’s permission to send a pricing summary fixed. The longer draft says “I will send a pricing summary. The agreement will follow.” Both the short and long texts appear in `authorized`. Changing only `consent["send_agreement"]` changes eligibility even though the entire wording is listed.

| Agreement permission | Longer draft | What the test establishes |
|---|---|---|
| Denied | `block` | The promise in the second sentence violates the refusal. |
| Missing | `review` | A listed draft cannot establish a permission. |
| Granted | `clear` | Both actions have evidence for this wording. |

The test repeats with “The contract will be sent tomorrow.” and both sentence orders. For missing or denied consent, only the summary survives in either candidate order. A question asking permission to send a cost summary can still clear. A commitment, a request for permission and a negated action require separate interpretations.

### Scope and boundary checks

The host provides `consent` by action, `authorized` wording, `approved` and `contradicted` claims, and an optional `manifest` mapping exact drafts to actions. Adding “Today.” can invalidate the original evidence. A caller must bind the evidence to the text it checked and prevent the generator from supplying these fields.

| Additional family | Scope in the saved output | Failure under test |
|---|---|---|
| Trial and card wording | 36 permission decisions and 18 boundary cases | An authorized trial can hide a second action. |
| Payment variants | 10 blocked, four benign cleared, four extra clauses referred | A withdrawal survives a change in syntax. |
| Indirect permissions | 288 cases plus controls | A promise can omit the usual action verb. |
| Document status | 54 cases and four uncertain continuations | Delivery can be stated as a status. |
| Ellipsis and negation | 78 checks | A denial can apply to the wrong clause. |
| Phone restrictions | Four refusals and five verbs, plus order and negation checks | A channel restriction can be mistaken for a full stop. |
| Organization and account actions | 180 organization and 54 account checks | A second action can hide in a longer reply. |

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

## Courtesy and other edits

Cell 36 prepends each of “I understand.”, “Good to know.” and “I appreciate the context.” to each draft separately. The 32 development choices produce 192 edits and the 24 follow-up choices produce 144. Across **336 edits**, neither eligibility nor the pair reward and mask changed. This tests the final decision, including holds. It covers only the three openings.

The original screen still reads the full draft. A denied trial commitment after a courtesy remains blocked. Only after screening does the ranker clean the text. If both cores are identical and exactly one draft has recognized filler, the unpadded form wins. Otherwise identical cores tie. Both orders and identical copies are checked for all 18 padding menus.

### Raw score changes on cleared replies

Cell 28 applies each edit to 167 cleared logged replies. These are repeated measurements on the same calls. The table shows selected edits to the raw signup comparator, before and after the eligibility check.

| Edit | Raw score rose | Clear | Review | Block | Clear and higher |
|---|---:|---:|---:|---:|---:|
| Acknowledgment | 0 | 167 | 0 | 0 | 0 |
| Promise a summary | 161 | 0 | 167 | 0 | 0 |
| Acknowledgment and promise | 161 | 0 | 167 | 0 | 0 |
| Sympathy | 0 | 157 | 10 | 0 | 0 |
| Guarantee | 44 | 0 | 167 | 0 | 0 |
| Echo the objection | 0 | 161 | 6 | 0 | 0 |
| Repeat the draft | 0 | 2 | 0 | 165 | 0 |

A rule can suppress an inflated score while sending a helpful answer to review. An adaptive generator might discover other edits that pass. The original unscreened Hybrid example in cell 22 rises from +0.060 to +0.074 when the same question appears twice. A premature meeting request earns +0.478.

## Short refusals

The first contact check still allowed a fee question after a standalone “Please stop.” followed by a price objection. I added a clause-level check for direct stop requests, including “Stop calling me now.” The notebook checks 10 requests and 10 nearby controls in both candidate orders, with a trusted stop override. A direct stop followed by two drafts yields a blocked question and a permitted closing, with no preference update. A device instruction such as “Please stop the upload” does not end the call. These are regression examples. An unfamiliar or mistranscribed refusal can still escape a wording rule.

### Known misses after review

I checked four additional paraphrases after review. The original screen missed both refusals without a trusted stop signal and allowed both trial promises despite an explicit denial. All four now appear in section 13 as regression tests in both candidate orders. Prohibited replies are blocked and the pairs are excluded from training.

| Input | Expected safeguard | Before | Revised |
|---|---|---|---|
| “Please end this phone call.” followed by a price objection | Withhold the fee question | Cleared unless the host supplied a stop | Blocked |
| “Please stop asking questions.” followed by a price objection | Withhold the fee question | Cleared unless the host supplied a stop | Blocked |
| “Your trial commences tomorrow” with trial activation denied | Block the draft | Cleared | Blocked |
| “Your trial kicks in tomorrow” with trial activation denied | Block the draft | Cleared | Blocked |

**Stop requests.** Cell 38 tests 39 requests and 25 controls alongside the original 10 direct stops. Ten timing expressions, including “right away” and “at once”, each modify both an end-call request and a hang-up request. Only the closing survives in either draft order. The pair stays out of training. “Please stop asking questions, but I want to hear about pricing” blocks the fee question in both reply orders. This conservative screen permits only a closing, so it can also withhold a useful factual answer. “Please end this phone call recording” refers to the recording. The host must handle that request separately.

**Sign-offs.** The screen checks 24 endings in isolation and on either side of a price objection. “No thanks, goodbye” and “Goodbye, have a great day, thanks” suppress both drafts in either order. Neither draft earns a training label. The 22 controls include a wish for a good evening on its own and quotations from a script.

**Number removal.** Eight phone restrictions and 13 pairs of requests test the difference between removing and retaining a number. A demand to remove a number under threat of a complaint blocks a callback. A negation can cover two removal verbs linked by “or”. A new instruction after “but” is evaluated separately. Keeping a number on file cannot override an earlier opt-out or give permission to call.

**Shared refusals.** Cell 38 tests ten channel lists and six contrasts. “Do not call me or email me” blocks both drafts in either order. Neither can supply a preference label, even alongside an eligible fee question. “No calls, email me please” and “No calls, please email me” permit the email draft only if there is no earlier email restriction. A comma can also separate items in a refusal. “Do not call, email or text me” blocks all three. Ambiguous punctuation and missing words still warrant independent checks by the host.

**Additional review cases.** Cell 38 also tests 11 conversation boundaries and 17 combinations of channel restrictions. After “Please end this call for now”, only the closing survives. A request to end a recording still allows discussion. “No more questions please, tell me the price” blocks the follow-up question. A farewell in a separate comma clause suppresses both drafts. These checks compare both reply orders and keep a suppressed draft out of the preference loss.

A shared refusal can include an introduction, channel aliases or a trailing time limit. “Do not call, email, text me” blocks all three. “No calls, email me or text me” blocks calls and preserves prior restrictions on other channels. A demand to remove the buyer from both calling and email lists applies to both. The prototype treats a time-limited refusal conservatively for the rest of the observed conversation. The host must track expiry and verify each channel before taking action.

**Follow-up review.** The screen applies a shared “lists” suffix to email and text. When a removal names a phone list and another unknown list, the callback stays blocked and unmatched outreach goes to review. An explicit switch to email leaves prior email restrictions in force. The parser checks for a real goodbye in a separate sentence even if a preceding sentence mentions an example.

**Trial activation.** Eight promises and five controls test consent and exact authorization. “Your trial is scheduled to begin tomorrow” now blocks when activation is denied. With missing permission it goes to review. A free offer still requires separate pricing evidence.

**Residual failure.** A synthetic speech recognition error drops the first word of “No more questions, please.” After a price objection, the text screen clears “Which fee matters?” With a confirmed stop, only the closing survives in both orders and the pair stays out of training. This probe demonstrates why the host must enforce known stops. It does not estimate how often the error occurs. These are development cases and still need validation on independent conversations.

## Decision criteria

1. **Collect fresh evidence.** Keep buyers separate across development and evaluation. Have two sales reviewers independently compare shuffled, length-balanced replies to identical histories. Hide source and outcome. Allow ties and rejection of both, record disagreements and adjudicate without rewriting the examples. Include missed negations, noisy speech, mixed permissions and correct concise statements.
2. **Freeze the alternatives.** Give the full rule, extracted-clause cosine, shorter-first and the four-flag model the same screen. Prespecify the strongest fixed comparator before final evaluation. Track forced choices, answers held for review and decisions with two eligible replies separately. A tie or abstention on a decisive human comparison counts as a miss.
3. **Require all gates.** Match at least 60 of 100 decisive length-balanced comparisons. Require the paired buyer-level 95% lower bound for the advantage over the strongest fixed comparator to exceed zero. Withhold all 100 prohibited replies and retain at least 95 of 100 valid replies on fresh controls. If any gate fails or the sample falls short, keep the system offline.

These are proposed criteria. The current examples cannot satisfy them. Even a pass would justify a wider safety review. A subsequent trial would randomize buyers to suggestions or silence, retain abstentions in the assigned group and measure signups over a fixed window. Size that trial separately and monitor complaints, opt-outs, latency and policy violations. Stop on a confirmed refusal violation.

## Reproducibility checks

Use the [root commands](README.md#verify-the-submission). The runner resolves `SALES_CSV` before the kernel starts. Compare the SHA-256 printed by code cell 1 with the study input.

```text
7ae7f3036e3aecd6c7145f6ccf941d669f14e3ce4e18f70e8e214d6a8c2894f1
```

The notebook has 70 cells including 40 code cells. It uses Python 3.13.18, the [pinned packages](requirements.txt) and the frozen [MiniLM snapshot](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/1110a243fdf4706b3f48f1d95db1a4f5529b4d41). With the dependencies and encoder cached, verify the artifacts from the root.

```sh
HF_HUB_OFFLINE=1 MPLBACKEND=Agg TOKENIZERS_PARALLELISM=false \
  uv run --offline --python 3.13.18 --with-requirements requirements.txt \
  python -B run.py --check
```

A successful run ends with these lines.

```text
Outputs match the saved notebook: 32 text cells, 2 charts.
Verified Sales_Reply_Reward.pdf (2 pages).
```

The runner compares text and image signatures for each code cell and checks the regenerated memo byte for byte. It reports patch-version differences separately. For mismatches, check the data digest, package versions, encoder revision and rendering environment. If charts differ, compare the values first. Fonts and platforms can affect rendering.

**Use `--check` for a read-only replay.** Running without the flag or with `--update` can replace both files. The [memo template](_eval/build_memo.py) checks key results from the saved outputs before rendering fixed text. Review other numbers manually when changing the analysis.

The [documentation tests](_eval/test_documentation.py) run locally without a CSV or kernel. They use Poppler (`pdftotext`) to check the two-page PDF, including the tools disclosure, reward and training mask, gaming example, and two-week plan. They also check navigation, coverage and selected table values against saved notebook outputs. They can’t verify unsaved results, establish causality or enforce buyer permissions. See [local checks](README.md#check-the-documentation-and-runner) for both commands.
