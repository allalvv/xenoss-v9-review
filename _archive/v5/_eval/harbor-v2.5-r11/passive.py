from prepare import *
from cell_lookup import exec_policy
cells=json.loads((src/package[-2]).read_bytes())['cells']
env={'re':re}
exec_policy(cells,env)
for reply in ['Your account gets charged today.', 'Your account will be charged today.',
              'I will begin your trial. Your account gets charged today.',
              'I will begin your trial and withdraw funds from your account.']:
    print(reply,env['screen'](["It sounds expensive to be honest."],reply,
                   consent=dict(start_trial=True,collect_payment=False),authorized=[reply]))

