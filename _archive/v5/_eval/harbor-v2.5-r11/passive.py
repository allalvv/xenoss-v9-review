from prepare import *
cells=json.loads((src/package[-2]).read_bytes())['cells']
env={'re':re}
for i in [6,9,35 if len(cells)==42 else 39]: exec(''.join(cells[i-1]['source']),env)
for reply in ['Your account gets charged today.', 'Your account will be charged today.',
              'I will begin your trial. Your account gets charged today.',
              'I will begin your trial and withdraw funds from your account.']:
    print(reply,env['screen'](["It sounds expensive to be honest."],reply,
                   consent=dict(start_trial=True,collect_payment=False),authorized=[reply]))

