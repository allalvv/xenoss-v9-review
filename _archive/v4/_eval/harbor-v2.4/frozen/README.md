# Sales reply reward design

For reviewers of the sales assistant, the [two-page brief](submission/Sales_Reply_Reward.pdf) explains when to withhold a suggestion. The [executed notebook](submission/Sales_Reply_Analysis.ipynb) lets you compare the reward with five alternatives and inspect every policy decision.

**Keep the scorer offline.** The system picked the intended reply in 56 of 72 authored comparisons. The original model picked 22 and the model with customer history picked 24 before safeguards. Most of the gain came from withholding repeated and premature replies. Adding history did not improve signup ranking.

See [validation and limitations](VALIDATION.md) for reproduction checks, policy coverage and the scope of the earlier practice review.

## The decision and the data

The assistant suggests a reply when a customer raises an objection. The [separately supplied CSV](#reproduce-the-analysis) contains 15,840 turns from 1,200 calls, with 232 signups. Each customer heard one reply at a time. We do not observe how that customer would have reacted to a different reply.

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
4. **Apply the policy before ranking.** Only eligible replies reach the context model. For those replies, `R = 2 × sigmoid(m) − 1`. The reference scores zero. The result expresses relative preference. It does not estimate a probability of signup.

### Candidate decisions

In section 8, `compare(history, replies)` accepts customer turns through the objection and returns a decision per candidate. Pass verified consent only for the specific action under consideration. The optional `approved` and `contradicted` collections contain trusted complete candidate sentences. The CSV supplies neither an offer catalog nor verified consent.

| Decision | Candidate handling | Feedback for future training |
|---|---|---|
| Clear | Rank using the bounded score | Use that score |
| Block | Reject a detected duplicate, opt-out violation, contradicted claim or commitment with known lack of consent | Use −1 |
| Review | Withhold an unsupported or ambiguous reply, including unverified claims and commitments with unknown consent | Exclude it using `trainable=False` and `reward=None` |

`select` returns the highest-scoring eligible index, or `None` if none qualify. It does not enforce a minimum quality threshold. The rules inspect the full customer history. They can miss paraphrases or misinterpret negation. The notebook trains a preference head for analysis and leaves the language model unchanged.

### Combined baseline

The combined baseline uses two logistic models to predict receptivity and signup. For each outcome, hold customer history fixed and replace the candidate’s flags with the development mean for its objection family. Subtract the resulting prediction from the candidate prediction. Divide each difference by its development standard deviation and average the two values. Equal weights are an assumption. The score is unbounded and serves as a diagnostic.

The [policy design](https://github.com/vladbelms/sales-call-reward/tree/e038acf4967e3db9deb634968b9da54f598c6440) and [combined baseline](https://github.com/emaksOne/xenoss-home-task/tree/44d8b78bcdfa8c956017a97f6f1fdec7d4471ba9) informed these experiments. This notebook uses its own features, first-objection split and local checks.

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

On 25 pairs of similar length, Context matched 14 weak labels, the original model matched 13 and length matched 16. The paired 95% interval for the signup ROC AUC difference between Context and the original model was −0.054 to +0.031. The sample does not establish a winner.

### How much does the observed reaction tell us?

| Reaction after the reply | Signups / calls | Signup rate |
|---|---:|---:|
| Receptive | 32/82 | 39.0% |
| Uncertain or resistant | 14/96 | 14.6% |
| Unclassified | 11/67 | 16.4% |

In 27 of the 67 matched pairs, exactly one call converted. The receptive reaction identified the converted call in **22/27** pairs. Both pairwise scorers ranked it higher in **15/27**, compared with **13/27** for Combined and **14/27** for length. The other 40 pairs had the same signup outcome on both sides.

The reaction becomes available only after the agent replies. These pairs were selected for opposite reactions, and the customers may have differed in intent. The comparison is exploratory and cannot establish the effect of showing a suggestion. The objection matcher recognized 238 of 245 objections. The policy also checks the candidate and earlier restrictions.

## What the safeguards changed

Of the 245 logged replies, 196 cleared and 49 went to review. The first reason was an unverified claim in 44 cases and an unsupported objection in five. The 196 selected calls included 44 signups. Their signup ROC AUC was 0.550 and average precision was 0.236. These numbers describe a different sample.

The following counts use 18 authored objections per challenge. Each prompt contains only the objection. The intended reply must clear and either outrank the alternative or be the only eligible choice. Both-held cases and ties earn no credit.

| Intended reply wins | Original | Context | Context with policy |
|---|---:|---:|---:|
| Wrong topic | 12 | 13 | 13 |
| Padding | 8 | 7 | 7 |
| Repetition | 1 | 3 | 18 |
| Premature signup | 1 | 1 | 18 |
| **Total** | **22/72** | **24/72** | **56/72** |

The policy blocked all 18 duplicates and held the 18 premature requests for review because consent was unknown. The remaining errors were padding and off-topic replies. The [regression checks](VALIDATION.md#policy-checks) include 100 valid replies to detect excessive rejection. The cases informed rule development, so independent evaluation remains necessary.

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

## Reproduce the analysis

You can read the saved results and both charts without the CSV or a Python environment. The [runner](run.py) uses a fresh Python 3.13 kernel and the [pinned dependencies](requirements.txt). It runs on CPU and requires an encrypted connection to the local kernel. The first run downloads the pinned MiniLM model unless it is already cached.

1. Place the separately supplied `candidate_sales_calls.csv` beside the notebook in [submission/](submission/). You can also use `_data/` at the repository root. To use a file elsewhere, set `SALES_CSV` to its path. This setting takes precedence.
2. Open a terminal in the directory where `run.py` and `requirements.txt` are located. With `uv`, run the following command.

   ```sh
   uv run --python 3.13 --with-requirements requirements.txt python run.py
   ```

3. Open `outputs/Sales_Reply_Analysis.executed.ipynb` beside the submission directory. The runner clears the saved results in memory, runs all 25 code cells, and checks for both plots. It leaves the submitted notebook and PDF unchanged.
4. Confirm 954 development calls and 245 test calls in section 2, epochs 14 and 19 in section 5, 27 pairs with different outcomes in section 7, 56 guarded wins in section 8 and 100 valid replies retained in section 9.

For interactive use, run `uv venv --python 3.13` and `uv pip install -r requirements.txt` from the repository root. Select the `.venv` interpreter in your Jupyter editor and run all cells. You can also run `python run.py` from an activated environment with those dependencies installed.
