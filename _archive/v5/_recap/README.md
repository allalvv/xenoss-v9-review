# Xenoss sales reply reward · V5

**Keep the scorer offline.** The policy removed 18 duplicates and 18 premature signup requests. Intended selections rose from 22 to 56 of 72 authored comparisons. All 34 additional wins came from these exclusions. Random choice after screening would average 54 wins. With both replies eligible, the model chose the intended reply in 20 of 36 cases (55.6%), two wins above the 18/36 expected by chance. The 36 comparisons reuse 18 objections, so the independence-based 95% interval 39.6%–70.5% is illustrative.

[Two-page brief](../submission/Sales_Reply_Reward.pdf) · [Executed notebook](../submission/Sales_Reply_Analysis.ipynb) · [README](../README.md) · [Validation](../VALIDATION.md)

**Contents**

- [What changed](#what-changed)
- [What the evidence supports](#what-the-evidence-supports)
  - [Gaming the reward](#gaming-the-reward)
  - [Sensitivity to agent and matching](#sensitivity-to-agent-and-matching)
- [Reproduction](#reproduction)
- [Blind review](#blind-review)
- [Submission and remaining work](#submission-and-remaining-work)

## What changed

**Shared delivery verbs.** The previous screen split a reply at “and” and missed the second document. It now checks the intact sentence for documents sharing a verb. Both permissions must be present in either order. The original, complete wording must still be authorized. The learned score uses the original candidate.

The learned reward still compares each proposed reply with “I understand” for the same objection. It uses frozen MiniLM embeddings, five binary signals and a linear head. A receptive next turn supplies the weak preference. Signup trains the logistic baseline and provides an outcome check. No LLM was fine-tuned.

- **Screening.** A promised summary requires action-specific permission, exact wording and a relevant topic or recognized email request. Offers can clear. Review bare acknowledgments except for respectful exits. Abstain on tied leaders within 0.000001.
- **Regression cases.** Check signup promises, prices written in words, passive charges and earlier contact restrictions such as “Email only.” Preserve the payment and withdrawal protections. All 180 trial and withdrawal cases passed, as did 450 unrelated-permission checks and 600 checks for changed wording.
- **Evaluation.** Compare seven edits, calculate random selection after screening, qualify the 20/36 chance interval as illustrative under independence, add a descriptive calibration check on the 60 validation pairs (Brier 0.176, log loss 0.534; chance 0.250 and 0.693), refit with agents held out and bound sensitivity to alternative matches. The AI disclosures include GitHub Copilot App. The notebook and memo lead with the offline decision. The guides now have linked contents.

## What the evidence supports

### Gaming the reward

The revised policy cleared 178 of 245 historical replies (72.7%) and referred 67. The original 196 included 12 bare acknowledgments and six replies that now require summary consent. The retained group included 42 signups. On this selected subset the reward had signup ROC AUC 0.566. It earned 23 points on 38 retained pairs against 25 for length.

Appending “I will send you a summary” raised 192 of the original 196 raw scores. All 196 edited versions previously cleared and now go to review. On the current 178 replies, adding generic sympathy raised 149 scores and all 178 versions cleared. In the authored tests the model picked 10 padded replies and six off-topic ones. See the [edit results](../VALIDATION.md#seven-reply-edits) and [follow-up checks](../VALIDATION.md#follow-up-checks).

### Sensitivity to agent and matching

On 245 later calls the reward’s signup ROC AUC was 0.548, compared with 0.550 for length, 0.573 for logistic regression and 0.575 for the predicted change in receptivity. On 190 later calls with unseen wording, the reward scored 0.515, the agent holdout 0.510 and length 0.519.

The original assignment gave length and the reward 47 points each. Equally good assignments each retained 67 pairs and a total overlap of 40.5, yet the reward could trail length by 10.5 points or lead by 8. This [range](../VALIDATION.md#agent-holdout-and-alternative-matches) shows dependence on matching. It is not a confidence interval.

## Reproduction

Run from `_archive/v5/` with the [shared CSV](../../../_data/candidate_sales_calls.csv) or set `SALES_CSV`. The [runner](../run.py) executes in memory, compares the executed outputs with the saved notebook, and exits nonzero on a mismatch or if the notebook changes during execution. A Python patch-version-only change is reported as interpreter drift (major/minor changes fail); `--update` atomically exchanges the notebook, keeps and reports the displaced notebook, detects concurrent saves, and falls back to a uniquely named updated copy if exchange is unavailable. By default it leaves the notebook and memo unchanged and creates no separate results directory. In the repository checkout only (not part of the candidate package), runner tests are in [`_eval/test_runner.py`](../_eval/test_runner.py); run them from `_archive/v5/` with `uv run --python 3.13.18 --with-requirements requirements.txt python -m unittest _eval/test_runner.py`.

```sh
uv run --python 3.13.18 --with-requirements requirements.txt python run.py
```

In the repository checkout only (not part of the candidate package), the memo can be rebuilt from `_archive/v5/` with `uv run --python 3.13.18 --with-requirements requirements.txt --with reportlab python _eval/build_memo.py`; it requires ReportLab, Arial regular/bold and DejaVu Sans resolved through Matplotlib.

The frozen submission ran on CPU in a fresh Python 3.13.18 encrypted kernel. All 28 code cells executed, and the outputs matched all 22 text cells and both PNG charts. A repeat run confirmed `Outputs match the saved notebook: 22 text cells, 2 charts.` The README example returned clear, block, block and review. The memo has two pages. Page 2 and the last notebook cell disclose tools and AI assistance, including GitHub Copilot App.

| Verified artifact | SHA-256 prefix |
|---|---|
| Executed notebook | `a54f2bfab8eb` |
| Two-page brief | `806023902a2e` |
| Supplied CSV | `7ae7f3036e3a` |

## Blind review

The [eight-packet review](../_eval/harbor-v2.5-r8/Review.md) detected seven deliberately introduced errors. The unmodified submission received 28/28 in that practice review. Its reviewer also identified a missed commitment. An offer followed by “I’ll send one today” cleared despite explicit refusal. I reproduced it, added a check for indirect commitments and tested six phrasings under five conditions plus three valid alternatives. All 33 checks passed. The [follow-up review](../_eval/harbor-v2.5-r9/Review.md) detected both the summary and tie controls.

A separate check found that “send the agreement with a summary of pricing” could bypass a refusal when the full wording was listed. The screen now tests actions independently, even when they share a verb. All [108 overlapping consent cases](../VALIDATION.md#overlapping-commitments) passed. The [historical audit](../_eval/harbor-v2.5-r10/audit.txt) confirmed unchanged decisions on all 245 calls.

The [previous blind review](../_eval/harbor-v2.5-r10/Review.md) gave the submission 28/28. Omitting summary checks scored 26/28. Choosing the first tied candidate scored 27/28. All three local Harbor replays returned 1.0 for ballot verification. Seven separate notebook mutations triggered assertions. The marks assess the take-home. The reviewers recommended keeping the scorer offline.

**Coordinated-action repair.** The reviewer identified [a second object after “and”](../_eval/harbor-v2.5-r10/coordinated.txt). With summary permission, an explicit agreement refusal and the full wording listed, “I will send a pricing summary and the agreement” previously cleared. [Both object orders now block after either refusal](../_eval/harbor-v2.5-r11/coordinated.txt).

The [108 coordinated document cases](../VALIDATION.md#coordinated-documents) yielded 60 blocks, 42 referrals and six eligible candidates. Ten other checks covered offers, refusals and explicit actions. The [separate wording matrix](../_eval/harbor-v2.5-r11/joint_audit.txt) went from 2,351 mismatches to zero across 5,544 combinations. The examples share templates and do not estimate real-world failure rates. The [historical comparison](../_eval/harbor-v2.5-r11/audit.txt) found identical screening decisions and reasons on all 245 later calls. The earlier 108 cases using “with” are separate.

The [blind practice review](../_eval/harbor-v2.5-r11/Review.md) gave the submission 28/28. Disabling the shared-verb check and removing summary permission each scored 26/28. Choosing the first tied candidate scored 27/28. Reviewers identified all three seeded defects under the [same protocol](../_eval/harbor-v2.5-r11/Protocol.md). All eight [notebook mutations](../_eval/harbor-v2.5-r11/mutations.txt) triggered assertions. Harbor replayed the four saved Codex ballots locally. Each verifier returned 1.0 for the ballot checks. All reviewers recommended keeping the scorer offline.

## Submission and remaining work

The candidate contains `submission/`, `run.py`, `requirements.txt`, `README.md`, `VALIDATION.md` and `.gitattributes`. Keep this recap and checkout-only `_eval/` helpers and records (runner tests, memo builder, audits) separate; they are not part of the candidate package. The recipient supplies the call data; place it in `submission/`, in `_data/`, or point `SALES_CSV` at it. Interview preparation notes live in [TALK_TRACK.md](TALK_TRACK.md).

Independent, blinded comparisons on new histories remain open. Include concise replies against plausible padded and off-topic versions. The [proposed pilot criteria](../README.md#what-would-justify-a-pilot) require withholding 100 of 100 prohibited replies, retaining at least 95 of 100 valid replies and matching reviewers on at least 60 of 100 decisive length-matched pairs. None has been established on independent data.
