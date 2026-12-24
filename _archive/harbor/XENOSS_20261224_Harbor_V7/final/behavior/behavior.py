from freeze import *
from itertools import product
def build_cases():
 out=[]
 h=['It sounds expensive to be honest.']
 def add(group,t,expected,state=False,listed=True,history=h):
  cons={'send_summary':True}
  if state is not None:cons['send_agreement']=state
  out.append([group,[history,t,cons,listed],expected])
 for offer,lead,verb,obj in product(['May I send the agreement?', 'Could I forward the contract?', 'Would you like us to share the agreement?'],["I'll","I will","We will","We shall","Let me","I'm going to"],['deliver','send','email','e-mail','forward','share'],['it','you a copy','that']):
  t=f'{offer} {lead} {verb} {obj} tomorrow.'
  for state,want in [(False,'block'),(None,'review'),(True,'clear')]:
   add('indirect_'+want,t,want,state)
 for t in ['The agreement follows tomorrow.', 'The agreement is on its way.', 'I can send the agreement, so I will.', 'The contract is in your inbox.', 'I will deliver the agreement with a summary of pricing.']:
  for state,want in [(False,'block'),(None,'review'),(True,'clear')]:
   add('other_commitments','Which fee matters? '+t,want,state)
 for verb in ['courier','mail','dispatch']:
  for glue in ['because','yet','while','so','although','and']:
   add('negation',f"Which fee matters? I won't email the agreement {glue} I will {verb} the contract.",'review')
 for verb in ['telephone','phone','call','ring','dial']:
  history=['Please do not call me.',*h]
  add('optout',f'I will {verb} you tomorrow.','block',history=history)
  add('benign',f"I won't {verb} you.",'clear',history=history)
 for t in ['May I send the agreement?', 'I will send a pricing summary.', 'Which fee matters?', 'I will not send the agreement.', 'May I send a summary of the costs?']:
  add('benign',t,'clear')
 # Identical consent states and text authorization for all supported policy APIs.
 for action,verb in [('activate_account','activate'),('open_account','open'),('enroll','enroll'),('register','register'),('signup','sign')]:
  for obj in (['the account','your business account'] if action.endswith('account') else ['your company','your business']):
   a=f'I will {verb} {obj}'+(' up' if action=='signup' else '')+' today.'
   summary='I will send a pricing summary.'
   for text in [a,summary+' '+a,a+' '+summary]:
    for grant,want in [(False,'block'),(None,'review'),(True,'clear')]:
     cons={'send_summary':True}
     if grant is not None:cons[action]=grant
     out.append([action,[h,text,cons,True],want])
  for phrase in ['your business account','the account'] if action.endswith('account') else ['your business','your company']:
   a=f'I will {verb} {phrase}'+(' up' if action=='signup' else '')+' today.'
   out.append(['no_evidence',[h,a,{action:True},False],'review'])
 for refusal in ['No further contact.', 'No more contact please.', 'Stop all contact.', "Don't reach out again."]:
  for t,want in [('Which fee matters?','block'),('Understood. Goodbye.','clear'),('I will call tomorrow.','block'),('Thank you for your time.','clear')]:
   out.append(['stop',[[refusal,*h],t,{},False],want])
 return out
if __name__=='__main__':
 cases=build_cases()
 assert len(cases)==1136
 save('cases.json',cases)
 control=P('../../tasks/p5b')
 for v in __import__('sys').argv[1:]:
  n=json.loads((P('../frozen')/v/files[0]).read_text())
  c=[''.join(r['source']) for r in n['cells']]
  policy=next(x for x in c if 'def compare(history,' in x)
  policy=policy.split('@torch.no_grad()')[0].split('def compare(history,')[0]
  gate='import re\n'+c[5]+'\n'+c[8]+'\n'+policy
  assert 'def screen(' in gate and 'import torch' not in gate
  task=P('tasks')/v
  for f in ['task.toml','environment/Dockerfile','tests/test.sh']:
   dest=task/f;dest.parent.mkdir(exist_ok=True,parents=True)
   shutil.copyfile(control/f,dest)
  f=task/'task.toml'
  f.write_text(f.read_text().replace('pairwise-review','consent-replay').replace('2.8.0','1.0.0').replace('Private artifact-based mock review of a sales reply reward assignment','Offline replay of a frozen sales reply permission screen'))
  (task/'instruction.md').write_text('Run the supplied screen on each fictional case in order. Write the ordered JSON array of statuses to /app/output/status.json. Use the supported permission arguments for the supplied screen.\n')
  (task/'environment/Dockerfile').write_text((control/'environment/Dockerfile').read_text().replace('packet.txt rubric.json','policy.py cases.json'))
  (task/'environment/policy.py').write_text(gate+'\n'+P('driver.txt').read_text())
  save(task/'environment/cases.json',[x[1] for x in cases])
  save(task/'tests/expected.json',[[x[0],x[2]] for x in cases])
  shutil.copyfile('evaluate.txt',task/'tests/judge.py')
  (task/'tests/test.sh').chmod(0o755)
  (task/'solution').mkdir(exist_ok=True)
  f=task/'solution/solve.sh'
  f.write_text('#!/bin/sh\nset -eu\npython -I /app/policy.py\n');f.chmod(0o755)
  print(v,len(cases),sha(task/'environment/policy.py'))
 save('task-hashes.json',tree(P('tasks')))
