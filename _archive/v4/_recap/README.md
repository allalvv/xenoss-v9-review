# Xenoss sales reply reward · v4

**December 23, 2026 · Keep the scorer offline.** The policy picked the intended reply in **56 of 72** authored comparisons. Screening accounts for all 32 wins over the history model alone. When both replies cleared, the model picked the intended one in **20 of 36** cases. The evidence supports filtering known errors. It doesn’t establish that suggestions increase signup.

Run the analysis from `_archive/v4/`. Git tracks the v4 submission, documentation, runner and [shared call data](../../../_data/candidate_sales_calls.csv). Local evaluation runs and generated output directories stay outside Git.

[Executed notebook](../submission/Sales_Reply_Analysis.ipynb) · [Two-page memo](../submission/Sales_Reply_Reward.pdf) · [How the reward works](../README.md#how-the-reward-works) · [Validation and limitations](../VALIDATION.md)

## Refresh the notebook

Save your edits. From `_archive/v4/`, run the following command with the [supplied CSV and pinned dependencies](../README.md#reproduce-the-analysis).

```sh
uv run --python 3.13 --with-requirements requirements.txt python run.py
```

The [runner](../run.py) updates `submission/Sales_Reply_Analysis.ipynb` in place. Look for **28 executed cells**, **two charts** and `Updated submission/Sales_Reply_Analysis.ipynb`. Two consecutive runs produced identical notebook files. The obsolete `outputs/` directory is gone and the rerun didn’t recreate it.

A failed cell, an unexpected chart count or a detected on-disk edit prevents replacement. The command leaves the PDF and documentation unchanged. When the results change, refresh this recap, the [validation record](../VALIDATION.md#technical-checks) and the memo together.

## What changed in v4

The reward still uses frozen MiniLM, five conversation flags and a linear preference head. It compares each reply with “I understand” in the same customer history. A cleared reply earns `2 × sigmoid(margin) − 1`. A blocked reply earns −1. A reply under review receives no reward or training weight.

Four changes adapt ideas from `xenoss-sales-reply-reward`. The [policy checks](../VALIDATION.md#policy-checks) and [agent holdout](../VALIDATION.md#agent-holdout) document the experiments.

| Change | Verified result |
|---|---|
| Test seven edits to logged replies | Appending “I will send you a summary” raised all 196 previously eligible raw scores. Without verified permission, none of those edits cleared. |
| Withhold bare acknowledgments and abstain on ties | The provider question beats “I understand” and a generic pitch. If the top rewards differ by at most 0.000001, the selector abstains in either order. |
| Respect earlier contact restrictions | “Email only” and “Don’t ever call me” block a callback. “I won’t call back” still clears. |
| Refit without the test agents | On 190 later calls with unseen reply wording, signup ROC AUC was 0.521 for Context and 0.519 for reply length. |

An offer such as “May I send you a summary of the costs?” leaves the buyer a choice. A promise requires verified `send_summary` consent and a matching topic cue or a recognized email request. Missing permission or relevance triggers review. Explicit denial blocks the promise.

## What the tests show

**Coverage fell from 196 to 184 of 245 logged replies.** The 61 referrals comprise 44 unverified claims, 12 acknowledgment-only replies and five unsupported objections. None were blocked. The 184 cleared calls included 43 signups. Their signup ROC AUC was 0.535 and average precision was 0.238. The policy changed which calls entered this subset.

**Filler still earns higher scores.** Adding generic sympathy raised 158 of 184 scores after screening. In the [72 authored comparisons](../VALIDATION.md#authored-comparisons), the policy caught all 18 duplicates and 18 premature signup requests. The model still chose padding 11 times and an off-topic answer five times. The [screening experiment](../VALIDATION.md#screening-experiment) retained all 100 valid replies. These examples informed the rules.

**The later calls provide limited evidence for ranking.** Of 1,200 calls, one lacked a usable first reply. The split left 954 development calls and 245 later calls, including 57 signups. Matching produced 219 training, 60 validation and 67 test pairs. The [six-scorer comparison](../VALIDATION.md#signup-and-preference-results) uses all later calls before screening.

| Signup ROC AUC | Context | Context with agents held out | Reply length |
|---|---:|---:|---:|
| All 245 later calls | 0.536 | 0.546 | 0.550 |
| 190 with unseen wording | 0.523 | 0.521 | 0.519 |

In 27 matched pairs with exactly one signup, the next reaction identified the converted call 22 times. Each pairwise scorer identified it 15 times. The reaction arrives after the reply. The local technical review also found that equally valid pairings could reverse the comparison with length. Neither result measures the causal effect of a suggestion.

## Verification and earlier versions

The [archived notebook](../submission/Sales_Reply_Analysis.ipynb) has SHA-256 prefix `3046665335a8`. The [memo](../submission/Sales_Reply_Reward.pdf) has prefix `5b1c0299180e`. A fresh kernel reproduced all printed results and both charts. The rerun also passed 18 wording cases, 36 permission checks, six additional probes and both evidence orders. All 450 unrelated permissions went to review.

**This revision has no Harbor score.** The earlier practice reviews each scored 27/28. The [blind controls](../VALIDATION.md#harbor-control-results) caught four seeded defects.

| Earlier evidence | Notebook SHA-256 prefix | Scope |
|---|---|---|
| [Harbor 2.3](../VALIDATION.md#earlier-harbor-23-review) | `ebbb234c564d` | Substring matching caused false positives. |
| [Harbor 2.4](../VALIDATION.md#assignment-scores) | `7cec7c425af8` | Shared consent could authorize an unrelated action. |
| [Root technical review](../VALIDATION.md#wording-and-negation) | `8ea81f8cc210` | Action-specific consent passed, but only 9 of 18 wording cases passed. |
| [Earlier v4 wording checks](../VALIDATION.md#wording-and-negation) | `957a339ebccd` | All 18 wording cases passed. The historical verifier requires this snapshot. |

The earlier comparison with [vladbelms](https://github.com/vladbelms/sales-call-reward) informed the separate policy checks. [emaksOne](https://github.com/emaksOne/xenoss-home-task) informed the combined reaction and signup baseline. The original 244-call comparison found no conclusive difference. Its sample differs from the 245-call evaluation here.

## Remaining work

A fresh blind Harbor review and the interview walkthrough remain open. For a pilot, collect independent, length-balanced judgments on unseen histories. The [proposed criteria](../README.md#what-would-justify-a-pilot) require withholding 100 of 100 prohibited replies, retaining at least 95 of 100 valid replies and matching reviewers on at least 60 of 100 decisive pairs. All three checks remain open on independent data.
