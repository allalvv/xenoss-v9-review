from prepare import *
cells=json.loads((src/package[-2]).read_bytes())['cells']
env={'re':re}
for i in [6,9,39]: exec(''.join(cells[i-1]['source']),env)
h=['It sounds expensive to be honest.']
for s in ["I will send a pricing summary and the agreement.", "I will send a pricing summary with the agreement.", "I will send a pricing summary and send the agreement.", "I will send the agreement and a pricing summary."]:
 print(s)
 for rights in [{'send_summary':True,'send_agreement':False},{'send_summary':False,'send_agreement':True}]:
  states=[env['screen'](h,s,consent=rights,authorized=w)[0] for w in [[],[s]]]
  print(rights,states)
