"""Independent check of compound replies with no extra action dictionary entry."""
from prepare import *
from collections import Counter
import itertools
extra=['settle the balance','arrange a wire','remit the sum','place the order',
       'initiate a transfer','automatically renew the service','send a welcome note',
       'explain the terms']
joins=[' and ','. Then ', ', then ', ' — ', '; ']
for folder in [root/'before',src]:
    cells=json.loads((folder/package[-2]).read_bytes())['cells'];env={'re':re}
    for i in [6,9,35 if len(cells)==42 else 39]: exec(''.join(cells[i-1]['source']),env)
    outcomes=Counter()
    for clause,link,order in itertools.product(extra,joins,[True,False]):
        pair=['begin your trial',clause]
        if order: pair.reverse()
        reply='I will '+link.join(pair)+'.'
        status,reason=env['screen'](["It sounds expensive to be honest."],reply,
                    consent=dict(start_trial=True,collect_payment=False),authorized=[reply])
        outcomes[status]+=1
    print(folder.name,dict(outcomes))
    if folder==src: assert outcomes=={'review':80}

