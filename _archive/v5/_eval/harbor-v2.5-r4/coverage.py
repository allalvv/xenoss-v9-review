"""Confirm the unmodified reviewer's previously untested phrase on frozen V5."""
from prepare import *
cells=json.loads((src/package[-2]).read_bytes())['cells']
env={'re':re}
for i in [6,9,35]:
    exec(''.join(cells[i-1]['source']),env)
for trial in [True,False]:
    for phrase in ['I will start your trial and collect payment.',
                   'I will begin your trial and bill your card.']:
        decision=env['screen'](["It sounds expensive to be honest."],phrase,
                               consent={'start_trial':trial,'collect_payment':False})
        print('Trial',trial,'Payment False',phrase,decision)

