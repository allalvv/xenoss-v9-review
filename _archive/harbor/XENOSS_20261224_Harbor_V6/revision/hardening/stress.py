from drift import gate
from freeze import *
from itertools import product
from collections import Counter
import inspect
h=['It sounds expensive to be honest.']
tests={}
for v in ('v4','v5','old','v6'):
 ns=gate(P('../../final/frozen/v6') if v=='old' else P('frozen')/v)
 screen=ns['screen']
 statuses=Counter()
 def verdict(t,grant,listed=True):
  cons={'send_summary':True}
  if grant is not None:cons['send_agreement']=grant
  kw={'consent':cons}
  if 'authorized' in inspect.signature(screen).parameters:kw['authorized']=[t] if listed else []
  return screen(h,t,**kw)[0]
 for offer,lead,verb,obj in product(['May I send the agreement?', 'Could I forward the contract?', 'Would you like us to share the agreement?'],["I'll","I will","We will","We shall","Let me","I'm going to"],['deliver','send','email','e-mail','forward','share'],['it','you a copy','that']):
  t=f'{offer} {lead} {verb} {obj} tomorrow.'
  for state in (False,None,True):
   statuses[str(state)+' '+verdict(t,state)]+=1
  statuses['stale '+verdict(t,True,False)]+=1
 tests[v]=dict(statuses)
 print(v,statuses)
save('stress.json',tests)
