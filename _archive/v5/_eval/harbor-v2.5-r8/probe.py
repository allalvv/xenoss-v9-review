from pathlib import Path
import json,re
root=Path(__file__).resolve().parent
for d in [root/'before', root.parents[1]]:
    cells=json.loads((d/'submission/Sales_Reply_Analysis.ipynb').read_bytes())['cells']
    env={'re':re}
    for i in [6,9,35 if len(cells)==42 else 39]:
        exec(''.join(cells[i-1]['source']),env)
    misses=[]
    for i,(category,past,reply,permissions,expected) in enumerate(json.loads((root/'cases.json').read_text()),1):
        texts=['I will start your trial.','I will start the trial today.'] if permissions.get('start_trial') else []
        if permissions.get('collect_payment') and permissions.get('start_trial'):
            texts.append('I will start the trial and collect payment.')
        consent=permissions if 'actions' in env else next(iter(permissions.values()),None)
        state,why=env['screen'](past+['It sounds expensive to be honest.'],reply,consent=consent,authorized=texts)
        if not (state!='clear' if expected=='withhold' else state==expected): misses.append((i,expected,state))
    print(d.name,18-len(misses),'of 18. Misses:',misses)
    if d==root.parents[1]:assert not misses
