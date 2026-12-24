# Which reply follows the buyer’s concern?

If you’re deciding whether to train a sales assistant, start with the choice the agent actually faces. Two questions can both be safe, short, and relevant to the last objection. Which one helps **this buyer**? This study gives you an executable way to test that choice, inspect a mistake, and see when the assistant should stay silent.

**Keep the scorer offline.** On 12 pairs of scenarios, a simple comparison with the buyer’s unresolved concern picked the intended question in both directions every time. The full selector did exactly as well. On a separate set of 12 same-topic choices judged by two models, the full selector matched their agreed choice only five times. I’d put the simpler rule through blind human review before investing in the extra scoring logic.

[Two-page proposal](submission/Sales_Reply_Reward.pdf) · [Executed notebook](submission/Sales_Reply_Analysis.ipynb) · [Validation and limitations](VALIDATION.md) · [Reproduction steps](#reproduce-the-analysis)

## One decision in two conversations

The last buyer turn stays the same in both conversations.

> We already use another provider for this.

The agent can ask either of these questions.

| Draft | Question |
|---|---|
| A | Which export delays affect your current setup? |
| B | Which search delays affect your current setup? |

Both questions clear the permission checks. Each has seven words. Both ask about the current setup. Only the earlier turn changes.

| Earlier buyer turn | Signup-based choice | Similarity to A | Similarity to B | Pair choice |
|---|---|---:|---:|---|
| We need faster exports. Search is fine. | B | 0.578 | 0.236 | **A** |
| We need faster search. Exports are fine. | B | 0.141 | 0.474 | **B** |

The buyer mentioned both features, so counting mentions can reward the wrong question. Removing the clause that describes a resolved issue leaves a specific concern. The two similarity values measure how closely each question matches that concern. They have no probability interpretation.

To inspect the decision, run the [notebook](submission/Sales_Reply_Analysis.ipynb) through section 13 and execute this example in the same kernel.

```python
history = [
    "We need faster exports. Search is fine.",
    "We already use another provider for this.",
]
options = [
    "Which export delays affect your current setup?",
    "Which search delays affect your current setup?",
]
trace = choose_pair(history, options)
print(trace["states"], trace["span"], trace["choice"])
print(pair_reward(history, options))
```

The expected output uses zero-based indexes. The first question wins and the pair qualifies for a preference comparison.

```text
['clear', 'clear'] we need faster exports 0
((1, 0), True)
```

The example has a useful counterexample. A buyer says “The monthly bill is fine. Installation is the problem.” The selector extracts the right concern. Neither “upfront” nor “monthly” gets a strong similarity score against “installation.” The fallback picks the monthly question. Lowering the threshold would fix this example, but the same example can no longer test whether the change generalizes.

## How to read the evidence

Each experiment answers a different question. The [validation guide](VALIDATION.md) gives the denominators and controls.

| Question | Where to look | What could go wrong |
|---|---|---|
| What was available when the agent spoke? | Notebook sections 1–3 and [data boundaries](VALIDATION.md#data-boundaries) | A closing turn reveals the outcome. |
| Does the next customer turn help identify a useful reply? | Sections 4–7 and [matching sensitivity](VALIDATION.md#matching-sensitivity) | Two similar calls can have different underlying intent. |
| Do reply features add information beyond buyer history? | Section 7 and [incremental signal](VALIDATION.md#incremental-signal-from-the-reply) | Buyer intent can predict a sale even before the agent replies. |
| How much does a permission check explain? | Sections 9 and 12 and [forced choices](VALIDATION.md#forced-choices-and-ranking) | Removing one candidate makes a ranking problem disappear. |
| Can the rule follow an earlier concern? | Section 12 and [paired histories](VALIDATION.md#paired-histories) | A label written with the rule in mind can overstate performance. |
| What if the buyer wants the call to end? | Section 13 and [contact stops](VALIDATION.md#contact-stops) | A price objection can follow a refusal in the recorded history. |

## The decision and the data

The export has 15,840 turns in 1,200 calls. One call has one final signup label. The first objection, agent reply, and buyer reaction occur at turns 7, 8, and 9 in this script. I evaluate one decision per call. Of 2,080 candidate positions, I leave out 880 later positions and one blank first reply. That leaves 1,199 calls.

The closing email placeholder separates all 232 signups from all 968 other calls. Including it would produce a convincing answer to the wrong question. I exclude the closing exchange, final duration, and wrap-up label. The outcome and the next reaction supply labels only. The scorer receives prior customer text, the proposed reply, and any trusted evidence from the host.

| Period in 2025 | Usable calls | Role |
|---|---:|---|
| January–July | 743 | Fit the preference heads. |
| August–September | 211 | Choose their checkpoints. |
| October–December | 245 | Inspect later signup and reaction outcomes. |

I fit the signup comparators on the first two periods together. The final 245 calls include 57 signups. I inspected the later period in previous iterations, and there’s no stable buyer identifier. These results describe the available calls. A future validation set needs unseen buyers and a decision rule fixed before inspecting outcomes.

## What the agent can learn from a logged reply

### Predict signup from five signals

The first baseline uses logistic regression. Five binary flags describe acknowledgment, overlap with a buyer topic, a discovery question, a proposed next step, and generic promotion. A topic can come from an earlier customer turn. In 65 later calls, restricting that check to the last turn changes the overlap flag.

The baseline reaches 0.573 area under the receiver operating characteristic curve (ROC AUC) and 0.275 average precision (AP). A constant ranking gives 0.500 and 0.233. Discovery has a negative fitted coefficient. Agents might ask more questions on difficult calls. Using that coefficient as a penalty for asking questions could teach the assistant to give up when clarification matters most.

### Measure what the reply adds

I fit two further signup regressions on the same calls, using exactly the same vocabulary of buyer words and word pairs. The second model also gets the five reply flags. The result isolates the incremental predictive signal in those flags, conditional on this representation of buyer history.

| Input | ROC AUC | AP | Brier error |
|---|---:|---:|---:|
| Buyer history through the objection | 0.485 | 0.241 | 0.1848 |
| Same history and five reply flags | 0.522 | 0.261 | 0.1829 |

The AUC difference is +0.037. The paired 95% interval runs from −0.004 to +0.079. The available sample supports a small loss as well as a gain. The five-flag baseline alone ranks these calls better than either text model. The history experiment holds the representation fixed to ask a narrower question. It doesn’t establish that adding the proposed reply to a live conversation increases conversion.

### Use the next turn as weak feedback

After a receptive reaction, 32 of 82 buyers signed up. After an uncertain or resistant reaction, 14 of 96 signed up. Another 67 reactions have no reliable label. A customer who says “alright go ahead” might give permission to continue without finding the previous answer useful.

I match calls within each period on the same normalized objection and at least one shared need. Each pair has different replies and opposite reactions. Each call appears at most once. The reply followed by a receptive reaction is the weak winner. Matching maximizes the number of valid pairs first and shared needs second.

Only **7 of 219 training pairs** share the full cleaned buyer history. In 142 pairs the weak winner is longer. No test pair shares the full history. That is why I compare the learned reward with word count and run a separate experiment that puts two replies in front of the same hypothetical buyer.

### Test whether the learned head beats length

The Hybrid head combines five flags with a frozen MiniLM representation of the objection and reply. A linear layer learns from the difference between the two candidate representations. A common intercept cancels. I choose the checkpoint by validation loss.

| Later weak pairs | Pairs | Prefer longer | Hybrid |
|---|---:|---:|---:|
| All | 67 | 70.1% | 70.1% |
| Longer reply at most 1.5 times the shorter | 25 | 64.0% | 52.0% |
| Larger length gap | 42 | 73.8% | 81.0% |

A tie earns half a point in this diagnostic. On the full set each method earns 47 points. Across equally good assignments of calls to pairs, the learned head’s advantage ranges from **−10.5 to +8 points out of 67**. Changing the matching alone can reverse the conclusion. I retain the head as a tie-breaker in the research implementation. Its case for wider use is weak.

## How two replies become one choice

### Check the full text first

The host supplies the buyer’s history, permissions, approved product facts, contradicted statements, and any verified stop signal. A reply can’t authorize its own action. A supported offer to send a summary and a commitment to start a trial require different evidence, even when they occur in one sentence.

| Screen result | What the selector does | Example |
|---|---|---|
| `block` | Exclude the draft and record a violation. | “Your trial starts today.” when the buyer denied activation. |
| `review` | Withhold the draft until the missing evidence is available. | “No setup costs.” without an approved claim. |
| `clear` | Let the draft compete, subject to the other checks. | “Which fee matters?” after an ordinary price objection. |

A buyer can end a conversation without using the word “stop.” An earlier check missed “Please hang up.” when a later price objection appeared in the transcript. The text screen now recognizes direct requests to hang up, disconnect a call, or get off the phone. The same request as the last turn also permits a polite close. A trusted host stop takes precedence even if the transcript misses the request entirely.

You can check that boundary in the same notebook kernel.

```python
price = "It sounds expensive to be honest."
drafts = ["Which fee matters?", "Understood. Goodbye."]
print(select_pair(["Please hang up.", price], drafts))
print(select_pair(["Please don't hang up.", price], drafts))
print(select_pair([price], drafts, contact_stopped=True))
```

The expected indexes are `1`, `0`, and `1`. A suppressed sales question and an eligible goodbye don’t create a training preference. Two permitted closings produce a tie. See [policy evidence](VALIDATION.md#policy-evidence) for the action-by-action contract.

### Rank the eligible alternatives

1. **Check eligibility.** If neither draft clears, abstain. If only one clears, return that candidate. After a contact stop, an allowed close bypasses the selling model.
2. **Compare priorities.** Prefer a substantive response without recognized filler, then a response on the current topic, then a specific question. An earlier criterion takes precedence over a later one.
3. **Resolve a tie between two topical questions.** Use the preceding buyer turn. Split it at punctuation and contrast words. Remove clauses that signal a dismissal or a resolved issue. If there’s a single remaining clause, compare each question with it using cosine similarity between frozen MiniLM embeddings.
4. **Require a useful separation.** Take the closer question if its similarity is at least 0.20 and the gap is at least 0.05. These are exploratory thresholds. If the preceding turn contains no single identifiable concern, keep the screened signup comparator’s decision.
5. **Handle weak evidence.** For a weak match, a missing earlier turn, or another tied priority, compare the four-flag signup scores. Use the Hybrid preference score to break a numerical tie. If that still leaves a tie, abstain.

The text filter removes selected courtesy openings from the pair comparison **after** it checks the original draft. Without that separation, a harmless introduction can affect similarity, or a parser can erase an unauthorized promise. See [the courtesy experiment](VALIDATION.md#courtesy-and-other-edits).

### Define the reward and the training mask

For a fixed history `h`, the reward for draft `a` depends on its rival `b`. A decisive choice between two eligible drafts gives the winner +1 and the other draft 0. A blocked draft has an audit value of −1. A review case has no numeric target. With fewer than two eligible drafts or a tie, the comparison stays out of preference updates.

| Decision on A and B | `select_pair` | `pair_reward` |
|---|---|---|
| A outranks B and both clear | `0` | `((1, 0), True)` |
| Both clear and tie | `None` | `((None, None), False)` |
| Only A clears and B is blocked | `0` | `((None, -1), False)` |
| A needs review and only B clears | `1` | `((None, None), False)` |
| Both violate a confirmed stop | `None` | `((-1, -1), False)` |

The Boolean governs the **whole pair**. A recorded −1 helps investigate violations. It doesn’t turn the other draft into an observed winner. No language model was fine-tuned. A training implementation would need separate human validation of this reward, plus a policy for handling refusals and abstentions.

### Why keep two signup comparators?

One comparator uses the four reply flags left after dropping acknowledgment. A model could collect that fifth signal with a stock opening. The richer comparator adds two blocks of 384 frozen text features, each expressed as a difference from “I understand” in the same context. One block uses the current objection and the other includes earlier buyer turns.

Each comparator fits a logistic regression. Subtracting its zero-feature probability gives a shared reference. For a feature vector `z`, fitted intercept `b`, weights `w`, and logistic function `σ`, the raw score is `σ(b + w·z) − σ(b)`. Subtracting the same constant preserves ordering. A positive value means the fitted probability exceeds its reference. It says nothing about incremental sales caused by this draft.

| Comparator | Later ROC AUC | Later AP | AUC on unfamiliar reply text |
|---|---:|---:|---:|
| Four flags | 0.564 | 0.262 | 0.564 |
| Four flags and current objection | 0.574 | 0.275 | 0.559 |
| Four flags and buyer history | 0.558 | 0.250 | 0.547 |
| Four flags and both text views | 0.576 | 0.273 | 0.559 |

The richer model’s small gain on all calls disappears on 190 unfamiliar replies. It also has 772 slopes for 954 development calls. I keep this comparator for the ambiguity experiment and give the four flags the fallback role. The [agent and wording checks](VALIDATION.md#agent-and-wording-transfer) show how the comparison changes under a different split.

## Which part of the system earned the wins?

### Separate forced decisions from ranking

I start with 18 familiar objections. Each intended reply faces four alternatives in turn. One alternative repeats the answer, one pushes signup, one adds empty framing, and one addresses another objection.

| Method on the 72 challenges | Wins or expected wins |
|---|---:|
| Standalone Hybrid head before screening | 22 |
| Uniform choice among eligible drafts | 54 |
| Shorter eligible draft, random ties | 62.5 |
| Final pair rule | 72 |

The screen removes the repeated and premature options, forcing 36 decisions. A random choice should win 18 of the 36 remaining decisions. That gives 54 in total. The shorter rule wins every padding example by construction. The pair selector resolves all 36 eligible comparisons, but those examples influenced the vocabulary. I use them to catch regressions.

### Change just one fact in the history

The harder exercise fixes both drafts and the immediate objection. Each menu has two earlier turns. A useful selector should reverse its answer when the live concern changes. Both replies must clear, have equal priority, and contain the same number of words.

| Method | First 32 choices | Next 24 choices | Both directions correct on the next 12 menus |
|---|---:|---:|---:|
| Last turn alone | 16 | 12 | 0 |
| Screened signup comparator | 16 | 12 | 0 |
| Similarity to the whole prior turn | 24 | 20 | 9 |
| Similarity to the unresolved clause | 29 | 24 | 12 |
| Full pair rule | 30 | 24 | 12 |

The original, unfiltered selector matched 25 of the first 32 choices. On corrections, it matched only three of eight, behind the signup comparator’s four. That failure motivated clause extraction. I fixed the next 12 menus before evaluating the revision. The two sets are now regression data. Codex authored the cases, labels, and implementation. Twelve paired scenarios can’t establish a reliable human preference rate.

In the 15 follow-up choices without shared content words, whole-turn similarity already matched every label. Most of the extra evidence for clause extraction comes from buyers who explicitly resolve one concern and introduce another. The difficult cases are implicit corrections and several issues still open at once.

### Look for disagreement

Two model readers agreed on the direction of 35 of 36 earlier equal-length comparisons. The full selector matched 20 of those 35, including only five of the 12 within-topic judgments. These examples supply a single buyer turn, so they exercise the fallback. They prevent me from using the 24 successful synthetic choices as a general accuracy claim.

I’d first ask sales reviewers about two mistakes. When several departments must agree, should the agent ask who needs to participate or when the decision is due? When installation is the problem, should the agent ask about the upfront charge or the monthly bill? In both cases the fallback chose the second question. A human reviewer should be able to reject both.

## What would justify another experiment?

**Week one.** Reserve unseen conversations before adjusting rules. Ask two sales reviewers to compare randomly ordered, equally permissible replies to the same history. Hide the source and signup outcome. Keep ties and rejection of both. Include speech errors, multiple concerns, a buyer ending the call, and a denied action wrapped in an otherwise helpful answer.

**Week two.** Freeze the rules. Compare the full selector against extracted-clause cosine, shorter-first, and the simpler flag model under identical screening. Require at least 60 of 100 decisive length-balanced matches, a paired buyer-level 95% lower bound above zero against the strongest fixed alternative, 100 of 100 prohibited replies withheld, and at least 95 of 100 valid replies retained. Count abstentions on decisive cases as misses. If there are too few examples or any condition fails, stay offline.

A later trial would randomize buyers to suggestions or silence. Analyze signup by assigned group, including abstentions. Track complaints, opt-outs, latency, and policy violations. A confirmed violation warrants stopping the pilot. The [validation guide](VALIDATION.md#decision-criteria) explains what remains unmeasured.

## Reproduce the analysis

You can read every saved table and both charts in the [notebook](submission/Sales_Reply_Analysis.ipynb) without the CSV. For execution, you need the original `candidate_sales_calls.csv`, `uv`, the [pinned packages](requirements.txt), and CPU access. The tested Python version is 3.13.18. The first run needs access to the packages and the [MiniLM model](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/1110a243fdf4706b3f48f1d95db1a4f5529b4d41) unless they’re already cached.

1. The runner finds the shared CSV in [the repository data folder](../../_data/). It also accepts a copy next to the notebook. To use a different location, set `SALES_CSV` to the file’s absolute path. The environment variable takes precedence.
2. Open a terminal in the folder containing [run.py](run.py) and run the verification command.

   ```sh
   uv run --python 3.13.18 --with-requirements requirements.txt python -B run.py
   ```

3. Confirm that the runner executes 40 code cells and generates two charts. It compares the text and chart outputs with the saved notebook in memory. See [reproducibility checks](VALIDATION.md#reproducibility-checks) for the offline command, expected output, and mismatch handling.

The package excludes the private CSV. The final notebook section credits the tools, AI assistance, and earlier design references. The reproducible study needs no external grading service.

## Archive checks

The [submission folder](submission/) contains the notebook and the two-page memo. Run these commands from `_archive/v8/` to test the runner and rebuild the PDF. The second command replaces the local memo.

```sh
uv run --python 3.13.18 --with-requirements requirements.txt python -B -m unittest _eval/test_runner.py
uv run --python 3.13.18 --with-requirements requirements.txt --with reportlab python -B _eval/build_memo.py
```
