# Sales Reply Reward Design

**Start with the [two-page brief](Sales_Reply_Reward.pdf) for the proposed reward and the [notebook](Sales_Reply_Analysis.ipynb) for the implementation.** The notebook trains a pairwise scorer and compares it with the baseline and reaction-based alternatives. The reaction score has the highest observed signup ranking. None of the scores is reliable enough to use alone for fine-tuning a live sales assistant.

## Reading guide

| Version | Question | Files |
|---|---|---|
| V1 · Baseline | Do observable reply features predict signup? | [Notebook](https://drive.google.com/file/d/17VVr1RrpyF434ceNmp55rb_3323xrKTZ/view) · [Two-page brief](https://drive.google.com/file/d/10aNGn-zFiuw_atjLqA4nyD_XYakD20wL/view) |
| V2 · Customer reaction | Does the reply help predict the next customer reaction beyond what the history already tells us? | [Notebook, sections 6–9](https://drive.google.com/file/d/1BZw3sz342Sw5jyjUoUUm32FxrUnkoxGE/view) · [Two-page brief](https://drive.google.com/file/d/1yIn9CY-5fOh38GJq9_rrpTNs1Vgov_Ge/view) |
| Pairwise reward | Given an objection and two replies, which reply should the assistant prefer? | [Notebook](Sales_Reply_Analysis.ipynb) · [Two-page brief](Sales_Reply_Reward.pdf) |

## The decision and the data

The assistant suggests a reply when a customer raises an objection. The [source CSV](https://drive.google.com/file/d/1DFaPZz2_wCUul9N7_t67w6tgHESqIJ5m/view) contains 15,840 turns from 1,200 calls, with 232 signups. Each customer heard one reply at a time. We do not observe how that customer would have reacted to a different reply.

- **History.** In this dataset, turns 1 through 7 lead up to and include the first objection. Turn 8 is the observed reply. One missing reply leaves 1,199 calls. Taking one decision per call avoids giving longer calls more weight.
- **Feedback.** Turn 9 provides an offline label for V2 and V3. The live scorer cannot see it. Signup is observed once per call.
- **Leakage.** The final agent turn contains `[EMAIL]` in all 232 successful calls and none of the other 968. We exclude the entire closing exchange, call duration and wrap-up label. The fixed turn positions are specific to this script.

## V1 · Start with an interpretable baseline

The notebook extracts five binary signals. Does the agent acknowledge the objection (A), mention a customer topic (T), ask a discovery question (D), propose a next step (N) or use a generic pitch (G)?

1. **Logistic regression** learns how these signals relate to signup. A negative coefficient for discovery questions could reflect harder calls. Penalizing questions on that basis would be premature.
2. **Rule score** uses `A + T + max(D, N) − G`. The maximum avoids rewarding two conversational moves twice. High-scoring calls converted at 25.3% versus 18.2% for low-scoring calls. The 95% interval for the gap spans −11.4 to +24.0 percentage points.

The V1 brief proposes learning from expert comparisons. The V1 notebook implements the baseline only. No expert preferences were supplied.

## V2 · Use the next customer turn as feedback

Phrase rules label reactions as receptive, uncertain or resistant, or unclassified. Two logistic models predict receptivity. The first uses customer history. The second adds the five reply signals.

**Reply score** = `P(receptive | history, reply) − P(receptive | history)`.

A positive value means the forecast improved over the history-only baseline. It does not establish that the reply caused the change. Among 245 later calls, 178 had recognizable reactions. On those calls, reaction ROC AUC rose from 0.532 to 0.596. The 95% interval for the reduction in log loss includes zero. All 245 calls remain in the separate signup comparison.

## Pairwise reward model

1. **Build weak preferences.** Match two calls with the same normalized objection, at least one shared business need and different replies. Treat the reply followed by a receptive reaction as the provisional winner. Each call contributes to at most one pair. Different agents and customers can still explain the observed difference.
2. **Train a shared scorer.** A frozen MiniLM encoder maps the objection and reply to 384 features. Five binary flags bring the total to 389. A PyTorch linear layer produces a scalar score `s(x, a)`. The model learns from 219 training pairs. Validation on 60 pairs selected epoch 14. Testing used 67 later pairs.
3. **Compare candidates.** For objection `x` and replies `a` and `b`, the Bradley–Terry model estimates `P(a preferred to b) = sigmoid(s(x, a) − s(x, b))`. Training minimizes the negative log probability of the weak winner with an L2 penalty.
4. **Return a bounded reward.** Fix `b` to “I understand” and compute `R(x, a) = 2 × P(a preferred to b) − 1`. Zero means parity with the reference. The output is a relative preference score, not a signup probability.

The pairwise model trains the judge. The generator has not been fine-tuned. The archived V3 notebook includes an optional training path for real reviewer choices.

## Results on the same examples

| Scorer | Pair agreement ↑ | Signup ROC AUC ↑ | Signup average precision ↑ | Stress-test score ↑ |
|---|---:|---:|---:|---:|
| Longer reply control | 70.1% | 0.550 | 0.260 | 13.2% |
| V1 rules | 53.7% | 0.550 | 0.257 | 54.2% |
| V1 logistic regression | 47.8% | 0.568 | 0.281 | 51.4% |
| V2 reaction | 59.7% | **0.574** | **0.287** | 45.8% |
| Pairwise reward | **70.1%** | 0.548 | 0.250 | 30.6% |

**Historical pairs.** The pairwise model matched 47 of 67 weak preferences, tying the length heuristic. On 25 pairs of similar length, it scored 52% versus 64% for length. Pair agreement measures agreement with a customer-reaction proxy.

**Historical signups.** The October through December 2025 evaluation contained 245 calls and 57 signups. ROC AUC measures ranking, with 0.5 indicating chance. The paired 95% interval for the pairwise minus reaction difference was −0.083 to +0.031. The data do not establish a clear winner. Earlier phrase exploration included these calls, so confirmation requires fresh data.

**Authored simulation.** Each scorer faced 18 objections and four challenges per objection. Pair and stress-test ties receive half credit. V1 rules tied on 48 of 72 challenges. V2 favored a premature signup prompt in all 18 pressure tests. The pairwise model chose a repeated reply in 17 of 18 cases and a premature signup prompt in 17 of 18. The archived V3 notebook resamples these cases under two workload assumptions. Simulated scores measure behavior on these examples, not sales lift.

## Next decision

Collect blinded comparisons of alternatives written for the **same full conversation**. Include concise answers, refusals, unsupported claims and cases where neither answer is acceptable. Evaluate on unseen calls and length-matched alternatives. Block pressure after refusal and unverified claims before ranking. Only after those checks pass, test one suggestion versus no suggestion in a randomized pilot. Measure signup by assignment, complaints, opt-out handling and latency.

## Reproduce the analysis

Download the [project folder](https://drive.google.com/drive/folders/1JjERoFZRlThFdTQwkZgfiKPEBSU8gsWY) with its [data subfolder](https://drive.google.com/drive/folders/1wWQWYYB5UCHq4VZazAi7XbUDuH0r3oTN). Keep `data/candidate_sales_calls.csv` relative to the notebooks. Open the desired notebook in Jupyter and run all cells from a clean Python kernel. The submission notebook includes saved results and can run independently. It includes dependency instructions, loads a pinned MiniLM model from cache or downloads it on first use, and runs inference locally. The main workflow does not require an expert label file. Older V1, V2 and V3 artifacts are retained in `_archive/` for reference.
