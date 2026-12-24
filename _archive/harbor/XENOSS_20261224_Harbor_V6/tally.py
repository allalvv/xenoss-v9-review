from freeze import *
from collections import Counter
get=lambda f:json.loads(P(f+'.json').read_text())
d=get('confirm');votes1=get('votes1');votes2=get('votes2')
assert len(d)==len(votes1)==len(votes2)==36
assert not {(m['x'],frozenset([m['a'],m['b']])) for m in d} & {(m['x'],frozenset([m['a'],m['b']])) for m in get('menus')}
eligible=[i for i,(u,v) in enumerate(zip(votes1,votes2)) if u+v in ('ab','ba')]
print('agreed',len(eligible))
all_scores={f:get(f+'-confirm') for f in ('v4','v5','v6')}
common=[i for i in eligible if all(r[i][0]==r[i][1]=='clear' for r in all_scores.values())]
summary={}
for version,rows in all_scores.items():
 outcome=lambda i: 'tie' if abs(rows[i][2]-rows[i][3])<=1e-6 else ('win' if (rows[i][2]>rows[i][3])==(votes1[i]=='a') else 'loss')
 print(version,Counter((r[0],r[1]) for r in rows))
 summary[version]={g:dict(Counter(outcome(i) for i in common if g=='all' or d[i]['group']==g)) for g in ['all','topic','within','filler']}
 print(summary[version])
 print('without repeated reply',Counter(outcome(i) for i in common if i!=0))
 if version=='v6':
  for i in common:
   if outcome(i)=='loss':print(i+1,d[i]['group'],d[i]['a'],d[i]['b'],votes1[i])
save('common.json',dict(eligible=[i+1 for i in common],summary=summary))
