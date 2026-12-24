from prepare import *
def read(name):return (root/'before'/name).read_text()
def save(name,t):
    headings=re.findall('^(#{2,3}) (.*)$',t,re.M)
    toc='**Contents**\n\n'+'\n'.join('  '*(len(h)-2)+f"- [{label}](#"+re.sub('[^a-z0-9 -]','',label.lower()).replace(' ','-')+')' for h,label in headings)
    (artifact/name).write_text(t.replace('\n## ','\n'+toc+'\n\n## ',1))
r=read('README.md').replace('It still chose 10 padded replies and six off-topic ones.', 'Random choice among eligible replies would average **54/72**. The scorer still chose 10 padded replies and six off-topic ones.').replace('If nothing clears, `select` returns no suggestion.', '''If nothing clears or the two leading rewards differ by at most 0.000001, `select` returns no suggestion. “I understand” defines zero in the raw model. As a standalone reply, it goes to review unless it acknowledges a request to stop.

“May I send you a summary of the costs?” leaves the buyer a choice. “I will send a pricing summary” needs `send_summary` permission, the exact authorized text and a matching topic or a recognized email request. An explicit refusal blocks the promise. Missing permission or relevance sends it to review. Permission to start a trial cannot authorize a summary.''')
r=r.replace('The screen respects phone, email and SMS restrictions.', 'The screen checks earlier phone, email and SMS restrictions, including “Email only” and “Don’t ever call me.”')
r=r.replace('### What if both replies', '''### How stable is the comparison with length?

All 25 agents in the later calls also appeared in development. I retrained the scoring layer five times, leaving out five agents each time. I scored each later call with the model that excluded its agent. On 190 later calls with reply wording absent from development, signup ROC AUC was 0.510 with agents held out, 0.515 for the original reward and 0.519 for length.

The original 67 pairs gave the reward and length 47 points each. Equally good matches on customer needs let the reward finish 10.5 points behind length or 8 ahead. This [sensitivity check](VALIDATION.md#agent-holdout-and-alternative-matches) shows why I would collect independent judgments on replies to the same history.

### What if both replies''')
r=r.replace('### What happens on the same cleared calls?', '''Only the intended reply survived in 36 pairs. Random choice would average 18 further wins in the 36 pairs with two options, giving 54 wins in total. The model added two wins over that expectation. Each of the 18 objections appears four times.

### Can a stock phrase raise the reward?

On the earlier group of 196 eligible replies, adding “I will send you a summary” raised 192 scores. The earlier screen cleared all 196 edits. The revised screen withheld all 196 for review. Generic sympathy still raised 149 of 178 scores on the newly eligible group, and all 178 versions cleared. The [seven edits](VALIDATION.md#seven-reply-edits) show why I would include fluent filler in the next preference study.

### What happens on the same cleared calls?''').replace('newly eligible group','current eligible group')
r=r[:r.index('The screen cleared 196')] + '''The screen cleared 178 of 245 recorded replies, including 42 signups. Of 67 original matched pairs, 38 retained both replies. The replies in a historical pair came from different calls. I kept the original matches and gave ties half credit.

| Method | Signup ROC AUC on 178 calls | Points on 38 pairs | Points on 14 similar-length pairs |
|---|---:|---:|---:|
| Longer reply | 0.560 | 25 | 8 |
| Logistic regression | 0.649 | 21 | 5.5 |
| Reaction score | 0.602 | 22 | 4 |
| Pairwise reward | 0.566 | 23 | 4 |

Length still leads on these pairs. The [validation notes](VALIDATION.md#screening-checks) account for all 67 referrals. Screening changes the sample, so a change in signup ranking cannot establish an effect on customers.

''' +r[r.index('## What would justify'):]
r=r.replace('24 code cells','27 code cells')
save('README.md',r)
v=read('VALIDATION.md').replace('24 code cells','27 code cells').replace('18 cells that print','21 cells that print').replace('The remaining errors were','Uniform choice after screening would average 54 wins against 56 observed. The remaining errors were')
v=v.replace('## Topic sensitivity','''## Agent holdout and alternative matches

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

## Topic sensitivity''')
v=v.replace('196 cleared. Of 49 held, 44 triggered a claim check and five reached the unsupported-objection check. Reasons reflect the first applicable rule. All 196 eligible rewards matched the batch audit within 0.00001. The other 49 received no reward or training weight.', '178 cleared and none were blocked. Of the 67 referrals, 44 triggered a claim check, 12 were bare acknowledgments, seven lacked verified consent and four reached the unsupported-objection check. Reasons reflect the first applicable rule. All 178 eligible rewards matched the batch audit within 0.00001. Referrals received no reward or training weight.')
v=v.replace('### Consent and conflicting instructions','''### Seven reply edits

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
| Offer versus promise | “May I send you a summary of the costs?” can pass. A promise needs its own permission, exact wording and a relevant topic or recognized email request. A later “I’ll send it today” changes an offer into a commitment. |
| Acknowledgment only | Refer a bare acknowledgment, while permitting a respectful closing after a stop request. |
| Tied leaders | Abstain within 0.000001 in either order. The raw reference remains zero. |

These cases informed the rules. They establish the decisions for these examples only. An unfamiliar action or negation can still escape detection. A topic word alone cannot establish that the promised summary would be helpful.

### Consent and conflicting instructions''')
v=v.replace('all 425','all 450').replace('three unresolved promises went to review and nine denials','four promises went to review and eight denials').replace('An earlier mention of payment terms alone does not turn a later promise to send a summary into a charge.', 'A card mention followed by a summary promise now triggers a check for summary permission. The card mention alone does not establish a payment action.')
v=v[:v.index('Of the 67 matched pairs, 47')] + '''Of the 67 matched pairs, 38 retained both replies, 22 retained only one and seven retained neither. I kept the original pairings. A tie earns half a point. The similar-length subset requires the longer reply to have at most 1.5 times as many words as the shorter one. Each pair spans two calls. The 36 authored comparisons with both replies eligible use one shared objection per comparison.

| Method | Signup ROC AUC | Average precision | Points out of 38 | Similar-length points out of 14 |
|---|---:|---:|---:|---:|
| Longer reply | 0.560 | 0.278 | 25 | 8 |
| Logistic regression | 0.649 | 0.341 | 21 | 5.5 |
| Reaction score | 0.602 | 0.286 | 22 | 4 |
| Pairwise reward | 0.566 | 0.265 | 23 | 4 |

The signup columns use all 178 cleared calls, including 42 signups. Length earned two more points than the reward on the 38 pairs and four more on the similar-length subset. No independent reviewer checked the exclusions. The examples informed the rules, so these checks cannot satisfy the pilot criteria.

''' + v[v.index('## Limitations'):]
save('VALIDATION.md',v)
