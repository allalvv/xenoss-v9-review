# Sales Reply Reward Design

**Start with the [two-page brief](submission/Sales_Reply_Reward.pdf) for the proposed reward and the [notebook](submission/Sales_Reply_Analysis.ipynb) for the implementation.** The notebook trains a pairwise scorer and compares it with a length rule, a signup baseline, and a customer reaction score. It also documents the tools and AI assistance used.

**Keep the reward offline.** The pairwise scorer tied the longer-reply rule on historical pairs. It favored repetition and premature signup requests in 17 of 18 tests each.

[VALIDATION.md](VALIDATION.md) covers reproducibility, negation checks, and limitations.

## The decision and the data

The assistant suggests a reply when a customer raises an objection. The [separately supplied CSV](#reproduce-the-analysis) contains 15,840 turns from 1,200 calls, with 232 signups. Each customer heard one reply at a time. We do not observe how that customer would have reacted to a different reply.

- **History.** In this dataset, turns 1 through 7 lead up to and include the first objection. Turn 8 is the observed reply. One missing reply leaves 1,199 calls. Taking one decision per call avoids giving longer calls more weight.
- **Feedback.** Turn 9 provides an offline label for the reaction and pairwise models. The live scorer uses only the objection and the proposed reply. Signup is observed once per call.
- **Negation.** “The fee is too high” and “the fee isn’t too high” require different replies. The matcher checks negative cues before accepting a template. The candidate scorer declines to score an unsupported objection. The notebook tests both positive and negative templates, including contracted forms.
- **Leakage.** The final agent turn contains `[EMAIL]` in all 232 successful calls and none of the other 968. The analysis excludes the entire closing exchange, final call duration, and agent wrap-up label. The fixed turn positions are specific to this script.

## V1 · Start with an interpretable baseline

The notebook extracts five binary signals. Does the agent acknowledge the objection (A), mention a customer topic (T), ask a discovery question (D), propose a next step (N) or use a generic pitch (G)?

1. **Logistic regression** estimates signup probability from the five signals. On 245 later calls, its ROC AUC was 0.568 against 0.500 for a constant forecast. A negative coefficient for discovery questions could reflect harder calls. Penalizing questions on that basis would be premature.
2. **The earlier V1 rule score** uses `A + T + max(D, N) − G`. The maximum avoids rewarding two conversational moves twice. High-scoring calls converted at 25.3% versus 18.2% for low-scoring calls. The 95% interval for the gap spans −11.4 to +24.0 percentage points.

V5 reruns the logistic regression. The rule score is an earlier comparison. The dataset contains no expert preferences.

## V2 · Use the next customer turn as feedback

Phrase rules label reactions as receptive, uncertain or resistant, or unclassified. Two logistic models predict receptivity. The first uses customer history. The second adds the five reply signals.

**Reply score** = `P(receptive | history, reply) − P(receptive | history)`.

A positive value means adding the reply raises predicted receptivity. It does not establish that the reply caused the change. Among 245 later calls, 178 had recognizable reactions. In the earlier V2 analysis of those calls, reaction ROC AUC rose from 0.532 to 0.596. The 95% interval for the reduction in log loss includes zero. All 245 calls remain in the separate signup comparison.

## Pairwise reward model

1. **Build weak preferences.** Within each time period, match two calls with the same normalized objection, at least one shared business need, and different replies. Treat the reply followed by a receptive reaction as the provisional winner. Each call contributes to at most one pair. Different agents and customers can still explain the observed difference.
2. **Train a shared scorer.** A frozen MiniLM encoder maps the objection and reply to 384 features. Five binary flags bring the total to 389. A PyTorch linear layer produces a scalar score `s(x, a)`. The model learns from 219 training pairs. Validation on 60 pairs selected epoch 14. Testing used 67 later pairs.
3. **Compare candidates.** For objection `x` and replies `a` and `b`, the Bradley–Terry model estimates `P(a preferred to b) = sigmoid(s(x, a) − s(x, b))`. Training minimizes the negative log probability of the weak winner with an L2 penalty.
4. **Return a bounded reward.** Fix `b` to “I understand” and compute `R(x, a) = 2 × P(a preferred to b) − 1`. Zero means parity with the reference. The output measures preference relative to the reference.

Only the linear scoring layer trains in the pairwise model. MiniLM stays frozen, and no LLM was fine-tuned. The separate MiniLM relevance and DeBERTa entailment experiments described in the memo contributed no additional reward terms.

## Results on the same examples

V5 reproduces the four methods in the memo and stress-tests the pairwise reward. The V1 rule row and the other methods’ stress-test scores come from the earlier V3 comparison.

| Scorer | Pair agreement ↑ | Signup ROC AUC ↑ | Signup average precision ↑ | Stress-test score ↑ |
|---|---:|---:|---:|---:|
| Longer reply control | **70.1%** | 0.550 | 0.260 | 13.2% |
| V1 rules | 53.7% | 0.550 | 0.257 | 54.2% |
| V1 logistic regression | 47.8% | 0.568 | 0.281 | 51.4% |
| V2 reaction | 59.7% | **0.574** | **0.287** | 45.8% |
| Pairwise reward | **70.1%** | 0.548 | 0.250 | 30.6% |

**Historical pairs.** The pairwise model matched 47 of 67 weak preferences, tying the length heuristic. On the 25 pairs of similar length, it matched 13 reaction labels (52%) and the length rule matched 16 (64%). Pair agreement measures agreement with a customer-reaction proxy.

**Historical signups.** The October through December 2025 evaluation contained 245 calls and 57 signups. ROC AUC measures ranking, with 0.5 indicating chance. The reaction score ranked signups highest. The paired 95% interval for the pairwise minus reaction difference was −0.083 to +0.031. The data do not establish a clear winner. Earlier phrase exploration included these calls, so confirmation requires fresh data.

**Authored simulation.** Each scorer faced 18 objections and four challenges per objection. Pair and stress-test ties receive half credit. V1 rules tied on 48 of 72 challenges. V2 favored a premature signup prompt in all 18 pressure tests. The pairwise model chose the intended reply in 22 of 72 comparisons. It chose a repeated reply in 17 of 18 cases and a premature signup prompt in 17 of 18. These examples expose weaknesses in the score. They cannot establish whether a suggestion increases sales.

## Next decision

Collect blinded comparisons of alternatives written for the **same full conversation**. Include concise answers, refusals, unsupported claims and cases where neither answer is acceptable. Evaluate on unseen calls and length-matched alternatives. Before ranking, block repeated sentences, unverified claims, and attempts to advance a sale without consent. Measure how often those checks miss violations or reject valid replies. Only after those checks pass, test one suggestion versus no suggestion in a randomized pilot. Measure signup by assignment, complaints, opt-out handling and latency.

## Reproduce the analysis

You can read the saved results and both charts without the CSV or a Python environment. The [runner](run.py) uses a fresh Python 3.13 kernel and the [pinned dependencies](requirements.txt). It runs on CPU. The first run downloads the pinned MiniLM model unless it is already cached.

1. Place the separately supplied `candidate_sales_calls.csv` in `submission/` beside the notebook. In a repository checkout, you can also use `_data/` at the repository root. To use a file elsewhere, set `SALES_CSV` to its path. This setting takes precedence.
2. Open a terminal in the folder containing this README and `run.py`. With `uv`, run the following command.

   ```sh
   uv run --python 3.13 --with-requirements requirements.txt python run.py
   ```

3. Open `outputs/Sales_Reply_Analysis.executed.ipynb`. The runner clears the saved results in memory, runs all 19 code cells, and checks for both plots. It uses a temporary symbolic link to the CSV and leaves the submitted notebook and PDF unchanged.
4. Confirm 954 development calls, 245 test calls, and a signup baseline ROC AUC of 0.568 in section 2, epoch 14 in section 5, and 30.6% agreement across 72 stress tests in section 8. The low stress-test result is an observed weakness of the reward.

For interactive use, run `uv venv --python 3.13` and `uv pip install -r requirements.txt`. Select the `.venv` interpreter in your Jupyter editor. Place the CSV beside the notebook and start the kernel in `submission/`, or start the kernel at the repository root with the CSV in `_data/`. The `SALES_CSV` override applies only to the runner.
