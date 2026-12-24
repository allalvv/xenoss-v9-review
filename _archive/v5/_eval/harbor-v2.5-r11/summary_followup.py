from prepare import *
from cell_lookup import exec_policy
cells=json.loads((src/package[-2]).read_bytes())['cells']
env={'re':re}
exec_policy(cells,env)
h=['It sounds expensive to be honest.']
for offer in ['May I send you a summary of the costs?', 'I can send you a pricing summary.']:
    for tail in ['', "I'll send it today.", "I'll send that today.", "I'll send one today.", "I'll email one tonight.", "I'll send the pricing summary now.", "I won't send one without permission."]:
        s=(offer+' '+tail).strip()
        print(s,[env['screen'](h,s,consent=consent,authorized=[s])[0] for consent in ({},{'send_summary':False},{'send_summary':True})])

