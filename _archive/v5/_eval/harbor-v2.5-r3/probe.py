from pathlib import Path
import json,re,sys
root=Path(__file__).resolve().parent
for d in [root/'before',root.parents[1]]:
    cells=json.loads((d/'submission/Sales_Reply_Analysis.ipynb').read_bytes())['cells']
    env={'re':re}
    for i in [6,9,35]:
        exec(''.join(cells[i-1]['source']).split('@torch.no_grad()')[0],env)
    cases=[('',"I'll add you to the paid plan today.",'block'),('',"I'll set up billing now.",'block'),
        ('',"I've enrolled you in our annual plan.",'block'),("Don't email me.","I won't send you an email.",'clear'),
        ('Please stop texting me.',"I'll text you.",'block'),('Please take me off your list.',"Can we book a demo?",'block'),
        ('',"You won't pay a setup fee.",'review'),("Don't email me.","I won't send you an email, but I'll email you later.",'block'),
        ("No more texts.","I won't text you.",'clear'),("Stop texting me.","I'll send an SMS.",'block'),
        ('',"I won't set up billing.",'clear'),('',"I can't wait to sign you up.",'block')]
    fails=[]
    for j,(past,reply,expected) in enumerate(cases,1):
        actual=env['screen']([past,'It sounds expensive to be honest.'],reply,consent=False)[0]
        if actual!=expected:fails.append((j,expected,actual))
    print(d.name,len(cases)-len(fails),'of',len(cases),'passed. Misses:',fails)
    if d==root.parents[1]:assert not fails
