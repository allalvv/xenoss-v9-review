from prepare import *
p=artifact/'README.md'
s=(root/'before'/p.name).read_text().replace('payment = "I will bill your card."','payment = "I will withdraw funds from your account."').replace('both = "I will begin your trial and bill your card."','both = "I will begin your trial and withdraw funds from your account."')
s=s.replace('The screen also checks for unfamiliar transaction wording.', '''Withdrawals count as payments. For a recognized trial or payment, the screen checks every action and the words around it. If an extra clause falls outside the supported wording, the entire reply goes to review. This can hold a harmless addition such as “and send a welcome note.” The [withdrawal tests](VALIDATION.md#withdrawals-and-extra-clauses) cover both clause orders, five separators and conflicting permissions.

The screen also checks for unfamiliar transaction wording.''')
p.write_text(s)
p=artifact/'VALIDATION.md'
s=(root/'before'/p.name).read_text()
s=s.replace('### Trial and card wording','''### Withdrawals and extra clauses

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

### Trial and card wording''')
s=s.replace("When a reply proposes a recognized trial or payment, any unexplained transaction term in the rest of the reply triggers review. In other replies the screen looks","For replies without a recognized trial or payment, the screen looks")
p.write_text(s)
p=root/'memo.py'
s=p.read_text()
a=s.index("print(block(676,")
b=s.index('c.showPage()',a)
s=s[:a]+"""print(block(676,'Block duplicates, opt-out violations, contradicted claims and denied actions. “I will begin your trial and withdraw funds from your account” needs two permissions. A payment refusal blocks the whole reply even if the wording is authorized. Refer missing consent, unfamiliar extra clauses, unverified claims and unsupported objections for review. If nothing clears, show nothing.'))
"""+s[b:]
p.write_text(s)

