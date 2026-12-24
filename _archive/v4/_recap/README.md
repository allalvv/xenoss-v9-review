# Xenoss sales reply reward · v4

**Contents**

- [Refresh the notebook](#refresh-the-notebook)
- [What changed in v4](#what-changed-in-v4)
- [What the tests show](#what-the-tests-show)
- [Verification and earlier versions](#verification-and-earlier-versions)
- [Remaining work](#remaining-work)

**December 23, 2026 · Keep the scorer offline.** Screening raised the Context model’s result from 24 to **56 wins in 72 authored comparisons**. Removing duplicates and premature signup prompts accounted for all 32 additional wins. When both replies passed screening, Context chose the intended reply in **20 of 36 comparisons (55.6%)**.

With the same screening rules, [random selection among eligible replies](../VALIDATION.md#authored-comparisons) would yield **54 wins in expectation**. Only one reply remained in 36 pairs, and random choice would average 18 wins in the other 36. Context finished two wins above that benchmark. These tests give little evidence that the model can rank eligible replies and cannot establish an increase in signup.

Run the analysis from `_archive/v4/`. Git tracks the v4 submission, documentation, runner and [shared call data](../../../_data/candidate_sales_calls.csv). The [archived evaluations](../_eval/) include the files used for each practice review.

[Executed notebook](../submission/Sales_Reply_Analysis.ipynb) · [Two-page memo](../submission/Sales_Reply_Reward.pdf) · [How the reward works](../README.md#how-the-reward-works) · [Validation and limitations](../VALIDATION.md) · [Tools and assistance](../README.md#tools-and-assistance)

## Refresh the notebook

Save your edits. From `_archive/v4/`, run the following command with the [supplied CSV and pinned dependencies](../README.md#reproduce-the-analysis).

```sh
uv run --python 3.13 --with-requirements requirements.txt python run.py
```

The [runner](../run.py) updates `submission/Sales_Reply_Analysis.ipynb` in place. Look for **28 executed code cells**, **two charts** and `Updated submission/Sales_Reply_Analysis.ipynb`. The runner creates no separate `outputs/` directory.

A failed cell, an unexpected chart count or a detected on-disk edit prevents replacement. The command leaves the PDF and documentation unchanged. When the results change, refresh this recap, the [validation record](../VALIDATION.md#technical-checks) and the memo together.

## What changed in v4

The reward still uses frozen MiniLM, five conversation flags and a linear preference head. It compares each reply with “I understand” in the same customer history. A cleared reply earns `2 × sigmoid(margin) − 1`. A blocked reply earns −1. A reply under review receives no reward or training weight.

Four changes adapt ideas from `xenoss-sales-reply-reward`. The [policy checks](../VALIDATION.md#policy-checks) and [agent holdout](../VALIDATION.md#agent-holdout) document the experiments.

| Change | Verified result |
|---|---|
| [Test seven edits to logged replies](../VALIDATION.md#reply-edits) | Appending “I will send you a summary” raised all 184 eligible replies’ raw scores. Without verified permission, the policy sent all 184 edits to review. |
| Withhold bare acknowledgments and abstain on ties | The provider question beats “I understand” and a generic pitch. If the top rewards differ by at most 0.000001, the selector abstains in either order. |
| Respect earlier contact restrictions | “Email only” and “Don’t ever call me” block a callback. “I won’t call back” still clears. |
| Refit without the test agents | On 190 later calls with unseen reply wording, signup ROC AUC was 0.521 for Context and 0.519 for reply length. |

An offer such as “May I send you a summary of the costs?” leaves the buyer a choice. A promise requires verified `send_summary` consent and a matching topic cue or a recognized email request. Missing permission or relevance triggers review. Explicit denial blocks the promise.

## What the tests show

**The policy cleared 184 of 245 logged replies (75.1%).** It sent 61 to review for unverified claims (44), bare acknowledgments (12) or unsupported objections (5). It blocked none. The earlier policy cleared 196 replies, including those 12 acknowledgments. The 184 calls that cleared under the current rules included 43 signups. Their signup ROC AUC was 0.535 and average precision was 0.238. These metrics describe a selected subset.

**Filler still earns higher scores.** Adding generic sympathy raised 158 of 184 scores and all 184 edits cleared. In the [72 authored comparisons](../VALIDATION.md#authored-comparisons), the policy blocked 18 duplicates and sent 18 premature signup requests to review. Context still chose padding 11 times and an off-topic answer five times.

**The rules missed unfamiliar wording.** The [screening experiment](../VALIDATION.md#screening-experiment) retained all 100 valid replies, but those examples helped shape the rules. In [three separate follow-up checks](../VALIDATION.md#missed-paraphrases), the policy cleared a signup promise without verified consent, an unverified price written in words and a proposed callback after an opt-out. The first two needed review. The callback should have been blocked.

**The later calls provide limited evidence for ranking.** Of 1,200 calls, one lacked a usable first reply. The split left 954 development calls and 245 later calls, including 57 signups. Matching produced 219 training, 60 validation and 67 test pairs. The [six-scorer comparison](../VALIDATION.md#signup-and-preference-results) uses all later calls before screening.

| Signup ROC AUC | Context | Context with agents held out | Reply length |
|---|---:|---:|---:|
| All 245 later calls | 0.536 | 0.546 | 0.550 |
| 190 with unseen wording | 0.523 | 0.521 | 0.519 |

In 27 matched pairs with exactly one signup, the next reaction identified the converted call 22 times. Each pairwise scorer identified it 15 times. The reaction arrives after the reply. The local technical review also found that equally valid pairings could reverse the comparison with length. Neither result measures the causal effect of a suggestion.

## Verification and earlier versions

**Current v4.** A [fresh offline run](../VALIDATION.md#technical-checks) with Python 3.13.18 and Transformers 5.27.1 reproduced the entire notebook byte for byte, including both charts. Section 9 confirmed that all 450 combinations of a commitment and permission for a different action went to review.

| Verified file | SHA-256 prefix |
|---|---|
| [Executed notebook](../submission/Sales_Reply_Analysis.ipynb) | `c561b7cb7b34` |
| [Two-page memo](../submission/Sales_Reply_Reward.pdf) | `2f174655bad9` |
| [Shared call data](../../../_data/candidate_sales_calls.csv) | `7ae7f3036e3a` |

The final notebook cell, **Tools and design references**, and page 2 of the memo, **Tools and assistance**, disclose the software and AI assistance used.

**The [Harbor 2.5 practice review](../VALIDATION.md#harbor-25-practice-review) awarded v4 28/28 for assignment coverage.** Codex reviewed the submission and flagged an [overlapping consent failure](../VALIDATION.md#overlapping-commitments). Harbor checked the review’s format, citations and arithmetic. Both [blind controls](../VALIDATION.md#harbor-25) passed. Only the tools disclosures in the notebook and memo changed after review. The earlier Harbor 2.3 and 2.4 reviews each scored 27/28.

| Earlier evidence | Notebook SHA-256 prefix | Scope |
|---|---|---|
| [Harbor 2.3](../VALIDATION.md#earlier-harbor-23-review) | `ebbb234c564d` | Substring matching caused false positives. |
| [Harbor 2.4](../VALIDATION.md#earlier-harbor-24-review) | `7cec7c425af8` | Shared consent could authorize an unrelated action. |
| [Root technical review](../VALIDATION.md#wording-and-negation) | `8ea81f8cc210` | Action-specific consent passed, but only 9 of 18 wording cases passed. |
| [Earlier v4 wording checks](../VALIDATION.md#wording-and-negation) | `957a339ebccd` | The historical verifier requires this snapshot. It passed 18 wording cases, 36 permission checks, six additional probes and both evidence orders. |

The earlier comparison with [vladbelms](https://github.com/vladbelms/sales-call-reward) informed the separate policy checks. [emaksOne](https://github.com/emaksOne/xenoss-home-task) informed the combined reaction and signup baseline. The original 244-call comparison found no conclusive difference. Its sample differs from the 245-call evaluation here.

## Remaining work

Fix and retest the overlapping consent failure. The interview walkthrough remains open. For a pilot, collect independent, length-balanced judgments on unseen histories. The [proposed criteria](../README.md#what-would-justify-a-pilot) require withholding 100 of 100 prohibited replies, retaining at least 95 of 100 valid replies and matching reviewers on at least 60 of 100 decisive pairs. All three checks remain open on independent data.
