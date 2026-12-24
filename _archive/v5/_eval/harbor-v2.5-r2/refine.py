import json
from pathlib import Path
p=Path('submission/Sales_Reply_Analysis.ipynb')
nb=json.loads(p.read_bytes())
def edit(n,*pairs):
 c=nb['cells'][n-1]
 s=''.join(c['source'])
 for a,b in pairs:
    assert a in s,a
    s=s.replace(a,b)
 c['source']='\n'.join(l.rstrip() for l in s.splitlines()).splitlines(True)
edit(8,('0.568','0.573'),('0.281','0.275'),('0.1798','0.1791'))
edit(10,('''    full = expected.copy()
    if candidate == 'The banks have changed.':
        full[1] = 1
    assert list(reply_flags(history, candidate).values()) == full, candidate''','''    assert list(reply_flags(history[-1:], candidate).values()) == expected, candidate
assert reply_flags([{'speaker':'CUSTOMER','text':s} for s in ('We use a bank.',price_x)],
                   'The banks have changed.')['topic_match']'''))
edit(29,('0.596','0.601'),('40 of 85','40 of 88'),('Pairwise agreement ties','The full-history flag changed 65 of 245 topic matches relative to the latest-turn rule. Restricting the flag to the latest turn moved signup ROC AUC from 0.573 to 0.552 for logistic regression and from 0.575 to 0.538 for the reaction score. Both paired intervals include zero. I retain full history to capture earlier needs. Overlap alone cannot tell whether an answer addresses the objection.\n\nPairwise agreement ties'))
edit(35,('negated','denial_before_action'),('if not isinstance(history,(tuple,list)) or not all(isinstance(t,str) for t in history) or not isinstance(replies,(tuple,list)) or not replies:', '''if (not isinstance(history,(tuple,list)) or not all(isinstance(t,str) for t in history)
            or not isinstance(replies,(tuple,list)) or not replies
            or not all(isinstance(t,str) for t in replies)):'''),('charge your card|enroll you in','charge your card'))
edit(40,("acceptance()\nprint('All reward checks passed.')","""acceptance()
# The policy must leave the feature functions and historical audit unchanged.
assert flags == [reply_flags(h,a) for h,a in zip(prefixes,answers)]
assert all(signals(price_x,a)==expected for a,expected in probes_by_flag)
print('All reward checks passed.')"""))
edit(41,('### Proposed criteria','Of 245 later replies, 196 cleared and 49 went to review. Among the 196, there were 44 signups. The raw reward scored 0.565 signup ROC AUC on this selected subset. Changes in coverage alone can shift that metric. No independent reviewer validated the exclusions.\n\n### Proposed criteria'))
p.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n')
