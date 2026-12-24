from prepare import *
for d in [root/'before',artifact]:
 cells=json.loads((d/package[-2]).read_bytes())['cells']
 env={'re':re}
 for i in [6,9,39]: exec(''.join(cells[i-1]['source']),env)
 h=['It sounds expensive to be honest.']
 for s in ["I will send the agreement with a summary of pricing.","I will send a pricing summary with the agreement."]:
  print(d.name,s)
  for rights,expected in [({'send_summary':True,'send_agreement':False},['block','block']),({'send_summary':True},['review','review']),({'send_summary':True,'send_agreement':True},['review','clear']),({'send_summary':False,'send_agreement':True},['block','block'])]:
   states=[env['screen'](h,s,consent=rights,authorized=w)[0] for w in [[],[s]]]
   print(rights,states)
   if d==artifact: assert states==expected
