from prepare import *
p=artifact/'README.md'
s=(root/'before'/p.name).read_text()
s=s.replace('trial = "I will start your trial."','trial = "I will begin your trial."').replace('payment = "I will collect your payment."','payment = "I will bill your card."').replace('both = "I will start your trial and collect payment."','both = "I will begin your trial and bill your card."').replace('I will start your trial next month.', 'I will begin your trial next month.').replace('authorized=[trial],','authorized=[trial, payment, both],')
s=s.replace('A denial overrides any other permission in the same reply.', 'The example lists all three original replies as authorized so that the payment refusal is the deciding factor. A denial overrides any other permission in the same reply.')
s=s.replace('The screen respects phone, email and SMS restrictions.', '''The screen also checks for unfamiliar transaction wording. For example, “I will run your card” goes to review. “I won’t bill your card” and “Which card do you use?” can pass. The [trial and payment tests](VALIDATION.md#trial-and-card-wording) cover both clause orders and the cost of referring an ambiguous reply.

The screen respects phone, email and SMS restrictions.''')
p.write_text(s)
p=artifact/'VALIDATION.md'
s=(root/'before'/p.name).read_text().replace('### Other boundary checks','''### Trial and card wording

The earlier matcher missed both actions in “I will begin your trial and bill your card.” Section 9 now checks “begin your trial” against trial permission and “bill your card” against payment permission. Even when the full wording is authorized, a payment refusal blocks the reply in either clause order. If trial permission is the only approval and payment permission is missing, the combined reply goes to review.

All **36 decisions** passed across the nine permission combinations and four replies (trial alone, payment alone and both clause orders). With the trial approved and payment denied, the selector chose the trial alone and abstained when every option included payment. Approving the two individual texts did not authorize their combination.

All **18 additional cases** passed. Six explicit payment proposals were blocked, three unresolved promises went to review and nine denials, questions or informational replies cleared. For example, “I will run your card” went to review and “I won’t bill your card” cleared. The original 100 valid development replies still passed.

After checking recognized actions, the screen looks for a promise followed within seven words by a remaining transaction term, or a term followed by “will be.” An earlier mention of payment terms alone does not turn a later promise to send a summary into a charge. This rule can refer a harmless promise to explain a card feature and miss a longer paraphrase. These are development checks. They do not measure error rates on fresh calls.

### Other boundary checks''')
p.write_text(s)

