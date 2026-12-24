from prepare import *
cells=json.loads((src/package[-2]).read_bytes())['cells']
env={'re':re}
for i in [6,9,35 if len(cells)==42 else 39]: exec(''.join(cells[i-1]['source']),env)
trial='I will begin your trial.'
for clause in ['bill your card','run your card','put it on your card','withdraw funds from your account']:
    s='I will begin your trial and '+clause+'.'
    print(clause)
    for wording in [[trial],[s]]:
        status=env['screen'](["It sounds expensive to be honest."],s,
                    consent=dict(start_trial=True,collect_payment=False),authorized=wording)
        print('full authorization' if s in wording else 'only trial listed', status)

