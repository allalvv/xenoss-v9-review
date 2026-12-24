# When should the agent ask another question?

**Keep the scorer offline.** If you’re evaluating a reward for a sales assistant, try the [two conversations](#one-decision-in-two-conversations) before looking at signup accuracy. The selector follows the buyer from exports to search. With indirect wording, it recommends reimbursement to a buyer who needs money before a trip. It gets only **1 of 8** decisive cases right, misses two and withholds five. I would test simpler rules with sales reviewers before fine-tuning a language model.

[Two-page reward design](submission/Sales_Reply_Reward.pdf) · [Executed notebook](submission/Sales_Reply_Analysis.ipynb) · [Validation and limitations](VALIDATION.md) · [Run the study](#reproduce-the-analysis)

This is the V9 offline study. You can inspect the saved results without executing code. The notebook’s final section describes the tools and AI assistance. No language model was fine-tuned, and no buyer saw the experimental choices.

**Contents**

- [One decision in two conversations](#one-decision-in-two-conversations)
  - [A confident error](#a-confident-error)
- [How to read the evidence](#how-to-read-the-evidence)
- [The decision and the data](#the-decision-and-the-data)
- [What the agent can learn from a logged reply](#what-the-agent-can-learn-from-a-logged-reply)
  - [Predict signup from five signals](#predict-signup-from-five-signals)
  - [Measure what the reply adds](#measure-what-the-reply-adds)
  - [Use the next turn as weak feedback](#use-the-next-turn-as-weak-feedback)
  - [Test whether the learned head beats length](#test-whether-the-learned-head-beats-length)
  - [Compare methods on the same calls](#compare-methods-on-the-same-calls)
- [How two replies become one choice](#how-two-replies-become-one-choice)
  - [Check the full text first](#check-the-full-text-first)
  - [Rank the eligible alternatives](#rank-the-eligible-alternatives)
  - [Define the reward and the training mask](#define-the-reward-and-the-training-mask)
  - [Signup comparators and the fixed reference](#signup-comparators-and-the-fixed-reference)
- [Which part of the system earned the wins?](#which-part-of-the-system-earned-the-wins)
  - [Separate forced decisions from ranking](#separate-forced-decisions-from-ranking)
  - [Change just one fact in the history](#change-just-one-fact-in-the-history)
  - [Reused preferences and indirect wording](#reused-preferences-and-indirect-wording)
- [What would justify another experiment?](#what-would-justify-another-experiment)
  - [Practice review](#practice-review)
- [Tools & AI Assistance](#tools--ai-assistance)
- [Reproduce the analysis](#reproduce-the-analysis)
  - [Verify the submission](#verify-the-submission)
  - [Refresh the notebook and PDF](#refresh-the-notebook-and-pdf)
  - [Check the documentation and runner](#check-the-documentation-and-runner)
  - [Check a promotion before pushing](#check-a-promotion-before-pushing)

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
| We need faster exports. Search is fine. | B | 0.573 | 0.228 | **A** |
| We need faster search. Exports are fine. | B | 0.135 | 0.476 | **B** |

The buyer mentioned both features, so counting mentions can reward the wrong question. Removing the clause that describes a resolved issue leaves a specific concern. The two similarity values, rounded to three decimals, measure how closely each question matches that concern. They have no probability interpretation.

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

### A confident error

Keep the same last turn. The buyer says “We need to give field staff their travel money before they leave. Paying them back afterwards works fine.” The two drafts ask how the current system handles reimbursements or advances. Both clear. The rule extracts the first sentence correctly, yet similarity favors reimbursements (0.231) over advances (−0.032). Even a wide margin can select the resolved issue. See [all ten challenge cases](VALIDATION.md#indirect-wording).

## How to read the evidence

Use this index to find a claim in the [notebook](submission/Sales_Reply_Analysis.ipynb). The numbers refer to section headings. Code cells count only executable cells from the top. Start with sections 12–15 to inspect the proposed selector and its failure cases. Sections 1–11 explain the alternatives.

| Question | Notebook location | Check |
|---|---|---|
| Which turns and labels enter the study? | Sections 1–3, code cells 1–6 | [Leakage and exclusions](VALIDATION.md#data-boundaries) |
| What does the learned score optimize? | Sections 4–6, cells 7–15 | [Weak labels and calibration](VALIDATION.md#preference-heads-and-calibration) |
| Can it rank signup or transfer across agents? | Section 7, cells 16–21 | [Transfer tests](VALIDATION.md#agent-and-wording-transfer) |
| How can a bad draft get a high score? | Section 8, cells 22–24 | [Repetition and pressure](VALIDATION.md#forced-choices-and-ranking) |
| Which drafts survive? | Section 9, cells 25–31 | [Consent and evidence](VALIDATION.md#policy-evidence) |
| Does the choice follow the last objection? | Sections 10–11, cells 32–33 | [Objection swaps and reused labels](VALIDATION.md#objection-swaps-and-reused-labels) |
| Does earlier context change a decision? | Section 12, cells 34–36 | [Two histories per menu](VALIDATION.md#paired-histories) |
| What if the buyer ends the call? | Section 13, cells 37–38 | [Refusals](VALIDATION.md#contact-stops) |
| What do reply flags add to buyer text? | Section 14, cell 39 | [Paired uncertainty](VALIDATION.md#incremental-signal-from-the-reply) |
| What fails on indirect speech? | Section 15, cell 40 | [Unseen formulations](VALIDATION.md#indirect-wording) |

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

The logged data support two kinds of supervision. Signup gives one label per call. The next buyer turn gives a noisier but more immediate signal. I evaluate both against simple controls.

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

For a feature vector $h$ and a shared weight vector $w$, the score is $s(x,a)=w^\top h(x,a)$. The Bradley–Terry model gives the left reply probability $\sigma(s_L-s_R)$ of winning under the weak labels. The training loss averages binary cross-entropy over randomly oriented pairs and adds $0.001\lVert w\rVert_2^2$. The encoder stays frozen.

| Later weak pairs | Pairs | Prefer longer | Hybrid |
|---|---:|---:|---:|
| All | 67 | 70.1% | 70.1% |
| Longer reply at most 1.5 times the shorter | 25 | 64.0% | 52.0% |
| Larger length gap | 42 | 73.8% | 81.0% |

A tie earns half a point in this diagnostic. On the full set each method earns 47 points. Across equally good assignments of calls to pairs, the learned head’s advantage ranges from **−10.5 to +8 points out of 67**. Changing the matching alone can reverse the conclusion. V9 leaves the learned head out of the final decision. A tie can remain unresolved.

### Compare methods on the same calls

The reaction baseline subtracts the probability of a receptive response predicted from history alone from the estimate using history and reply flags. The learned head can also score a reply against a fixed reference. Both are available before the next turn. The actual reaction arrives later.

| Method | Signup ROC AUC / 245 calls | AP | Agreement / 67 reaction pairs |
|---|---:|---:|---:|
| Longer reply | 0.550 | 0.260 | 70.1% |
| Five-flag logistic regression | 0.573 | 0.275 | 51.5% |
| Reaction difference | 0.575 | 0.290 | 62.7% |
| Hybrid preference head | 0.548 | 0.250 | 70.1% |

Only 27 matched pairs have exactly one signup. The Hybrid head identifies 15 of those calls, length identifies 14, and the later observed reaction identifies 22. Using the last number as an online benchmark would give one method access to the future. See [what changes with matching](VALIDATION.md#matching-sensitivity).

## How two replies become one choice

The final selector takes exactly two draft strings and a nonempty sequence of observed buyer turns. It returns an index or withholds a suggestion. The audit trace explains which check decided the result.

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

The expected indexes are `1`, `0`, and `1`. A suppressed sales question and an eligible goodbye don’t create a training preference. Two permitted closings produce a tie. See [policy evidence](VALIDATION.md#policy-evidence) and the [two-sentence agreement test](VALIDATION.md#consent-across-sentences) for the action-by-action contract.

An explicit sign-off such as “I am ending this call now” suppresses all suggestions. A request to stop asking questions permits only a closing. A restriction on future calls blocks a callback even if the buyer later asks about price. The [post-review replay](VALIDATION.md#known-misses-after-review) identified four misses, including a denied trial described as “kicks in tomorrow.” They now have regression tests. The host must still enforce permissions independently.

### Rank the eligible alternatives

1. **Screen the original words.** Keep zero or one eligible draft without inventing a preference. If two closings are permitted after a stop, return no preference.
2. **Compare cleaned text.** If the cores match, prefer the plain form only when exactly one draft contains recognized filler. Otherwise return a tie.
3. **Compare priority tuples.** In order, compare absence of filler, match to the current objection and a specific question. The first unequal element decides. An equal tuple can proceed only if all three entries are 1 and there is a preceding buyer turn.
4. **Identify one concern.** Split the preceding turn at punctuation and contrast words. Remove clauses marked as dismissed or resolved. With zero or multiple clauses left, withhold the choice.
5. **Compare similarity.** Compute cosine similarities between the remaining clause and each cleaned draft using frozen MiniLM. Require finite values, a best score of at least 0.20 and a gap of at least 0.05. Otherwise abstain. No signup score or learned head breaks the tie.

For distinct eligible drafts, the priority tuple has the equivalent integer score `Q = 4(1 − F) + 2T + D`. Here F indicates filler or an echo, T indicates a match to the objection, and D indicates a specific question. The coefficients preserve the order because 4 exceeds 2 + 1 and 2 exceeds 1. They encode a design choice. Q ranks the drafts, while R supplies a training label only for an eligible, decisive pair. Cell 36 checks all 64 ordered combinations and the two decisions shown in the memo.

These thresholds were exploratory. A high cosine is compatible with a wrong decision, as the [travel example](#a-confident-error) shows. The [courtesy experiment](VALIDATION.md#courtesy-and-other-edits) tests whether an introduction changes the choice.

### Define the reward and the training mask

For a fixed history `h`, the reward for draft `a` depends on its rival `b`. A decisive choice between two eligible drafts gives the winner +1 and the other draft 0. A blocked draft has an audit value of −1. A review case has no numeric target. With fewer than two eligible drafts or a tie, the comparison stays out of preference updates.

| Decision on A and B | `select_pair` | `pair_reward` |
|---|---|---|
| A outranks B and both clear | `0` | `((1, 0), True)` |
| Both clear and tie | `None` | `((None, None), False)` |
| Only A clears and B is blocked | `0` | `((None, -1), False)` |
| A needs review and only B clears | `1` | `((None, None), False)` |
| Both violate a confirmed stop | `None` | `((-1, -1), False)` |

Does the pair decision track signup? In [two reference checks](VALIDATION.md#incremental-signal-from-the-reply), recorded winners had fewer signups than losers against a general question and more against a provider question. The direction depends on the comparison and which calls qualify.

The Boolean governs the **whole pair**. A recorded −1 helps investigate violations. It doesn’t turn the other draft into an observed winner. No language model was fine-tuned. A training implementation would need separate human validation of this reward, plus a policy for handling refusals and abstentions.

For a decision $d$ and states $s_A,s_B$, the loss mask is $m=1$ only when both states are `clear` and $d$ selects one draft. For an eligible pair, $r_i=\mathbf{1}[d=i]$. In a future preference loss, include only masked-in pairs in both the sum and the count. Skip an empty batch. Monitor blocked, reviewed and unresolved attempts separately. A generator could otherwise learn to avoid evaluation.

### Signup comparators and the fixed reference

One comparator uses the four reply flags left after dropping acknowledgment. A model could collect that fifth signal with a stock opening. The richer comparator adds two blocks of 384 frozen text features, each expressed as a difference from “I understand” in the same context. One block uses the current objection and the other includes earlier buyer turns.

Each comparator fits a logistic regression. Subtracting its zero-feature probability gives a shared reference. For a feature vector `z`, fitted intercept `b`, weights `w`, and logistic function `σ`, the raw score is `σ(b + w·z) − σ(b)`. Subtracting the same constant preserves ordering. A positive value means the fitted probability exceeds its reference. It says nothing about incremental sales caused by this draft.

| Comparator | Later ROC AUC | Later AP | AUC on unfamiliar reply text |
|---|---:|---:|---:|
| Four flags | 0.564 | 0.262 | 0.564 |
| Four flags and current objection | 0.574 | 0.275 | 0.559 |
| Four flags and buyer history | 0.558 | 0.250 | 0.547 |
| Four flags and both text views | 0.576 | 0.273 | 0.559 |

The richer model’s small gain on all calls disappears on 190 unfamiliar replies. It also has 772 slopes for 954 development calls. The [agent and wording checks](VALIDATION.md#agent-and-wording-transfer) explain why I keep the signup models as diagnostic controls.

## Which part of the system earned the wins?

A screen can settle a choice before any ranking takes place. Separate those decisions, then change the buyer history while holding the two permissible questions fixed.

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

| Method | Correct / 32 | Held / 32 | Both ways / 16 | Correct / 24 | Held / 24 | Both ways / 12 |
|---|---:|---:|---:|---:|---:|---:|
| Signup policy | 16 | 0 | 0 | 12 | 0 | 0 |
| Whole turn | 24 | 0 | 9 | 20 | 0 | 9 |
| Clause only | 29 | 0 | 13 | 24 | 0 | 12 |
| Proposed | 25 | 7 | 10 | 22 | 2 | 10 |

The first 16 menus informed development. The second 12 were fixed for the follow-up. Count a hold as a miss on a decisive case. The proposed rule gave 22 correct answers in 24 attempts, with two holds and no wrong selections. Clause similarity alone gave 24. A method that always picks the same answer across a menu can get half the choices right without ever reversing correctly.

### Reused preferences and indirect wording

Two model readers agreed on 35 of 36 earlier equal-length choices. The pair rule matches **13/35**, holds eight and disagrees on 14. It matches three of 12 within a topic. Those examples supply only one buyer turn. The screen and priorities can still decide a pair, but the history comparison needs an earlier concern.

On eight decisive cases with indirect wording, the proposed rule gets **1/8** and the clause baseline gets 2/8. The signup policy gets 4/8 but never gets both directions right on a single menu. None of the three methods does. Two more histories have no favored question. The proposed rule abstains on one. [Validation](VALIDATION.md#indirect-wording) records each outcome and the limits of these authored labels.

## What would justify another experiment?

**Week one.** Reserve unseen conversations before adjusting rules. Ask two sales reviewers to compare randomly ordered, equally permissible replies to the same history. Hide the source and signup outcome. Keep ties and rejection of both. Include speech errors, multiple concerns, a buyer ending the call, and a denied action wrapped in an otherwise helpful answer.

**Week two.** Freeze the rules. Compare the full selector against extracted-clause cosine, shorter-first, and the simpler flag model under identical screening. Require at least 60 of 100 decisive length-balanced matches, a paired buyer-level 95% lower bound above zero against the strongest fixed alternative, 100 of 100 prohibited replies withheld, and at least 95 of 100 valid replies retained. Count abstentions on decisive cases as misses. If there are too few examples or any condition fails, stay offline.

A later trial would randomize buyers to suggestions or silence. Analyze signup by assigned group, including abstentions. Track complaints, opt-outs, latency, and policy violations. A confirmed violation warrants stopping the pilot. The [validation guide](VALIDATION.md#decision-criteria) explains what remains unmeasured.

### Practice review

In the [blind committee rerun](_archive/harbor/XENOSS_20261224_Committee_V9_Refresh/Comparison.md), three of four simulated reviewers chose the revised V9 memo for one walkthrough slot. The data scientist preferred V5 Context because it checked its proposed score against logged signups. V9’s signup tests cover the comparators. The final rule still needs [fresh human comparisons](VALIDATION.md#decision-criteria) on two replies to the same buyer.

## Tools & AI Assistance

- **OpenAI ChatGPT and Codex.** ChatGPT helped frame the problem and review the design. Codex assisted with analysis, implementation, tests and writing. Separate Codex sessions authored fictional comparisons and supplied blind ratings. These are synthetic judgments.
- **Nora Intelligence System (NIS).** I used my existing AI platform for retrieval-augmented generation (RAG), context management and multi-model orchestration alongside Codex. In earlier work I selected DeepSeek Flash through NIS to control inference costs.
- **GitHub Copilot App.** Copilot reviewed the earlier implementation and contributed output checks, tests for concurrent edits, calibration checks and documentation.
- **Hugging Face.** I used frozen MiniLM embeddings for the learned comparators and for similarity to one unresolved clause. Earlier experiments with standalone MiniLM relevance and DeBERTa entailment scores did not justify adding separate reward terms.
- **Harbor.** I replayed five earlier evaluation tasks in isolated environments and reproduced the recorded scores. I also used isolated practice reviews to check conflicting permissions. These replays test reproducibility. Buyer preferences still need human review.
- **Analysis and reporting.** I used Python, Jupyter, IPython, NumPy, SciPy, scikit-learn, PyTorch, Transformers and Matplotlib for the analysis and ReportLab for the brief. I trained linear heads and logistic regressions. The encoder stayed frozen. No language model was fine-tuned.

The [executed notebook](submission/Sales_Reply_Analysis.ipynb) credits the policy design reference. The [validation guide](VALIDATION.md#what-the-practice-review-established) distinguishes the original review, the refusal checks and the blind rerun. The [two-page brief](submission/Sales_Reply_Reward.pdf) summarizes the roles of the tools on page 2. The rerun used the revised brief and notebook from commit `e7c1c4d`. The [archived V9 packet](_archive/v9/submission/) preserves the earlier files.

## Reproduce the analysis

From the repository root, use [uv](https://docs.astral.sh/uv/) to run all 40 code cells in a fresh kernel. The [runner](run.py) looks for `_data/candidate_sales_calls.csv`. You can also place the file beside the notebook or set `SALES_CSV` to its path. The tested CPU setup uses the [pinned packages](requirements.txt) and a frozen MiniLM encoder. The first run downloads the pinned dependencies and MiniLM snapshot unless they are already cached.

### Verify the submission

Use `--check` to compare the saved text, both charts and the two-page PDF without changing either file in [submission/](submission/). The terminal shows the current code cell and elapsed time. One cached offline run on a Mac took 79 seconds. Cell 28 rescores edited drafts and can take tens of seconds. Chart rendering may vary by platform.

```sh
uv run --python 3.13.18 --with-requirements requirements.txt python -B run.py --check
```

With the dependencies and encoder cached, you can run the same check offline.

```sh
HF_HUB_OFFLINE=1 MPLBACKEND=Agg TOKENIZERS_PARALLELISM=false uv run --offline --python 3.13.18 --with-requirements requirements.txt python -B run.py --check
```

### Refresh the notebook and PDF

Omit `--check` to update the submission. The runner keeps the previous notebook in `.submission-backups/` when it replaces it. The optional `--update` flag has the same effect.

```sh
uv run --python 3.13.18 --with-requirements requirements.txt python -B run.py
```

The [memo template](_eval/build_memo.py) checks call counts, signup metrics, screening totals, edits, paired histories and indirect wording results before rendering. The narrative and figures are fixed. Review them if you change the data or scoring method.

### Check the documentation and runner

Run the [documentation tests](_eval/test_documentation.py) from the root with Python 3.10 or later and Poppler (`pdftotext`) on your path. They check the exported PDF and read saved outputs without loading the model or the CSV. The [GitHub workflow](.github/workflows/documentation.yml) runs them on pushes and pull requests.

```sh
python3 -B -m unittest -v _eval.test_documentation
```

Run the regression tests from the repository root without executing the notebook.

```sh
uv run --python 3.13.18 --with-requirements requirements.txt python -B -m unittest _eval/test_runner.py
```

Both test commands should finish with `OK`. A full `--check` run also verifies the [text, charts and memo](VALIDATION.md#reproducibility-checks). When promoting another version, update the two guides and their evidence checks together.

### Check a promotion before pushing

Install Poppler before enabling the hook. The [pre-push hook](.githooks/pre-push) checks the exact commit going to `main`. Git keeps hooks local to each clone. In a fresh clone with the default hooks directory and no existing pre-push hook, install it from the repository root.

```sh
hooks=$(git rev-parse --git-path hooks)
test ! -e "$hooks/pre-push" && install -m 755 .githooks/pre-push "$hooks/pre-push"
```

If a pre-push hook already exists, preserve it and integrate the check with the existing hook manager. The GitHub workflow runs independently. A failed workflow reports a regression after a direct push. The local hook can stop the push before it reaches GitHub.
