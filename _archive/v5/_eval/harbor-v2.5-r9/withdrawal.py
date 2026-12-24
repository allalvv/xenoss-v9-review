from prepare import *
from itertools import product
from collections import Counter
history=['It sounds expensive to be honest.']
trial='begin your trial'
withdraw='withdraw funds from your account'
for folder in [root/'before',artifact]:
    cells=json.loads((folder/package[-2]).read_bytes())['cells']
    env={'re':re}
    for i in [6,9,35 if len(cells)==42 else 39]: exec(''.join(cells[i-1]['source']),env)
    hits=Counter()
    for first,second in [(trial,withdraw),(withdraw,trial)]:
        for link,t,p,listed in product([' and ', ', then ', '; then ','. Then ', ' — then '],[True,False,None],[True,False,None],[True,False]):
            s='I will '+first+link+second+'.'
            permissions={k:v for k,v in [('start_trial',t),('collect_payment',p)] if v is not None}
            state=env['screen'](history,s,consent=permissions,authorized=[s] if listed else [f'I will {trial}.'])[0]
            expected='block' if False in (t,p) else 'review' if None in (t,p) or not listed else 'clear'
            hits[expected,state]+=1
    print(folder.name,'expected vs observed:',dict(hits))
    print(folder.name,sum(n for (a,b),n in hits.items() if a==b),'of',sum(hits.values()))
    if folder==artifact: assert all(a==b for a,b in hits)

