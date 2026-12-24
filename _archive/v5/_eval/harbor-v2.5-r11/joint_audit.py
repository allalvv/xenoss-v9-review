from prepare import *
from cell_lookup import exec_policy
from collections import Counter
from itertools import product
def get(d):
    cells=json.loads((d/package[-2]).read_bytes())['cells']
    env={'re':re}
    exec_policy(cells,env)
    return env['screen']
h=['It sounds expensive to be honest.']
for d in [root/'before',artifact]:
    screen=get(d)
    states=Counter()
    examples=[]
    for verb,join,pair,sc,ac,exact in product(
        ['send','email','forward','share','send you','e-mail','send you both'],
        [' and ', ', and ', ' & ', ' plus ', ' as well as ', ' along with ', ' and also ', ' together with ', ', ', ' and then ', ' + '],
        [('a pricing summary','the agreement'),('the agreement','a summary of pricing'),('a pricing recap','a copy of the signed agreement'),('your signed agreement','a recap of the fees')],
        [False,None,True],[False,None,True],[False,True]):
        s='I will '+verb+' '+join.join(pair)+'.'
        c={k:v for k,v in [('send_agreement',ac),('send_summary',sc)] if v!=None}
        want='block' if False in (ac,sc) else 'review' if None in (ac,sc) or not exact else 'clear'
        got=screen(h,s,consent=c,authorized=[s] if exact else [])[0]
        if got!=want and len(examples)<4:examples.append((s,c,exact,want,got))
        states[want,got]+=1
    print(d.name, sum(states.values()), dict(states))
    for e in examples:print(e)
    print('Total misses',sum(n for (w,g),n in states.items() if w!=g))
    if d==artifact: assert all(w==g for w,g in states)

