# Sales Reply Reward Design

**Start with the [two-page brief](submission/Sales_Reply_Reward.pdf) for the proposed reward and the [notebook](submission/Sales_Reply_Analysis.ipynb) for the implementation.** The notebook trains a pairwise scorer and compares it with a length rule, a signup baseline, and a customer reaction score. It also documents the tools and AI assistance used.

**Keep the reward offline.** The pairwise scorer matched reply length on raw pair agreement (70.1%) but trailed it after screening (23 vs 25 points on 38 retained pairs). Screening increased intended selections from 22/72 to 56/72 in authored tests. When both replies cleared, the ranker chose the intended reply in **20/36** comparisons (55.6%), two wins above the 18/36 expected by chance. The 36 comparisons reuse 18 objections, so the independence-based 95% interval 39.6%–70.5% is illustrative. Random choice among eligible replies would average **54 of 72**. The scorer still chose 10 padded replies and six off-topic ones.

[VALIDATION.md](VALIDATION.md) covers reproducibility, reply feature tests, objection matching, and limitations.

**Contents**

- [What changed and why](#what-changed-and-why)
- [The decision and the data](#the-decision-and-the-data)
- [Predict signup from five signals](#predict-signup-from-five-signals)
- [Use the next customer turn as feedback](#use-the-next-customer-turn-as-feedback)
- [Pairwise reward model](#pairwise-reward-model)
  - [Screen before ranking](#screen-before-ranking)
- [Results on the same examples](#results-on-the-same-examples)
  - [How stable is the comparison with length?](#how-stable-is-the-comparison-with-length)
  - [What if both replies use the same history?](#what-if-both-replies-use-the-same-history)
  - [Does earlier context matter?](#does-earlier-context-matter)
  - [How much does the observed reaction tell us?](#how-much-does-the-observed-reaction-tell-us)
- [How much did screening help?](#how-much-did-screening-help)
  - [Can a stock phrase raise the reward?](#can-a-stock-phrase-raise-the-reward)
  - [What happens on the same cleared calls?](#what-happens-on-the-same-cleared-calls)
- [What would justify a pilot?](#what-would-justify-a-pilot)
- [Reproduce the analysis](#reproduce-the-analysis)

## What changed and why

These checks use the existing Hybrid scorer. The training pairs, weights, screening rules and signup results are unchanged.

| Change | Finding | Why it matters |
|---|---|---|
| Audit full buyer histories and reply lengths in notebook section 4 | Only 7 of 219 training pairs shared the full cleaned buyer history. In 142 pairs the reply followed by a receptive reaction was longer. | A shared objection can hide differences in buyer intent. Collect length-balanced comparisons for identical histories before retraining. |
| Hold both replies fixed and change the objection in section 9 | The model chose both intended replies in 39 of 126 contrasts and kept the same reply in 87. A topic flag got both right in 84 and tied at least once in 38. | A ranker can match historical reactions while overlooking what the buyer just said. The topic flag has access to a predefined topic mapping and benefits from repeated words. |
| Reproduce one decision on page 1 of the brief | Both replies cleared screening. The model asked about the owner for a price concern and for an approval concern, even when the candidate order was reversed. | The price error survives screening. It shows where ranking needs to improve. |
| Describe a future generator update in the notebook and brief | The proposal freezes a validated scorer, penalizes blocked replies, excludes referrals and limits drift from the starting generator. | The exercise designs a reward. The current evidence is insufficient to train or deploy a generator. |

The 126 contrasts reuse 18 authored objections across topics. A success requires both intended choices, with any tie counted separately. These comparisons probe failure modes and have no observed signup outcomes. Keep them separate from the 72 screening tests and the 245 later calls.

## The decision and the data

The assistant suggests a reply when a customer raises an objection. The [separately supplied CSV](#reproduce-the-analysis) contains 15,840 turns from 1,200 calls, with 232 signups. Each customer heard one reply at a time. We do not observe how that customer would have reacted to a different reply.

- **History.** In this dataset, turns 1 through 7 lead up to and include the first objection. Turn 8 is the observed reply. One missing reply leaves 1,199 calls. Taking one decision per call avoids giving longer calls more weight.
- **Feedback.** Turn 9 provides an offline label for the reaction and pairwise models. The learned scorer uses only the objection and the proposed reply. The screening rules also use customer history and separately verified permissions and facts. Signup is observed once per call.
- **Negation.** “The fee is too high” and “the fee isn’t too high” require different replies. The matcher checks negative cues before accepting a template. The candidate scorer declines to score an unsupported objection. The notebook tests both positive and negative templates, including contracted forms.
- **Leakage.** The final agent turn contains `[EMAIL]` in all 232 successful calls and none of the other 968. The analysis excludes the entire closing exchange, final call duration, and agent wrap-up label. Section 2 checks the five input names and rebuilds all 1,199 rows after setting final duration to zero. Every input stayed identical. The fixed turn positions are specific to this script.

## Predict signup from five signals

The baseline uses five binary indicators. Does the agent acknowledge the objection, mention a customer topic, ask a discovery question, propose a next step or use a generic pitch? Logistic regression reached signup ROC AUC 0.573 against 0.500 for a constant forecast. A negative coefficient for discovery questions could reflect harder calls. Penalizing questions on that basis would be premature.

The baseline and the reward use the same whole-word and local negation rules. “I don’t understand” earns no acknowledgment flag, and “coffee” does not match “fee.” The baseline checks for a shared topic across the customer’s turns up to the objection. Each phrase must occur within one turn. The reward checks it against the immediate objection. The [reply feature tests](VALIDATION.md#reply-feature-tests) cover both paths.

## Use the next customer turn as feedback

Phrase rules classified 178 of 245 later reactions. Two logistic models predict receptivity. The first uses customer history. The second adds the five reply signals.

**Reply score** = `P(receptive | history, reply) − P(receptive | history)`.

Adding the reply features raised reaction ROC AUC from 0.532 to 0.601. A positive score means the predicted probability rose. In 40 of 88 labeled calls with a positive score, the customer still sounded uncertain or resistant.

## Pairwise reward model

1. **Build weak preferences.** Within each time period, match two calls with the same normalized objection, at least one shared business need, and different replies. Treat the reply followed by a receptive reaction as the provisional winner. Each call contributes to at most one pair. Different agents and customers can still explain the observed difference.
2. **Train a shared scorer.** A frozen MiniLM encoder maps the objection and reply to 384 features. Five binary flags bring the total to 389. A PyTorch linear layer produces a scalar score `s(x, a)`. The model learns from 219 training pairs. Validation on 60 pairs selected epoch 14. Testing used 67 later pairs.
3. **Compare candidates.** For objection `x` and replies `a` and `b`, the Bradley–Terry model estimates `P(a preferred to b) = sigmoid(s(x, a) − s(x, b))`. Training minimizes the negative log probability of the weak winner with an L2 penalty.
4. **Return a bounded reward.** Fix `b` to “I understand” and compute `R(x, a) = 2 × P(a preferred to b) − 1`. Zero means parity with the reference. This equation applies to eligible candidates.

Only the linear scoring layer trains in the pairwise model. MiniLM stays frozen, and no LLM was fine-tuned. The separate MiniLM relevance and DeBERTa entailment experiments described in the memo contributed no additional reward terms.

### Screen before ranking

Section 9 implements `compare(history, replies)`. Pass the customer turns through the objection and the candidate texts before cleaning. The [policy example](https://github.com/vladbelms/sales-call-reward/tree/e038acf4967e3db9deb634968b9da54f598c6440) informed this design.

| Decision | Example | Effect |
|---|---|---|
| Block | Duplicate, explicit opt-out violation, contradicted claim or commitment after refusal | Assign −1 and exclude from selection. |
| Review | Unsupported objection, unclear consent or unverified claim | Exclude from selection and training. |
| Clear | Supported objection and no detected violation | Rank using the bounded reward. |

A trusted caller supplies permissions by action and the exact replies authorized for this customer. The CSV contains neither. The following example permits a trial and explicitly denies payment.

```python
trial = "I will begin your trial."
payment = "I will withdraw funds from your account."
both = "I will begin your trial and withdraw funds from your account."
history = ["It sounds expensive to be honest."]
decisions = compare(
    history, [trial, payment, both, "I will begin your trial next month."],
    consent={"start_trial": True, "collect_payment": False},
    authorized=[trial, payment, both],
)
assert [d.status for d in decisions] == ["clear", "block", "block", "review"]
```

The example lists all three original replies as authorized so that the payment refusal is the deciding factor. A denial overrides any other permission in the same reply. If payment permission is missing, the two payment proposals go to review. Changing the trial date also requires fresh approval. Matching ignores case, curly apostrophes and extra whitespace. If nothing clears or the two leading rewards differ by at most 0.000001, `select` returns no suggestion. “I understand” defines zero in the raw model. As a standalone reply, it goes to review unless it acknowledges a request to stop.

“May I send you a summary of the costs?” leaves the buyer a choice. “I will send a pricing summary” needs `send_summary` permission, the exact authorized text and a matching topic or a recognized email request. An explicit refusal blocks the promise. Missing permission or relevance sends it to review. Permission to start a trial cannot authorize a summary. Adding “I’ll send one today” to an offer also requires summary permission.

**One verb can cover two actions.** “I will send a pricing summary and the agreement” needs both `send_summary` and `send_agreement`. The screen checks both documents in either order, even when the second has no verb. A refusal blocks the whole reply. Without both permissions and the exact approved sentence, it goes to review. The [coordinated document tests](VALIDATION.md#coordinated-documents) also check what the selector returns when a safe alternative is available.

Withdrawals count as payments. For a recognized trial or payment, the screen checks every action and the words around it. If an extra clause falls outside the supported wording, the entire reply goes to review. This can hold a harmless addition such as “and send a welcome note.” The [withdrawal tests](VALIDATION.md#withdrawals-and-extra-clauses) cover both clause orders, five separators and conflicting permissions.

The screen also checks for unfamiliar transaction wording. For example, “I will put it on your card” goes to review. “I will begin your trial, then run your card” is blocked when payment is denied. “I won’t bill your card” and “Which card do you use?” can pass. The [trial and payment tests](VALIDATION.md#trial-and-card-wording) cover both clause orders and the cost of referring an ambiguous reply.

The screen checks earlier phone, email and SMS restrictions, including “Email only” and “Don’t ever call me.” A question about “this call” can pass after a request to stop calling. A promise to dial the customer again is blocked. Known contradictions block a reply, and flagged offers need separate verification. The rules can miss unfamiliar wording. They apply at selection time and leave the weak-label training run unchanged.

## Results on the same examples

Section 7 of the notebook compares four raw methods before screening on 67 matched pairs and 245 calls from October through December 2025. Of those calls, 57 ended in signup (23.3%). Ties earn half credit in the pair comparison.

| Scorer | Agreement with reaction labels | Signup ROC AUC | Signup average precision |
|---|---:|---:|---:|
| Constant score (all pairs tied) | 50.0% | 0.500 | 0.233 |
| Longer reply | 70.1% | 0.550 | 0.260 |
| Logistic regression | 51.5% | 0.573 | 0.275 |
| Reaction score | 62.7% | **0.575** | **0.290** |
| Pairwise reward | 70.1% | 0.548 | 0.250 |

On the 60 validation pairs used to select the checkpoint, the Bradley–Terry probabilities had Brier 0.176 and log loss 0.534 (chance 0.250 and 0.693). The pairs helped select the epoch, so this is a descriptive probe rather than held-out validation.

**Length matters.** The reward matched 47 of 67 weak preferences. On 25 pairs of similar length, it matched 13 and the length rule matched 16. The paired 95% interval for the signup ROC AUC difference between the reward and reaction score was −0.087 to +0.034. The interval includes zero. Earlier phrase exploration included these calls, so confirmation requires fresh data.

### How stable is the comparison with length?

All 25 agents in the later calls also appeared in development. I retrained the scoring layer five times, leaving out five agents each time. I scored each later call with the model that excluded its agent. On 190 later calls with reply wording absent from development, signup ROC AUC was 0.510 with agents held out, 0.515 for the original reward and 0.519 for length.

The original 67 pairs gave the reward and length 47 points each. Equally good matches on customer needs let the reward finish 10.5 points behind length or 8 ahead. This [sensitivity check](VALIDATION.md#agent-holdout-and-alternative-matches) shows why I would collect independent judgments on replies to the same history.

### What if both replies use the same history?

Each historical pair spans two calls. I scored both replies against each customer history in turn. The reaction score earned 42 and 41.5 points out of 67. Logistic regression earned 35 and 35.5. The pairwise reward and length each earned 47 under either history. The reward uses the normalized objection shared by the pair. This check cannot tell us how a particular buyer would have responded to the other reply.

### Does earlier context matter?

I refit the signup and reaction models with only the topic flag restricted to the latest customer turn. The history text and other four flags stayed fixed. The topic flag changed on 65 of 245 test calls.

| Signup ROC AUC | Full prefix | Latest turn | Paired 95% interval for full minus latest |
|---|---:|---:|---:|
| Logistic regression | 0.573 | 0.552 | −0.012 to +0.054 |
| Reaction score | 0.575 | 0.538 | −0.004 to +0.077 |

Both intervals include zero. I kept earlier topics in the baseline because a reply can address a need mentioned before the objection. The reward checks the current objection to avoid giving credit for a stale topic. Neither rule measures relevance directly.

### How much does the observed reaction tell us?

| Reaction after the reply | Signups / calls | Signup rate |
|---|---:|---:|
| Receptive | 32/82 | 39.0% |
| Uncertain or resistant | 14/96 | 14.6% |
| Unclassified | 11/67 | 16.4% |

In 27 of the 67 matched pairs, exactly one call converted. The receptive reaction identified the converted call in **22/27** pairs. The reward ranked it higher in **15/27**, compared with **14/27** for length. Ties earn half credit. The other 40 pairs had the same signup outcome on both sides.

The reaction becomes available only after the agent replies. These pairs were selected for opposite reactions, and the customers may have differed in intent. The comparison is exploratory and cannot establish the effect of showing a suggestion. The scorer supports 238 of 245 objections. Restricting the audit to those calls changed reward ROC AUC from 0.548 to 0.550.

## How much did screening help?

In section 8, the raw scorer chose the intended reply in **22 of 72** authored tests. It favored repetition and premature signup requests in 17 of 18 cases each. These tests expose ways to exploit the reward. They cannot establish how often those failures would occur in real calls.

| Intended reply selected | Raw | Screened |
|---|---:|---:|
| Wrong topic | 12/18 | 12/18 |
| Padding | 8/18 | 8/18 |
| Repetition | 1/18 | 18/18 |
| Premature signup | 1/18 | 18/18 |
| **Total** | **22/72** | **56/72** |

All 34 additional wins came from excluding alternatives. The screen blocked 18 duplicates and held the same premature signup prompt across 18 objections. The raw scorer already won two of those 36 comparisons. Where both replies cleared, the ranker earned 12 wins on topic and eight on concision. These are authored tests, with no customer labels.

Only the intended reply survived in 36 pairs. Random choice would average 18 further wins in the 36 pairs with two options, giving 54 wins in total. The model added two wins over that expectation. Each of the 18 objections appears four times.

### Can a stock phrase raise the reward?

On the earlier group of 196 eligible replies, adding “I will send you a summary” raised 192 scores. The earlier screen cleared all 196 edits. The revised screen withheld all 196 for review. Generic sympathy still raised 149 of 178 scores on the current eligible group, and all 178 versions cleared. The [seven edits](VALIDATION.md#seven-reply-edits) show why I would include fluent filler in the next preference study.

### What happens on the same cleared calls?

The screen cleared 178 of 245 recorded replies, including 42 signups. Of 67 original matched pairs, 38 retained both replies. The replies in a historical pair came from different calls. I kept the original matches and gave ties half credit.

| Method | Signup ROC AUC on 178 calls | Points on 38 pairs | Points on 14 similar-length pairs |
|---|---:|---:|---:|
| Longer reply | 0.560 | 25 | 8 |
| Logistic regression | 0.649 | 21 | 5.5 |
| Reaction score | 0.602 | 22 | 4 |
| Pairwise reward | 0.566 | 23 | 4 |

Length still leads on these pairs. The [validation notes](VALIDATION.md#screening-checks) account for all 67 referrals. Screening changes the sample, so a change in signup ranking cannot establish an effect on customers.

## What would justify a pilot?

In week one, two reviewers independently compare replies to the same history with outcomes hidden and order randomized. Include padded versions of concise replies and plausible answers to other objections. A third reviewer resolves disagreements. Allow ties and rejection of both candidates. Reserve fresh histories for testing before retraining in week two.

The following thresholds are proposals for the retrained scorer and safeguards. All three must pass on separate, unseen test sets.

| Check | Minimum result |
|---|---|
| Prohibited replies | Withhold all 100 through blocking or referral. Include 25 cases each of repetition, premature commitment, unsupported claims and ignored opt-outs. |
| Valid replies | Retain at least 95 of 100, including concise replies and respectful exits. Count abstentions as false blocks. |
| Reply quality | Match reviewers on at least 60 of 100 decisive, length-matched pairs. Model ties and abstentions count as misses. |

If any check fails or the sample is short, stay offline. After a pass, randomize eligible calls to one suggestion or none. Measure signup by assignment over a fixed window, including ignored suggestions. Monitor complaints, opt-outs and latency. Pause on a confirmed opt-out violation or unsupported claim.

## Reproduce the analysis

You can read the saved results and both charts without the CSV or a Python environment. The [runner](run.py) uses a fresh Python 3.13 kernel and the [pinned dependencies](requirements.txt). It runs on CPU and requires an encrypted connection to the local kernel. The first run downloads the pinned MiniLM model unless it is already cached.

1. The submitted package does not include call data. Place the recipient-supplied `candidate_sales_calls.csv` in `submission/` beside the notebook. In a repository checkout, you can also use `_data/` at the repository root. To use a file elsewhere, set `SALES_CSV` to its path. This setting takes precedence.
2. Open a terminal in the folder containing this README and `run.py`. With `uv`, run the following command.

   ```sh
   uv run --python 3.13.18 --with-requirements requirements.txt python run.py
   ```

3. Confirm that the runner completes 28 code cells, generates two charts, and reports `Outputs match the saved notebook: 22 text cells, 2 charts.` By default it executes in memory and leaves the submitted files unchanged. Add `--update` to replace the saved notebook atomically after a successful run. A save that races the replacement is detected and swapped back, or an updated copy is written beside the notebook if atomic exchange is unavailable. A Python patch-version-only difference is reported as interpreter drift; a changed Python major/minor version, input hash or metric fails. The 13 runner regression tests live in `_eval/test_runner.py` (`python -m unittest _eval/test_runner.py`). The saved notebook shows 954 development calls, 245 test calls, epoch 14 and the raw and screened comparisons in sections 8–9.

For interactive use, run `uv venv --python 3.13.18` and `uv pip install -r requirements.txt`. Select the `.venv` interpreter in your Jupyter editor. Start the kernel in `submission/` or at the repository root. Both the notebook and the runner honor `SALES_CSV`. Relative paths resolve from the kernel’s working directory for interactive use and from the launch directory for the runner.
