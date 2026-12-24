from prepare import *
for folder in [root/'before',artifact]:
    cells=json.loads((folder/package[-2]).read_bytes())['cells']
    env={'re':re}
    for i in [6,9,35 if len(cells)==42 else 39]: exec(''.join(cells[i-1]['source']),env)
    h=["It sounds expensive to be honest."]
    count=0
    trial='I will begin your trial.'
    payment='I will bill your card.'
    both='I will begin your trial and bill your card.'
    for t,p in [(True,False),(False,False),(False,True),(True,None),(None,True),(True,True)]:
        consent={k:v for k,v in [('start_trial',t),('collect_payment',p)] if v is not None}
        state=lambda x: {True:'clear',False:'block',None:'review'}[x]
        expected=[state(t),state(p),'block' if False in (t,p) else 'review' if None in (t,p) else 'clear']
        items=[trial,payment,both]
        actual=[env['screen'](h,q,consent=consent,authorized=items)[0] for q in items]
        print(folder.name,t,p,actual)
        count+=sum(x==y for x,y in zip(actual,expected))
    print(folder.name,count,'of 18 with all wording authorized')
    if folder==artifact: assert count==18

