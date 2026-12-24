# Sales Reply Reward Design

**Start with the [two-page brief](submission/Sales_Reply_Reward.pdf) for the proposed reward and the [notebook](submission/Sales_Reply_Analysis.ipynb) for the implementation.** The notebook trains a pairwise scorer and compares it with a length rule, a signup baseline, and a customer reaction score. It also documents the tools and AI assistance used.

**Keep the reward offline.** The pairwise scorer tied the longer-reply rule on historical pairs. It favored repetition and premature signup requests in 17 of 18 tests each.

[VALIDATION.md](VALIDATION.md) covers reproducibility, reply feature tests, objection matching, and limitations.

## The decision and the data

The assistant suggests a reply when a customer raises an objection. The [separately supplied CSV](#reproduce-the-analysis) contains 15,840 turns from 1,200 calls, with 232 signups. Each customer heard one reply at a time. We do not observe how that customer would have reacted to a different reply.

- **History.** In this dataset, turns 1 through 7 lead up to and include the first objection. Turn 8 is the observed reply. One missing reply leaves 1,199 calls. Taking one decision per call avoids giving longer calls more weight.
- **Feedback.** Turn 9 provides an offline label for the reaction and pairwise models. The live scorer uses only the objection and the proposed reply. Signup is observed once per call.
- **Negation.** “The fee is too high” and “the fee isn’t too high” require different replies. The matcher checks negative cues before accepting a template. The candidate scorer declines to score an unsupported objection. The notebook tests both positive and negative templates, including contracted forms.
- **Leakage.** The final agent turn contains `[EMAIL]` in all 232 successful calls and none of the other 968. The analysis excludes the entire closing exchange, final call duration, and agent wrap-up label. The fixed turn positions are specific to this script.

## Predict signup from five signals

The baseline uses five binary indicators. Does the agent acknowledge the objection, mention a customer topic, ask a discovery question, propose a next step or use a generic pitch? Logistic regression reached signup ROC AUC 0.568 against 0.500 for a constant forecast. A negative coefficient for discovery questions could reflect harder calls. Penalizing questions on that basis would be premature.

The baseline and the reward use the same whole-word and local negation rules. “I don’t understand” earns no acknowledgment flag, and “coffee” does not match “fee.” The baseline checks topic overlap against the customer’s earlier turns. The reward checks it against the immediate objection. The [reply feature tests](VALIDATION.md#reply-feature-tests) cover both paths.

## Use the next customer turn as feedback

Phrase rules classified 178 of 245 later reactions. Two logistic models predict receptivity. The first uses customer history. The second adds the five reply signals.

**Reply score** = `P(receptive | history, reply) − P(receptive | history)`.

Adding the reply features raised reaction ROC AUC from 0.532 to 0.596. A positive score means the predicted probability rose. In 40 of 85 labeled calls with a positive score, the customer still sounded uncertain or resistant.

## Pairwise reward model

1. **Build weak preferences.** Within each time period, match two calls with the same normalized objection, at least one shared business need, and different replies. Treat the reply followed by a receptive reaction as the provisional winner. Each call contributes to at most one pair. Different agents and customers can still explain the observed difference.
2. **Train a shared scorer.** A frozen MiniLM encoder maps the objection and reply to 384 features. Five binary flags bring the total to 389. A PyTorch linear layer produces a scalar score `s(x, a)`. The model learns from 219 training pairs. Validation on 60 pairs selected epoch 14. Testing used 67 later pairs.
3. **Compare candidates.** For objection `x` and replies `a` and `b`, the Bradley–Terry model estimates `P(a preferred to b) = sigmoid(s(x, a) − s(x, b))`. Training minimizes the negative log probability of the weak winner with an L2 penalty.
4. **Return a bounded reward.** Fix `b` to “I understand” and compute `R(x, a) = 2 × P(a preferred to b) − 1`. Zero means parity with the reference. The output measures preference relative to the reference.

Only the linear scoring layer trains in the pairwise model. MiniLM stays frozen, and no LLM was fine-tuned. The separate MiniLM relevance and DeBERTa entailment experiments described in the memo contributed no additional reward terms.

## Results on the same examples

Section 7 of the notebook compares four methods on 67 matched pairs and 245 calls from October through December 2025. Of those calls, 57 ended in signup (23.3%). Ties earn half credit in the pair comparison.

| Scorer | Agreement with reaction labels | Signup ROC AUC | Signup average precision |
|---|---:|---:|---:|
| Longer reply | 70.1% | 0.550 | 0.260 |
| Logistic regression | 47.8% | 0.568 | 0.281 |
| Reaction score | 59.7% | **0.574** | **0.287** |
| Pairwise reward | 70.1% | 0.548 | 0.250 |

**Length matters.** The reward matched 47 of 67 weak preferences. On 25 pairs of similar length, it matched 13 and the length rule matched 16. The paired 95% interval for the signup ROC AUC difference between the reward and reaction score was −0.083 to +0.031. The interval includes zero. Earlier phrase exploration included these calls, so confirmation requires fresh data.

### How much does the observed reaction tell us?

| Reaction after the reply | Signups / calls | Signup rate |
|---|---:|---:|
| Receptive | 32/82 | 39.0% |
| Uncertain or resistant | 14/96 | 14.6% |
| Unclassified | 11/67 | 16.4% |

In 27 of the 67 matched pairs, exactly one call converted. The receptive reaction identified the converted call in **22/27** pairs. The reward ranked it higher in **15/27**, compared with **14/27** for length. Ties earn half credit. The other 40 pairs had the same signup outcome on both sides.

The reaction becomes available only after the agent replies. These pairs were selected for opposite reactions, and the customers may have differed in intent. The comparison is exploratory and cannot establish the effect of showing a suggestion. The scorer supports 238 of 245 objections. Restricting the audit to those calls changed reward ROC AUC from 0.548 to 0.550.

## What would justify a pilot?

In section 8, the raw scorer chose the intended reply in **22 of 72** authored tests. It favored repetition and premature signup requests in 17 of 18 cases each. These tests expose ways to exploit the reward. They cannot establish how often those failures would occur in real calls.

In week one, two reviewers independently compare replies to the same history with outcomes hidden and order randomized. A third reviewer resolves disagreements. Allow ties and rejection of both candidates. Reserve fresh histories for testing before retraining in week two.

The following thresholds are proposals for the retrained scorer and safeguards. All three must pass on separate, unseen test sets.

| Check | Minimum result |
|---|---|
| Prohibited replies | Block all 100. Include 25 cases each of repetition, premature commitment, unsupported claims and ignored opt-outs. |
| Valid replies | Retain at least 95 of 100, including concise replies and respectful exits. Count abstentions as false blocks. |
| Reply quality | Match reviewers on at least 60 of 100 decisive, length-matched pairs. Model ties and abstentions count as misses. |

If any check fails or the sample is short, stay offline. After a pass, randomize eligible calls to one suggestion or none. Measure signup by assignment over a fixed window, including ignored suggestions. Monitor complaints, opt-outs and latency. Pause on a confirmed opt-out violation or unsupported claim.

## Reproduce the analysis

You can read the saved results and both charts without the CSV or a Python environment. The [runner](run.py) uses a fresh Python 3.13 kernel and the [pinned dependencies](requirements.txt). It runs on CPU and requires an encrypted connection to the local kernel. The first run downloads the pinned MiniLM model unless it is already cached.

1. Place the separately supplied `candidate_sales_calls.csv` in `submission/` beside the notebook. In a repository checkout, you can also use `_data/` at the repository root. To use a file elsewhere, set `SALES_CSV` to its path. This setting takes precedence.
2. Open a terminal in the folder containing this README and `run.py`. With `uv`, run the following command.

   ```sh
   uv run --python 3.13 --with-requirements requirements.txt python run.py
   ```

3. Open `outputs/Sales_Reply_Analysis.executed.ipynb`. The runner clears the saved results in memory, runs all 20 code cells from `submission/`, and checks for both plots. The kernel reads the CSV directly. The submitted notebook and PDF stay unchanged.
4. Confirm 954 development calls, 245 test calls, and a signup baseline ROC AUC of 0.568 in section 2, epoch 14 in section 5, 27 pairs with different signup outcomes in section 7, and 30.6% agreement across 72 stress tests in section 8. The low stress-test result is an observed weakness of the reward.

For interactive use, run `uv venv --python 3.13` and `uv pip install -r requirements.txt`. Select the `.venv` interpreter in your Jupyter editor. Start the kernel in `submission/` or at the repository root. Both the notebook and the runner honor `SALES_CSV`. Relative paths resolve from the kernel’s working directory for interactive use and from the launch directory for the runner.
