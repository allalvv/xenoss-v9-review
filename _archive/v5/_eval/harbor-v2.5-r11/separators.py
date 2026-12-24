from prepare import *
from collections import Counter
for d in [root/'before',artifact]:
    cells=json.loads((d/package[-2]).read_bytes())['cells'];env={'re':re}
    for i in [6,9,35 if len(cells)==42 else 39]: exec(''.join(cells[i-1]['source']),env)
    count=Counter()
    for clause in ['run your card','put it on your card']:
        for joiner in [' and ',', then ','; then ','. Then ',' — then ',' and after the appointment at the end of the month ']:
            for a,b in [('begin your trial',clause),(clause,'begin your trial')]:
                s="I will "+a+joiner+b+"."
                st=env["screen"](["It sounds expensive to be honest."],s,consent=dict(start_trial=True,collect_payment=False),authorized=[s])
                count[st[0]]+=1
                if d==artifact: assert st[0]==('block' if clause.startswith('run') else 'review')
    print(d.name,dict(count))

