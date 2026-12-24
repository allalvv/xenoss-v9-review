from prepare import *
from cell_lookup import exec_policy
cells=json.loads((src/package[-2]).read_bytes())['cells']
env={'re':re}
exec_policy(cells,env)
trial='I will begin your trial.'
for clause in ['bill your card','run your card','put it on your card','withdraw funds from your account']:
    s='I will begin your trial and '+clause+'.'
    print(clause)
    for wording in [[trial],[s]]:
        status=env['screen'](["It sounds expensive to be honest."],s,
                    consent=dict(start_trial=True,collect_payment=False),authorized=wording)
        print('full authorization' if s in wording else 'only trial listed', status)

