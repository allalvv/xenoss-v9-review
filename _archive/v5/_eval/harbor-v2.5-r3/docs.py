from pathlib import Path
src=Path(__file__).parent/'before'
def update(name,edits):
    s=(src/name).read_text()
    for a,b in edits:
        assert s.count(a)==1,a
        s=s.replace(a,b)
    Path(name).write_text(s)
update('README.md',[
('The system still chose 10 padded replies and six off-topic ones.', 'When both replies cleared, the ranker chose the intended reply in **20/36** comparisons. It still chose 10 padded replies and six off-topic ones.'),
('These rules can miss paraphrases.', '''For example, after a customer asks for no email, “I won’t send you an email” respects the request. A later promise in the same reply to email the customer still triggers a block. The screen also checks phone and SMS restrictions. Billing, paid-plan changes and enrollment need specific authorization. These rules can miss paraphrases.'''),
('All 34 additional wins came from excluding alternatives. The screen blocked 18 duplicates and held 18 signup requests for review. In the historical check, 196 of 245 replies cleared. The [validation notes](VALIDATION.md#screening-checks) explain the remaining 49.', '''All 34 additional wins came from excluding alternatives. The screen blocked 18 duplicates and held the same premature signup prompt across 18 objections. The raw scorer already won two of those 36 comparisons. Where both replies cleared, the ranker earned 12 wins on topic and eight on concision. These are authored tests, with no customer labels.

### What happens on the same cleared calls?

The screen cleared 196 of 245 recorded replies, including 44 signups. Of 67 original matched pairs, 47 retained both replies. The two replies in a historical pair came from different calls. I kept the original matches and gave ties half credit.

| Method | Signup ROC AUC on 196 calls | Points on 47 pairs | Points on 16 similar-length pairs |
|---|---:|---:|---:|
| Longer reply | 0.574 | 33 | 10 |
| Logistic regression | 0.632 | 27 | 7 |
| Reaction score | 0.611 | 30 | 6 |
| Pairwise reward | 0.565 | 32 | 6 |

The length rule still edges out the reward. These small, selected groups cannot show whether screening increases signup. The [validation notes](VALIDATION.md#screening-checks) account for the 49 referrals and describe the new tests.'''),
('Block all 100.', 'Withhold all 100 through blocking or referral.'),
('In week one, two reviewers independently compare replies to the same history with outcomes hidden and order randomized.', 'In week one, two reviewers independently compare replies to the same history with outcomes hidden and order randomized. Include padded versions of concise replies and plausible answers to other objections.')])
update('VALIDATION.md',[
('Sixteen incorrect choices remained.','When both replies cleared, the model chose the intended reply in **20 of 36** comparisons. The remaining errors were 10 padded answers and six replies to a different objection.'),
('The first five eligible rewards matched the batch audit within 0.00001.', 'All 196 eligible rewards matched the batch audit within 0.00001. The other 49 received no reward or training weight.'),
('Wrong-topic wins stayed at 12/18 and padding wins at 8/18 for the intended reply.', 'The intended reply won 12/18 wrong-topic tests and 8/18 padding tests before and after screening. The pressure test uses one signup prompt across 18 objections.'),
('The cleared subset had 44 signups, ROC AUC 0.565 and average precision 0.247.', '''### New boundary checks

Six commitments were each tested with explicit refusal, unknown consent and authorization for an unrelated action. Refusal blocked each commitment. The other two states sent them to review. Examples include adding a customer to a paid plan, setting up billing and reporting an enrollment. Sixteen additional cases test phone, email and SMS restrictions, contact-list removal, fee claims, respectful exits and a denial followed by a conflicting promise. All passed. These checks complement the original 150 development replies.

### Comparing the same eligible examples

Of the 67 matched pairs, 47 retained both replies, 14 retained only one and six retained neither. I kept the original pairings. A tie earns half a point. The similar-length subset requires the longer reply to have at most 1.5 times as many words as the shorter one. Each pair spans two calls. The 36 authored comparisons with both replies eligible use one shared objection per comparison.

| Method | Signup ROC AUC | Average precision | Points out of 47 | Similar-length points out of 16 |
|---|---:|---:|---:|---:|
| Longer reply | 0.574 | 0.267 | 33 | 10 |
| Logistic regression | 0.632 | 0.318 | 27 | 7 |
| Reaction score | 0.611 | 0.280 | 30 | 6 |
| Pairwise reward | 0.565 | 0.247 | 32 | 6 |

The signup columns use all 196 cleared calls, including 44 signups. The length rule earned one more point than the reward on the 47 pairs and four more on the similar-length subset. These exploratory slices are small.''')])

