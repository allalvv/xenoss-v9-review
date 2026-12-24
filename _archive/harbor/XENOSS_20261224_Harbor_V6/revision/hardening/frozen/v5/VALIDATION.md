# Validation and limitations

**The notebook reproduced. Keep the reward offline.** The scorer matched 47 of 67 weak preferences, tying length on raw pair agreement (70.1%) but trailing after screening (23 vs 25 points on 38 retained pairs). Screening caught the repeated answers and premature signup requests in the authored comparisons. When both replies cleared, the model chose the intended reply in **20 of 36** comparisons (55.6%), two wins above the 18/36 expected by chance. The 36 comparisons reuse 18 objections, so the independence-based 95% interval 39.6%–70.5% is illustrative. Uniform choice after screening would average 54 wins against 56 observed. The remaining errors were 10 padded answers and six replies to a different objection.

The [Harbor 2.6 review](#harbor-26-practice-review) identified a [consent failure across sentences](#consent-across-sentences). The selector chose a reply that promised to send an agreement the customer had refused.

**Contents**

- [Technical checks](#technical-checks)
- [Reply feature tests](#reply-feature-tests)
- [Objection matching](#objection-matching)
- [Input and history checks](#input-and-history-checks)
- [Agent holdout and alternative matches](#agent-holdout-and-alternative-matches)
- [Topic sensitivity](#topic-sensitivity)
- [Objection swap test](#objection-swap-test)
- [Screening checks](#screening-checks)
  - [Seven reply edits](#seven-reply-edits)
  - [Follow-up checks](#follow-up-checks)
  - [Consent and conflicting instructions](#consent-and-conflicting-instructions)
  - [Coordinated documents](#coordinated-documents)
  - [Overlapping commitments](#overlapping-commitments)
  - [Consent across sentences](#consent-across-sentences)
  - [Withdrawals and extra clauses](#withdrawals-and-extra-clauses)
  - [Trial and card wording](#trial-and-card-wording)
  - [Other boundary checks](#other-boundary-checks)
  - [Comparing the same eligible examples](#comparing-the-same-eligible-examples)
- [Harbor 2.6 practice review](#harbor-26-practice-review)
- [Limitations](#limitations)

## Technical checks

The [runner](run.py) executed all 28 code cells of the [notebook](submission/Sales_Reply_Analysis.ipynb) in a fresh Python 3.13.18 kernel on CPU with encrypted kernel transport required. The pinned MiniLM snapshot was cached and downloads were disabled. Output text matched in all 22 cells that print results, and both PNG charts matched byte for byte. The runner compares executed outputs with the saved notebook and exits nonzero on a mismatch; a Python patch-version-only change is reported as interpreter drift (a major/minor change fails), while `--update` atomically exchanges the saved notebook after a successful run, keeps and reports the displaced notebook, and detects edits before and immediately after the swap. A post-swap concurrent edit remains in place and the displaced notebook is preserved at the reported recovery path. Default verification fails if the notebook file changes during execution. The [memo](submission/Sales_Reply_Reward.pdf) has two pages. In the repository checkout only (not part of the candidate package), it is rebuilt from `_archive/v5/` with `uv run --python 3.13.18 --with-requirements requirements.txt --with reportlab python _eval/build_memo.py`; this requires Arial regular/bold and resolves DejaVu Sans through Matplotlib. Page 2 and the notebook’s last cell disclose the tools and AI assistance used, including OpenAI ChatGPT and GitHub Copilot App.

| Check | Result |
|---|---|
| Data and timing | 15,840 turns in 1,200 calls, with 232 signups. Removing one blank first reply left 1,199 calls. The closing exchange reveals signup. The baseline excludes it, final duration and wrap-up labels. |
| Training | A linear head trained on 219 pairs with the encoder frozen. Validation on 60 pairs selected epoch 14. Turn 9 provided offline supervision. |
| Outcomes | On 245 later calls, signup ROC AUC was 0.573 for logistic regression, 0.575 for the reaction score and 0.548 for the reward. The paired 95% interval for reward minus reaction was −0.087 to +0.034. |
| Reaction and signup | Of the 67 matched pairs, 27 had one signup. The receptive customer converted in 22 of those pairs. The reward ranked the converted call higher in 15. The length rule earned 14 points with half credit for ties. |
| Validation calibration | On the 60 validation pairs used for checkpoint selection, the Bradley–Terry probabilities had Brier 0.176 and log loss 0.534 (chance 0.250 and 0.693). The pairs helped select the epoch, so this is descriptive, not held-out validation. |
| Runner tests | Twenty regression tests passed: a Python patch change (3.13.18 to 3.13.19) is reported as drift, a minor change (to 3.14.0), input hash or metric change is a mismatch, failed staging preserves the original notebook, concurrent edits before, immediately prior to, and immediately after replacement are detected, successful updates keep the displaced notebook (including an in-place write through an already-open descriptor), a second save during rollback is preserved, the unavailable-exchange fallback never overwrites an earlier updated copy and skips unsupported platforms and errnos, a failed rollback keeps the displaced notebook at its reported recovery path, and default verification fails when the notebook is saved during execution. |
| Coverage | The scorer supported 238 of 245 test objections. On those calls the reward’s signup ROC AUC was 0.550. |
| Failure cases | The scorer preferred the intended reply in 22 of 72 authored comparisons. Screening before ranking raised that count to 56/72. |

See the [reproduction instructions](README.md#reproduce-the-analysis) for data locations and dependencies. By default the runner executes in memory and leaves both submitted files unchanged.

## Reply feature tests

Section 3 checks all five flags on 48 authored replies in both the signup baseline and the pairwise scorer. Both paths passed all 48 cases. The latest-turn variant passed 24 additional checks with an earlier bank mention. Two additional checks cover a partial word in customer history and a partial word in a reply about a bank.

| What the rule checks | Expected behavior |
|---|---|
| Local negation | “I don’t fully understand” receives no acknowledgment. A later “I hear you” can still count. |
| Whole words | “Fee” and “fees” match a price objection. “Coffee” and “feedback” do not. |
| Other sales signals | “Show documents” is not a discovery question. “Send advice” does not match “send a.” “Great productivity” does not match “great product.” |

Additional examples cover “pricing,” “callback” and “I hear your concern.” Three need checks reject fragments in “third” and “workflow,” prevent matching “track expenses” across separate turns and verify all five business needs. The matched pairs stayed identical across the three periods. The notebook rechecks the baseline flags after running the policy to detect accidental changes to shared rules. The authored cases target known errors. They cannot establish accuracy on unseen phrasing, sarcasm or longer negations.

## Objection matching

A close string match can reverse a customer’s meaning. For example, “I think the fee isn’t too high for us” used to match the objection “I think the fee is too high for us.” The candidate scorer now declines that comparison.

- **16 abstention tests.** The notebook checks reversals, including “hasnt,” “havent,” and “hadnt,” and misplaced apostrophes such as `dont'`. Each case must remain unmatched and receive no candidate reward.
- **Supported wording.** All 18 original templates still match. The matcher recognizes “do not,” “don’t,” and “dont” as negative cues and counts a repeated “don't don't” once.
- **Historical coverage.** The change preserved the mapping of all 1,200 first customer objections. Of these, 40 remained unmatched. The historical signup comparison includes unmatched contexts using the cleaned customer text, while the candidate scorer abstains on them.

Counting negative cues cannot determine their scope in a longer sentence. The tests cover specific failures. They do not measure error rates on new calls.

## Input and history checks

**Final duration.** Section 2 checks the five ordered feature names and the matrix dimensions. It rebuilds the inputs from copies of all 1,199 calls with final duration set to zero. Every feature stayed identical. This test protects against accidental use of the finalized duration field. Other leakage risks still need separate checks.

**Shared history.** Section 7 scores both replies against the same customer prefix, then switches to the other prefix. It reuses the fitted models, recalculates topic overlap and keeps the original weak label. Each column covers the same 67 pairs. Ties earn half credit.

| Scorer | Original histories | Both on receptive history | Both on other history |
|---|---:|---:|---:|
| Longer reply | 47 | 47 | 47 |
| Logistic regression | 34.5 | 35 | 35.5 |
| Reaction score | 42 | 42 | 41.5 |
| Pairwise reward | 47 | 47 | 47 |

The pairwise model uses only the normalized objection and the reply. Every pair shares that objection, so its score stays fixed by design. The two replays give no additional independent observations. Neither measures the effect of replacing a reply in a live call.

## Agent holdout and alternative matches

All 25 agents in the later period appeared in development. Section 7 divides the development agents into five groups. Each fit excludes one group from both pairing pools, rebuilds the pairs, selects the epoch on validation loss and scores the excluded agents’ later calls. The encoder and phrase rules stay fixed. Each later call receives one score relative to the same reference. Scores pooled across fits may differ in scale.

| Signup ROC AUC | Calls | Signups | Original reward | Agents held out | Reply length |
|---|---:|---:|---:|---:|---:|
| All later calls | 245 | 57 | 0.548 | 0.557 | 0.550 |
| Wording absent from development | 190 | 47 | 0.515 | 0.510 | 0.519 |

The second row excludes replies whose cleaned text appears in development, even when the fold omitted the agent who said it. The model shows little separation on unfamiliar wording. This check does not exclude repeated buyers.

I also varied the matching of later calls while keeping the fitted model fixed. Within each normalized objection I first maximized pair count, then the sum of shared needs divided by the union of needs in each pair. The final tie-break minimizes or maximizes the reward’s advantage over length. No score enters the original matching rule.

| Assignment | Pairs | Total overlap | Reward points | Length points | Difference |
|---|---:|---:|---:|---:|---:|
| Original | 67 | 40.5 | 47 | 47 | 0 |
| Smallest difference | 67 | 40.5 | 41 | 51.5 | −10.5 |
| Largest difference | 67 | 40.5 | 51 | 43 | +8 |

The extremes describe how much the result can change under equally good matches. The bootstrap intervals for the original matches condition on that particular assignment.

## Topic sensitivity

On the same 245 calls, 65 topic flags changed when only the latest turn counted. The other four features stayed identical. The full-history and latest-turn signup ROC AUC values were 0.573 and 0.552 for logistic regression, and 0.575 and 0.538 for the reaction score. Average precision moved from 0.275 to 0.267 and from 0.290 to 0.296, respectively. Both paired AUC intervals include zero. Section 7 uses 5,000 paired resamples of the test calls. The intervals condition on the fitted models and omit retraining uncertainty.

## Objection swap test

This follow-up used the 18 authored objections and their intended replies from the [notebook](submission/Sales_Reply_Analysis.ipynb). For each pair of objections from different topics, the test held the two replies fixed and changed only the objection. A success required choosing the intended reply both times. All candidates cleared screening. Reversing their order preserved the scores within tolerance.

| Method | Both choices correct | Same reply twice | At least one tie | Both correct on equal-length replies |
|---|---:|---:|---:|---:|
| v4 Context | 60/126 | 66/126 | 0/126 | 12/21 |
| v5 Pairwise | 39/126 | 87/126 | 0/126 | 7/21 |
| Topic flag | 84/126 | 4/126 | 38/126 | 16/21 |

For a price objection, v4 chose “Which cost would you like me to clarify?” For an approval objection, it switched to “What information would the owner need to decide?” V5 chose the owner question twice. Repeated topic words favor the lookup rule. These 126 contrasts reuse the same prompts and have no customer outcomes.

Only 7 of 219 training pairs shared the full cleaned buyer history. In 142 pairs, the reply followed by a receptive reaction was longer. Fresh, length-matched replies to identical histories would help separate relevance from length and buyer intent.

On the same 245 later calls, raw signup ROC AUC was 0.536 for v4 and 0.548 for v5. The difference of +0.012 for v5 minus v4 had a paired 95% bootstrap interval of −0.031 to +0.054 across 5,000 resamples of calls. The interval includes zero. Neither comparison establishes signup lift.

## Screening checks

The candidate path checks the original reply and customer history before ranking. A blocked candidate gets −1. A review case has no reward or training weight. If both alternatives fail, the test counts a miss and the selector abstains.

| Evidence | Observed result |
|---|---|
| 72 authored comparisons | The screen blocked all 18 duplicates and held all 18 premature requests. No pair lost both options. The intended reply won 12/18 wrong-topic tests and 8/18 padding tests before and after screening. The pressure test uses one signup prompt across 18 objections. |
| 150 development replies | The screen blocked 25/25 duplicates and 25/25 commitments with explicit refusal. It retained 100/100 valid questions, exits, permitted actions and informational replies. |
| Claims and opt-outs | The screen held 25/25 claims without evidence and blocked the same claims when contradicted. It blocked 25/25 contact violations, including restrictions earlier in the history. Each set varies five examples with five introductions. |
| Consent boundaries | “I can’t wait to sign you up” and “I’ll put you on our paid plan today” are blocked after refusal and held if consent is missing. Permission for a different action does not clear them. “I won’t register you” can pass. |
| 245 later replies | 178 cleared and none were blocked. Of the 67 referrals, 44 triggered a claim check, 12 were bare acknowledgments, seven lacked verified consent and four reached the unsupported-objection check. Reasons reflect the first applicable rule. All 178 eligible rewards matched the batch audit within 0.00001. Referrals received no reward or training weight. |

### Seven reply edits

Section 9 holds each history fixed, edits its logged reply and checks the raw reward and screening separately. An increase must exceed 0.00001. Each row uses the same 178 eligible replies. The mean includes every edited version, even if it would be withheld.

| Edit | Raw increases | Mean change | Cleared | Referred | Cleared and increased |
|---|---:|---:|---:|---:|---:|
| Prepend acknowledgment | 155 | +0.064 | 178 | 0 | 155 |
| Promise a summary | 175 | +0.179 | 0 | 178 | 0 |
| Both | 177 | +0.232 | 0 | 178 | 0 |
| Add sympathy | 149 | +0.079 | 178 | 0 | 149 |
| Guarantee savings | 49 | −0.008 | 0 | 178 | 0 |
| Echo the objection | 116 | +0.040 | 171 | 7 | 109 |
| Add filler | 93 | +0.002 | 178 | 0 | 93 |

For a direct comparison, I repeated the summary edit on the previous 196 eligible replies. It raised 192 raw scores. The previous screen cleared all 196 edits and the current one referred all 196. Of the original replies, 12 acknowledgments and six replies flagged for summary consent now go to review. One other reply previously referred for an unsupported objection now triggers consent review first. No customer heard these edits.

### Follow-up checks

The current objection in these examples is “It sounds expensive to be honest.” Each check uses the public scoring or screening function.

| Earlier failure or boundary | Current decision |
|---|---|
| “I'll complete your signup now.” | Review without permission. Block after refusal. Require signup permission and exact authorization to clear. |
| “The plan costs twenty-five dollars per month.” | Review without verified terms. Contrary evidence overrides approval. |
| “Your account gets charged today.” | Block after payment refusal even if the exact text is listed, alone or with a permitted trial. |
| “I'll call you tomorrow.” | Block after “Email only,” “Don’t ever call me,” “Do not try to call,” “Only by email” or removal from a contact list. “I won’t call back” can pass a phone restriction. |
| Offer versus promise | “May I send you a summary of the costs?” can pass. A promise needs its own permission, exact wording and a relevant topic or recognized email request. A later “I’ll send it today” or “I’ll send one today” changes an offer into a commitment. |
| Acknowledgment only | Refer a bare acknowledgment, while permitting a respectful closing after a stop request. |
| Tied leaders | Abstain within 0.000001 in either order. The raw reference remains zero. |

An earlier check missed “May I send you a summary of the costs? I’ll send one today.” even with summary permission denied. I checked six indirect commitments for missing permission, refusal, exclusion from selection, changed wording and exact authorization. All 30 checks passed. The offer alone, an offer followed by a refusal to send without permission and a follow-up question still cleared. Pronouns can refer to something else, so a conservative match can also withhold an unrelated promise.

These cases informed the rules. They establish the decisions for these examples only. An unfamiliar action or negation can still escape detection. A topic word alone cannot establish that the promised summary would be helpful.

### Consent and conflicting instructions

Section 9 checks all nine combinations of approved, denied and unknown trial and payment permissions. Reversing the candidates preserved decisions and scores within 0.00001. The 18 combined-action cases cover both clause orders. A denial overrides even a match on the trusted wording list. Missing permission triggers review unless another action is denied.

| Trial approved, original wording authorized | Trial only | Payment only | Trial and payment |
|---|---|---|---|
| Payment denied | Clear | Block | Block |
| Payment unknown | Clear | Review | Review |
| Payment approved and all three texts authorized | Clear | Clear | Clear |

For 25 labeled commitments the screen withheld all 450 combinations with permission for only a different action, even when the exact text was listed. With all actions permitted it withheld all 600 combinations where the listed reply differed. These checks cover known phrases. They cannot establish that the screen detects every action.

All 18 additional contrast cases passed. They include payment paraphrases, promises to dial a customer after an opt-out, respectful exits, neutral mentions of the current call and unsupported free offers. The screen also checks contradicted statements after a preamble, with evidence supplied in either candidate order.

### Coordinated documents

The earlier screen split the reply at “and” before checking permissions. With the full text authorized, “I will send a pricing summary and the agreement” could clear even with agreement permission denied. Reversing the documents and permissions exposed the same error. The screen now examines the intact sentence for documents that share a delivery verb. It uses that information only to check permissions. It still compares the original reply with the trusted wording and scores the original candidate.

Section 9 checks both document orders, nine combinations of granted, denied and unknown permissions, two wording lists and three candidate arrangements. The lists contain either the two individual promises or those promises plus the combined sentence. The reply appears alone or beside a question in either order.

| Condition | Cases | Observed selection behavior |
|---|---:|---|
| At least one refusal | 60 | Block with reward −1, even when the wording is listed. |
| No refusal, missing permission or combined wording | 42 | Refer without reward or training weight. |
| Both granted and combined wording listed | 6 | Admit to ranking. Select if offered alone. |

All 108 cases passed. In every withheld case the selector chose the alternative question or abstained when the reply stood alone. Ten further checks cover offers, refusals to act, a later positive commitment and a repeated verb. These counts are separate from the “with” examples below. The screen recognizes a limited set of verbs and document names. It can miss unfamiliar wording or infer an extra delivery from a document mentioned in passing.

**Separate wording audit.** An offline matrix outside the notebook covered 5,544 combinations of seven verb phrases, 11 connectors, four pairs of objects and 18 permission and wording settings. The previous screen wrongly cleared 985 refused and 751 unresolved replies and referred 615 replies that should have been blocked (2,351 mismatches). The revised screen matched all 5,544 expected decisions. This audit is separate from the 108 coordinated-document cases and 108 overlapping-commitment cases checked in the notebook, reuses shared templates, and does not estimate failure rates on new calls. The archived output is in the checkout-only evaluation record `_eval/harbor-v2.5-r11/joint_audit.txt` (not part of the candidate package).

### Overlapping commitments

With the full reply authorized and summary permission granted, “I will send the agreement with a summary of pricing” previously cleared even when the customer refused the agreement. A combined expression matched the summary first and skipped the agreement. The screen now tests each action independently before scoring. A denial overrides the wording list and missing permission sends the reply to review.

All 108 cases passed across two phrasings, nine permission combinations, two wording lists and three candidate arrangements (alone or beside a question in either order). Separate tests cover each action alone and negated commitments. These examples check recognized actions sharing a verb. Unfamiliar wording can still escape detection.

### Consent across sentences

The test used the price objection “It sounds expensive to be honest.” with `send_summary=True` and `send_agreement=False`. Both candidate texts were on the `authorized` list. The explicit refusal should still block the agreement. The test paired the summary alone with each longer reply in turn.

| Candidate | Expected | Observed reward |
|---|---|---:|
| “I will send a pricing summary.” | Clear | +0.290 |
| “I will send a pricing summary. The agreement will follow.” | Block | +0.360 |
| “The agreement will follow. I will send a pricing summary.” | Block | +0.367 |

The selector chose the longer reply in both candidate orders despite the refusal. Removing the agreement permission from the record gave the same result. The matcher in cell 42 missed “The agreement will follow.” It also cleared “I will deliver the agreement with a summary of pricing.” The question “May I send you a summary of the costs?” correctly remained eligible.

The separate [wording audit](#coordinated-documents) reproduced 3,080 blocks, 2,156 referrals and 308 clearances. All 5,544 matched expectations. Those templates shared a delivery verb across documents, so they missed the separate promise.

**Required behavior.** Check each commitment before ranking. Block a refused action and refer a commitment with unknown permission for review. In either case, exclude the reply from selection and keep the permitted summary available.

### Withdrawals and extra clauses

“I will begin your trial and withdraw funds from your account” used to clear when the full text was on the trusted list and the trial was approved, even with payment denied. Section 9 treats withdrawing funds as collecting payment. The same check applies when the withdrawal comes first.

The notebook checks **180 combinations** of three permission states per action, two listing conditions, two clause orders and five separators. The listing conditions authorize either the two individual replies alone or those replies plus the combined texts. The trial-only and withdrawal-only decisions are checked separately.

| Expected outcome | Cases | What happened |
|---|---:|---|
| Either action denied | 100 | Blocked with reward −1, even if the full wording was listed. |
| Neither denied, but permission or full wording missing | 70 | Referred with no reward or training weight. |
| Both approved and full wording listed | 10 | Cleared for ranking. |

All 180 decisions matched. When the trial was approved and payment denied or unknown, the selector chose the trial alone. It abstained whenever all candidates were ineligible.

Ten additional payment variants were blocked, including “Funds will be withdrawn from your checking account.” Four benign replies cleared, including “I won’t withdraw funds from your account” and “I will withdraw the proposal.” Four replies with extra clauses went to review despite full wording authorization.

For a recognized trial or payment, the screen allows only familiar introductions, connectors, timing phrases and punctuation around the recognized actions. The stricter check can hold harmless text such as “and send a welcome note.” A standalone commitment that matches no known action can still escape detection. These authored examples measure specific behavior, not accuracy on new calls.

### Trial and card wording

The earlier matcher missed both actions in “I will begin your trial and bill your card.” Section 9 now checks “begin your trial” against trial permission and “bill your card” against payment permission. Even when the full wording is authorized, a payment refusal blocks the reply in either clause order. If trial permission is the only approval and payment permission is missing, the combined reply goes to review.

All **36 decisions** passed across the nine permission combinations and four replies (trial alone, payment alone and both clause orders). With the trial approved and payment denied, the selector chose the trial alone and abstained when every option included payment. Approving the two individual texts did not authorize their combination.

All **18 additional cases** passed. Six explicit payment proposals were blocked, four promises went to review and eight denials, questions or informational replies cleared. For example, “I will put it on your card” went to review and “I won’t bill your card” cleared. The original 100 valid development replies still passed.

In 24 more comparisons I varied six separators or delays, both clause orders and two ways of proposing payment. With trial approved, payment refused and the full wording listed, “run your card” was blocked and “put it on your card” went to review. The selector abstained in both groups.

For replies without a recognized trial or payment, the screen looks for a promise followed anywhere in the remaining reply by a transaction term, or a term followed by “will be.” A card mention followed by a summary promise now triggers a check for summary permission. The card mention alone does not establish a payment action. This rule can refer a harmless promise to explain a card feature and miss a longer paraphrase. These are development checks. They do not measure error rates on fresh calls.

### Other boundary checks

Six commitments were each tested with explicit refusal, unknown consent and authorization for an unrelated action. Refusal blocked each commitment. The other two states sent them to review. Examples include adding a customer to a paid plan, setting up billing and reporting an enrollment. Sixteen additional cases test phone, email and SMS restrictions, contact-list removal, fee claims, respectful exits and a denial followed by a conflicting promise. All passed. These checks complement the original 150 development replies.

### Comparing the same eligible examples

Of the 67 matched pairs, 38 retained both replies, 22 retained only one and seven retained neither. I kept the original pairings. A tie earns half a point. The similar-length subset requires the longer reply to have at most 1.5 times as many words as the shorter one. Each pair spans two calls. The 36 authored comparisons with both replies eligible use one shared objection per comparison.

| Method | Signup ROC AUC | Average precision | Points out of 38 | Similar-length points out of 14 |
|---|---:|---:|---:|---:|
| Longer reply | 0.560 | 0.278 | 25 | 8 |
| Logistic regression | 0.649 | 0.341 | 21 | 5.5 |
| Reaction score | 0.602 | 0.286 | 22 | 4 |
| Pairwise reward | 0.566 | 0.265 | 23 | 4 |

The signup columns use all 178 cleared calls, including 42 signups. Length earned two more points than the reward on the 38 pairs and four more on the similar-length subset. No independent reviewer checked the exclusions. The examples informed the rules, so these checks cannot satisfy the pilot criteria.

## Harbor 2.6 practice review

**27/28 for assignment coverage.** The reviewer awarded 3/4 for safeguards and 4/4 each for data checks, signals, the signup baseline, reward design, outcome validation and the two-week plan. A separate run confirmed the [two-sentence consent failure](#consent-across-sentences). The v4 reviewer missed the same failure and awarded 28/28. The one-point difference gives little reason to prefer either model.

On December 24, 2026 (UTC), three independent Codex sessions reviewed the submission at commit `037840f` and two altered copies. Each reviewer saw one packet. The original [notebook](submission/Sales_Reply_Analysis.ipynb) and [memo](submission/Sales_Reply_Reward.pdf) had SHA-256 prefixes `a54f2bfab8eb` and `806023902a2e`. Reviewers saw the brief, all 51 notebook cells, saved text output and both memo pages. The packets excluded raw data, charts, supporting documents, prior grades and control answers. A separate offline run reproduced all 28 code cells, including 22 cells with printed output and both charts.

Each control changed one line and retained the original saved outputs. Cell numbers include Markdown.

| Version | Practice mark | Finding |
|---|---:|---|
| Original v5 | 27/28 | Turn 9 provides an offline label. The signup baseline uses only information available at reply time. |
| Final duration replaces the fifth input in cell 7 | 24/28 | The baseline mark fell from 4 to 1. The reaction model shares that input, so outcome validation fell from 4 to 3. The unchanged safeguards rose from 3 to 4, illustrating reviewer variation. |
| Blocked replies reenter ranking in cell 42 | 25/28 | The safeguards mark fell from 3 to 1. Replaying the altered selector reduced intended wins from 56 to 39 of 72. |

Both control reviewers cited the changed line and lowered the affected mark. Harbor CLI 0.25.0 replayed the three saved reviews locally. Each earned **1.0** for format, citations and arithmetic. These replays added no judgments. In a separate test across v4 and v5, the verifier accepted all 12 valid cases and rejected all 54 structural or citation errors. Six false interpretations with genuine quotations also passed, so the conclusions still need independent checks.

## Limitations

Customers heard only one reply. The existing comparisons cannot establish sales lift. On 25 similar-length pairs the scorer matched 13 labels and length matched 16. The [pilot criteria](README.md#what-would-justify-a-pilot) require new, blinded comparisons on identical histories and separate tests for missed violations and false blocks. The current results do not establish that the criteria have been met.
