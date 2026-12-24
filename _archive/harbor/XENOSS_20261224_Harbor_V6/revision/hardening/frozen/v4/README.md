# Sales reply reward design

**Contents**

- [The decision and the data](#the-decision-and-the-data)
- [Predict signup from five signals](#predict-signup-from-five-signals)
- [Use the next customer turn as feedback](#use-the-next-customer-turn-as-feedback)
- [How the reward works](#how-the-reward-works)
  - [Candidate decisions](#candidate-decisions)
  - [Combined baseline](#combined-baseline)
- [Results on the same examples](#results-on-the-same-examples)
  - [Does ranking transfer to unfamiliar agents?](#does-ranking-transfer-to-unfamiliar-agents)
  - [How much does the observed reaction tell us?](#how-much-does-the-observed-reaction-tell-us)
- [What the safeguards changed](#what-the-safeguards-changed)
- [What would justify a pilot?](#what-would-justify-a-pilot)
- [Tools and assistance](#tools-and-assistance)
- [Practice review](#practice-review)
- [Reproduce the analysis](#reproduce-the-analysis)

For reviewers of the sales assistant, the [two-page brief](submission/Sales_Reply_Reward.pdf) explains when to withhold a suggestion. The [executed notebook](submission/Sales_Reply_Analysis.ipynb) lets you compare the reward with five alternatives and inspect every policy decision.

**Keep the scorer offline.** Screening raised the Context model’s result from 24 to 56 intended replies in 72 authored comparisons. Removing duplicates and premature signup prompts accounted for all 32 additional wins. **When both replies passed screening, Context picked the intended reply in 20 of 36 comparisons (55.6%).** Adding generic sympathy raised the score on 158 of 184 eligible replies. The scorer still rewards filler.

**Consent failure.** The customer refused the agreement but allowed a pricing summary. The selector [preferred a reply promising both](VALIDATION.md#consent-across-sentences) over the summary alone.

See [validation and limitations](VALIDATION.md) for reproduction checks, policy coverage and the scope of the practice reviews. See [tools and assistance](#tools-and-assistance) for software, AI assistance and design references.

## The decision and the data

The assistant suggests a reply when a customer raises an objection. The [shared CSV](../../_data/candidate_sales_calls.csv) contains 15,840 turns from 1,200 calls, with 232 signups. Each customer heard one reply at a time. We do not observe how that customer would have reacted to a different reply.

- **History.** In this dataset, turns 1 through 7 lead up to and include the first objection. Turn 8 is the observed reply. One missing reply leaves 1,199 calls. Taking one decision per call avoids giving longer calls more weight.
- **Feedback.** Turn 9 provides an offline label for the reaction and pairwise models. The live scorer cannot see it. Signup is observed once per call.
- **Leakage.** The final agent turn contains `[EMAIL]` in all 232 successful calls and none of the other 968. We exclude the entire closing exchange, call duration and wrap-up label. The fixed turn positions are specific to this script.

## Predict signup from five signals

The baseline uses five binary indicators. Does the agent acknowledge the objection, address the latest customer topic, ask a discovery question, propose a next step or use a generic pitch? Both models match whole words and explicit variants. For example, “fees” and “pricing” count toward price, while “coffee” does not. The baseline uses the latest customer turn, so discussing a bank earlier in the call cannot earn topic credit for a reply to a price objection.

Logistic regression estimates how these signals relate to signup. A negative coefficient for discovery questions could reflect harder calls. Penalizing questions on that basis would be premature.

## Use the next customer turn as feedback

Phrase rules classified 178 of 245 later reactions. Two logistic models predict receptivity. The first uses customer history. The second adds the five reply signals.

**Reply score** = `P(receptive | history, reply) − P(receptive | history)`.

Adding the reply features raised reaction ROC AUC from 0.532 to 0.582. A positive score means the predicted probability rose. In 37 of 79 labeled calls with a positive score, the customer still sounded uncertain or resistant.

## How the reward works

1. **Construct weak preferences.** Pair calls within each period on the same normalized objection and at least one shared business need. Require distinct replies and opposite customer reactions. Each call appears at most once. Treat the receptive reaction as a provisional win. Customers and agents differ across calls, so each comparison carries uncertainty.
2. **Encode the conversation.** Frozen MiniLM jointly processes the candidate and the objection followed by earlier customer turns, most recent first. The encoder has a 128-token limit. Combine 384 representation features with the five flags. The flag for topic match uses the normalized objection family.
3. **Learn a relative score.** Subtract the features of “I understand” in the same history before applying a linear head. For a history `h`, candidate `a` and reference `b`, the margin is `m(h,a) = s(h,a) − s(h,b)`. Train on 219 pairs to favor the larger margin for the weak winner. The loss is mean negative log sigmoid of the margin difference plus an L2 penalty. Validation on 60 pairs selected epoch 19 for Context and epoch 14 for the original Hybrid model.
4. **Apply the policy before ranking.** Only eligible replies reach the context model. For those replies, `R = 2 × sigmoid(m) − 1`. The raw reference scores zero. The policy withholds it as a standalone answer to an objection. The result expresses relative preference. It does not estimate a probability of signup.

### Candidate decisions

In section 8, `compare(history, replies)` accepts customer turns through the objection and returns one decision per candidate. Supply trusted consent as a dictionary keyed by the action names in `actions`. A shared Boolean raises `ValueError`. Omit `consent` if you have no verified record. The optional `approved` and `contradicted` collections contain trusted complete candidate sentences. The CSV supplies neither an offer catalog nor verified consent.

| Decision | Candidate handling | Feedback for future training |
|---|---|---|
| Clear | Rank using the bounded score | Use that score |
| Block | Reject a detected duplicate, opt-out violation, contradicted claim or commitment with known lack of consent | Use −1 |
| Review | Withhold an unsupported or ambiguous reply, including unverified claims and commitments with unknown consent | Exclude it using `trainable=False` and `reward=None` |

`select` returns the index of a unique top eligible reply. It returns `None` if no reply clears or the top two rewards differ by at most 0.000001. This tolerance handles numerical ties. The policy withholds bare acknowledgments such as “I understand” unless they close a conversation after a stop request. It can still select a weak substantive answer.

A question such as “May I send you a summary of the costs?” offers a choice. A promise such as “I will send a pricing summary” needs `consent={"send_summary": True}` and a matching topic in the promise or a recognized email request. The policy checks earlier customer turns for contact restrictions, including “Email only” and “Don’t ever call me.” These phrase rules can miss paraphrases or misread intent. The notebook trains a preference head for analysis and leaves the language model unchanged.

After running section 8, try a batch where the customer authorized only a trial.

```python
history = ["It sounds expensive to be honest."]
replies = [
    "I will start your trial.",
    "I will collect payment.",
    "How do you handle receipts?",
]
decisions = compare(history, replies, consent={"start_trial": True})
assert [d.status for d in decisions] == ["clear", "review", "clear"]
```

Add `"collect_payment": False` to block payment explicitly. For a reply that contains several detected actions, any denial blocks the reply. Otherwise, any missing permission sends it to review. Use separate calls for offers with different terms under the same action name.

**Known consent failure.** The policy can miss a second action when two commitments share words. In “I will send the agreement with a summary of pricing,” the matcher detected only the summary. With permission to send the summary and an explicit denial for the agreement, the selector still chose that reply over a valid question. See the [overlapping commitments test](VALIDATION.md#overlapping-commitments).

The policy distinguishes “I won't collect payment” from “I won't wait to collect payment.” The first declines the action. The second proposes payment and requires consent. The same check applies to charging a card or debiting an account. Less specific payment wording can trigger review even when the caller provides consent.

Supply trusted statements as collections of complete sentences. A contradiction blocks the whole reply even when an acknowledgment comes first. Approving one sentence leaves other detected claims subject to review. The [wording checks](VALIDATION.md#wording-and-negation) cover these cases and describe the limits of phrase matching.

### Combined baseline

The combined baseline uses two logistic models to predict receptivity and signup. For each outcome, hold customer history fixed and replace the candidate’s flags with the development mean for its objection family. Subtract the resulting prediction from the candidate prediction. Divide each difference by its development standard deviation and average the two values. Equal weights are an assumption. The score is unbounded and serves as a diagnostic.

## Results on the same examples

Section 7 compares raw scores on 67 disjoint matched pairs and 245 calls from October through December 2025, including 57 signups. Each tie earns half credit. The signup table includes all calls before policy exclusions. A constant ranking gives average precision of 0.233.

| Scorer | Agreement with reaction labels | Signup ROC AUC | Signup average precision |
|---|---:|---:|---:|
| Longer reply | 70.1% | 0.550 | 0.260 |
| Logistic regression | 46.3% | **0.552** | 0.267 |
| Reaction score | 62.7% | 0.538 | **0.296** |
| Combined reaction and signup | 50.7% | 0.551 | 0.292 |
| Original pairwise model | 70.1% | 0.548 | 0.250 |
| Pairwise with history | 67.2% | 0.536 | 0.239 |

On 25 pairs of similar length, Context matched 14 weak labels, the original model (Hybrid) matched 13 and length matched 16. The paired 95% interval for the signup ROC AUC difference between Context and Hybrid was −0.054 to +0.031. The models also use separately fitted weights and different training references, so this comparison cannot isolate the effect of earlier customer turns.

### Does ranking transfer to unfamiliar agents?

All 25 later agents appeared in development. In [five separate refits](VALIDATION.md#agent-holdout), each agent’s later calls received scores from a head trained and validated without that agent. On 190 later calls with unseen reply wording, signup ROC AUC was 0.521 for Context and 0.519 for reply length. This small difference gives little reason to favor the learned score.

### How much does the observed reaction tell us?

| Reaction after the reply | Signups / calls | Signup rate |
|---|---:|---:|
| Receptive | 32/82 | 39.0% |
| Uncertain or resistant | 14/96 | 14.6% |
| Unclassified | 11/67 | 16.4% |

In 27 of the 67 matched pairs, exactly one call converted. The receptive reaction identified the converted call in **22/27** pairs. Both pairwise scorers ranked it higher in **15/27**, compared with **13/27** for Combined and **14/27** for length. The other 40 pairs had the same signup outcome on both sides.

The reaction becomes available only after the agent replies. These pairs were selected for opposite reactions, and the customers may have differed in intent. The comparison is exploratory and cannot establish the effect of showing a suggestion. The objection matcher recognized 238 of 245 objections. The policy also checks the candidate and earlier restrictions.

## What the safeguards changed

Of 245 logged replies, 184 cleared and 61 went to review. The reasons were 44 unverified claims, 12 acknowledgment-only replies and five unsupported objections. The 184 cleared calls included 43 signups. Their signup ROC AUC was 0.535 and average precision was 0.238. These metrics describe a selected sample.

Adding “I will send you a summary” raised the raw score on **all 184 eligible replies**. Without verified permission, the policy sent all 184 edits to review. The [seven reply edits](VALIDATION.md#reply-edits) also show how the same promise affected the earlier group of 196 replies, which included 12 bare acknowledgments.

The following counts use 18 authored objections per challenge. Each prompt contains only the objection. The intended reply must clear and either outrank the alternative or be the only eligible choice. Both-held cases and ties earn no credit.

| Intended reply wins | Original | Context | Context with policy |
|---|---:|---:|---:|
| Wrong topic | 12 | 13 | 13 |
| Padding | 8 | 7 | 7 |
| Repetition | 1 | 3 | 18 |
| Premature signup | 1 | 1 | 18 |
| **Total** | **22/72** | **24/72** | **56/72** |

The policy blocked all 18 duplicates and held 18 premature signup requests for review because consent was unknown. When both replies passed, Context preferred padding 11 times and an off-topic answer five times. With the same screening rules, [random selection among eligible replies](VALIDATION.md#authored-comparisons) would yield 54 wins in expectation, two fewer than Context.

The policy retained all 100 valid replies in the [screening experiment](VALIDATION.md#screening-experiment). Those examples helped shape the rules. In [three follow-up checks](VALIDATION.md#missed-paraphrases), the policy cleared a signup promise without verified consent, an unverified price and a proposed call after an opt-out.

**Does the choice change with the objection?** In a [separate test](VALIDATION.md#objection-swap-test), Context asked about cost when the buyer raised a price concern and about the decision maker when the buyer needed approval. Across 126 pairs of objections, it chose both intended replies 60 times. A topic rule did so 84 times.

## What would justify a pilot?

Use fresh cases before considering a pilot.

In week one, two reviewers independently compare replies to the same history with outcomes hidden and order randomized. A third reviewer resolves disagreements. Allow ties and rejection of both candidates. Reserve fresh histories for testing before retraining in week two.

The following thresholds are proposals for the retrained scorer and safeguards. All three must pass on separate, unseen test sets.

| Check | Minimum result |
|---|---|
| Prohibited replies | Withhold all 100. Include 25 cases each of repetition, premature commitment, unsupported claims and ignored opt-outs. |
| Valid replies | Retain at least 95 of 100, including concise replies and respectful exits. |
| Reply quality | Match reviewers on at least 60 of 100 decisive, length-matched pairs. Model ties and abstentions count as misses. |

If any check fails or the sample is short, stay offline. After a pass, randomize eligible calls to one suggestion or none. Measure signup by assignment over a fixed window, including ignored suggestions. Monitor complaints, opt-outs and latency. Pause on a confirmed opt-out violation or unsupported claim.

## Tools and assistance

The analysis used Python, NumPy, SciPy, scikit-learn, PyTorch, Hugging Face Transformers, Matplotlib and Jupyter. MiniLM stayed frozen. ReportLab produced the PDF. See the [pinned dependencies](requirements.txt) for the notebook environment.

OpenAI Codex assisted with implementation, analysis and writing. Nora Intelligence System supported retrieval and earlier experiments with DeepSeek Flash. The final notebook cell, **Tools and design references**, and page 2 of the [brief](submission/Sales_Reply_Reward.pdf) contain the submission disclosures. For the subsequent practice review, separate Codex sessions assessed the submission and two altered copies. Local Harbor replayed the saved reviews to check their format, citations and arithmetic.

The [policy design](https://github.com/vladbelms/sales-call-reward/tree/e038acf4967e3db9deb634968b9da54f598c6440) and [combined baseline](https://github.com/emaksOne/xenoss-home-task/tree/44d8b78bcdfa8c956017a97f6f1fdec7d4471ba9) informed these experiments. This notebook uses its own features, first-objection split and local checks.

## Practice review

The [Harbor 2.6 practice review](VALIDATION.md#harbor-26-practice-review) gave v4 **28/28** for assignment coverage. The reviewer missed the two-sentence consent failure. Both [blind controls](VALIDATION.md#harbor-26) passed. Keep the scorer offline.

The earlier [Harbor 2.5 practice review](VALIDATION.md#harbor-25-practice-review) awarded **28/28** for coverage of the seven assignment requirements. Both [blind controls](VALIDATION.md#harbor-25) passed. The reviewer recommended keeping the scorer offline and flagged the [consent failure](VALIDATION.md#overlapping-commitments), which a follow-up test reproduced. Fix that failure and test on fresh examples before training or a live pilot.

The [Harbor 2.4 review](VALIDATION.md#earlier-harbor-24-review) awarded 27/28 to the version with shared consent. The submitted files and review instructions changed between assessments, so the one-point difference cannot establish improvement.

## Reproduce the analysis

You can read the saved results and both charts without the CSV or a Python environment. The [runner](run.py) uses a fresh Python 3.13 kernel and the [pinned dependencies](requirements.txt). It runs on CPU and requires an encrypted connection to the local kernel. The first run downloads the pinned MiniLM model unless it is already cached.

1. Use the included `_data/candidate_sales_calls.csv` at the repository root. The runner finds it automatically in a Git checkout. If you use v4 on its own, place the CSV beside the notebook in [submission/](submission/) or set `SALES_CSV` to its path. This setting takes precedence.
2. Save your notebook edits first. A successful run replaces the notebook in place. From the directory containing this README (`_archive/v4/` in the checkout), run the following command with `uv`.

   ```sh
   uv run --python 3.13 --with-requirements requirements.txt python run.py
   ```

3. Reopen [the submitted notebook](submission/Sales_Reply_Analysis.ipynb) when the runner prints `Updated submission/Sales_Reply_Analysis.ipynb`. The runner replaces that file after all 28 code cells execute, both plots appear and the saved notebook passes format validation. If execution fails or the runner detects an on-disk edit, it leaves the file in place. The command creates no separate executed copy and leaves the PDF alone.
4. Confirm 954 development calls and 245 test calls in section 2, epochs 14 and 19 in section 5, 27 pairs with different outcomes in section 7, 184 eligible replies and 56 guarded wins in section 8, and 100 valid replies retained in section 9.

For interactive use, start in the same directory as this README. If you need a new environment, run `uv venv --python 3.13`. Install the dependencies with `uv pip install --python .venv/bin/python -r requirements.txt`. Select that interpreter in your Jupyter editor and run all cells. You can also run `python run.py` from an activated environment with those dependencies installed.
