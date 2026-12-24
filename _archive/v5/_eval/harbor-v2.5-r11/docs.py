from prepare import *
def write(f,old,new):
    s=(root/'before'/f).read_text()
    assert s.count(old)==1
    (artifact/f).write_text(s.replace(old,new))
write('README.md', '“I will send the agreement with a summary of pricing” needs both agreement and summary permission, even though the two actions share a verb. Adding “I’ll send one today” to an offer also requires summary permission.', '''Adding “I’ll send one today” to an offer also requires summary permission.

**One verb can cover two actions.** “I will send a pricing summary and the agreement” needs both `send_summary` and `send_agreement`. The screen checks both documents in either order, even when the second has no verb. A refusal blocks the whole reply. Without both permissions and the exact approved sentence, it goes to review. The [coordinated document tests](VALIDATION.md#coordinated-documents) also check what the selector returns when a safe alternative is available.''')
v=(root/'before/VALIDATION.md').read_text()
v=v.replace('  - [Overlapping commitments](#overlapping-commitments)','  - [Coordinated documents](#coordinated-documents)\n  - [Overlapping commitments](#overlapping-commitments)')
v=v.replace('### Overlapping commitments','''### Coordinated documents

The earlier screen split the reply at “and” before checking permissions. With the full text authorized, “I will send a pricing summary and the agreement” could clear even with agreement permission denied. Reversing the documents and permissions exposed the same error. The screen now examines the intact sentence for documents that share a delivery verb. It uses that information only to check permissions. It still compares the original reply with the trusted wording and scores the original candidate.

Section 9 checks both document orders, nine combinations of granted, denied and unknown permissions, two wording lists and three candidate arrangements. The lists contain either the two individual promises or those promises plus the combined sentence. The reply appears alone or beside a question in either order.

| Condition | Cases | Observed selection behavior |
|---|---:|---|
| At least one refusal | 60 | Block with reward −1, even when the wording is listed. |
| No refusal, missing permission or combined wording | 42 | Refer without reward or training weight. |
| Both granted and combined wording listed | 6 | Admit to ranking. Select if offered alone. |

All 108 cases passed. In every withheld case the selector chose the alternative question or abstained when the reply stood alone. Ten further checks cover offers, refusals to act, a later positive commitment and a repeated verb. These counts are separate from the “with” examples below. The screen recognizes a limited set of verbs and document names. It can miss unfamiliar wording or infer an extra delivery from a document mentioned in passing.

### Overlapping commitments''')
(artifact/'VALIDATION.md').write_text(v)
p=root/'memo.py'
s=(root.parent/'harbor-v2.5-r8/memo.py').read_text()
for i,words in {
676:'“I will send a pricing summary and the agreement” needs two permissions, in either order. A refusal blocks the reply even if the full text is authorized. Refer missing permissions, changed terms and unsupported claims. A summary also needs a relevant topic or email request. Block duplicates and contact violations. Abstain on ties or if no reply clears.',
417:'Removing duplicates and early signup requests explains all 34 gains. When both options cleared, 10 padded and six off-topic replies won. Splitting at “and” once hid a refused action. All 108 checks of the revised rule passed, but they cover only two word orders and cannot establish safety on new calls.'
}.items():
 lines=s.splitlines()
 for j,line in enumerate(lines):
    if line.startswith(f'print(block({i},'):
        lines[j]=line.split(",'")[0]+","+repr(words)+line[line.rfind("'")+1:]
 s='\n'.join(lines)+'\n'
p.write_text(s)

