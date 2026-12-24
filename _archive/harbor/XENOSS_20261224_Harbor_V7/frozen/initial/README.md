# V7 feasibility experiment

**Retain V6 as the offline comparison point.** Fitting the weights raises the observed signup AUC. The improvement disappears when evaluation agents are excluded from training, and adding a stock acknowledgment can raise the score. This directory contains an experiment only. It does not replace the V6 submission.

[Protocol](Protocol.md) · [Experiment](experiment.py) · [Full results](results.json)

## Question and method

Does the V5 preference margin add information beyond V6's four reply flags? For each of 954 earlier calls, train the pairwise model without the call's agent. Rematch the remaining calls and select the checkpoint without that agent. Fit a logistic signup model to the four flags and this out-of-fold margin. For later calls use the V5 head trained and selected on all development agents. Only earlier data enter fitting. The later period and the panel were already examined during design.

The proposed raw reward is σ(b + β·f + γm) − σ(b). The reference has zero flags and zero margin. Here m is the V5 pairwise score difference against “I understand” for the same objection. Each slope is fitted. The estimated coefficients are +0.1005 for topic, −0.3623 for discovery, −0.1125 for the next step, −0.1429 for pitch and +0.2459 for the preference margin. Scales differ, so comparing coefficient magnitude alone is misleading. The earlier optimization settings and regularization, five cross-fitting folds, V6 permission rules, priorities and tie tolerance remain design choices.

## Measured results

| Score | AUC on 245 | AP | AUC on the same 167 eligible calls | AUC with test agents excluded | Selector wins on 35 agreed pairs |
|---|---:|---:|---:|---:|---:|
| V5 preference | 0.548 | 0.250 | 0.573 | 0.558 | — |
| V6 flags | 0.564 | 0.262 | 0.652 | 0.567 | 20 |
| Flags and V5 margin | 0.577 | 0.285 | 0.649 | 0.549 | 20 |
| Flags and embedding difference | 0.574 | 0.272 | 0.649 | 0.589 | 17 |
| Flags, embedding difference and V5 margin | 0.575 | 0.273 | 0.649 | 0.577 | 17 |
| Original five-flag baseline | 0.573 | 0.275 | 0.662 | 0.569 | — |

The estimated AUC gain over V6 is 0.0129 with a paired 95% call-bootstrap interval of −0.0310 to +0.0560. Resampling calls does not correct for revisiting this test period. The raw margin combination improved weak-label agreement from 35 to 37 points out of 67. V5 scored 47. The combined score won 18 of 35 agreed fictional choices before priorities. The full selector matched V6 at 20, or 19 of 34 excluding one reused answer. The agent check uses nested folds across both model stages. It is an alternative evaluation, not a second independent sample.

Adding “I understand” raised 147 of 167 otherwise eligible scores. Filler raised 90, and an exact trailing echo raised 104 of the 161 that remained clear. None of these edits increased V6's scalar. V6's preference for unpadded replies still operates at selection time. Every guarantee edit was referred or blocked. Focused consent and selection checks passed. The experiment reuses the V6 screen and has no separate Harbor grade.

A stronger candidate would need to preserve the wording invariances and outperform the simple baseline on fresh calls with unseen agents. A positive coefficient on the pairwise margin alone is insufficient evidence for promotion.

## Reproduce locally

From this directory with the pinned V6 CPU dependencies and MiniLM snapshot cached, run the command below. It checks the sibling V6 notebook hash and reads the shared CSV. It updates only results.json.

```sh
HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 MPLBACKEND=Agg uv run --offline --python 3.13.18 --with-requirements ../v6/requirements.txt python -B experiment.py
```
