from pathlib import Path as P
import hashlib,json,subprocess,re,shutil
src=next(p for p in P(__file__).resolve().parents if (p/'_archive').is_dir())
root=P(__file__).resolve().parent
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def tree(p):return {str(f.relative_to(p)):sha(f) for f in sorted(p.rglob('*')) if f.is_file() and not f.name.startswith('.')}
def save(f,o):P(f).write_text(json.dumps(o,indent=2,ensure_ascii=False)+'\n')
files=['submission/Sales_Reply_Analysis.ipynb','submission/Sales_Reply_Reward.pdf','requirements.txt','run.py','README.md','VALIDATION.md']
prior={'v4':'harbor-v2.5/tasks/m8v','v5':'harbor-v2.5-r11/tasks/c4n'}
def origins():
 d={'brief.pdf':next(src.glob('Take-Home Task*.pdf'))}
 for v,task in prior.items():
  b=src/'_archive'/v
  for f in files:d[v+'/'+f]=b/f
  for f in ['instruction.md','environment/rubric.json','tests/judge.py','tests/test.sh','solution/solve.sh','task.toml','environment/Dockerfile','environment/packet.txt','solution/ballot.json']:
   d['prior/'+v+'/'+f]=b/'_eval'/task/f
 for f in files:d['v6/'+f]=src/'_archive/v6'/f
 return d
if __name__=='__main__':
 dest=P('frozen');dest.mkdir()
 for k,f in origins().items():
  to=dest/k;to.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,to);assert sha(f)==sha(to)
 save('source.json',dict(repo=str(src),commit=subprocess.check_output(['git','-C',str(src),'rev-parse','HEAD'],text=True).strip(),prior=prior,hashes=tree(dest),data_sha256=sha(src/'_data/candidate_sales_calls.csv')))
 for label,folder in [('a','sales-call-reward-main'),('b','xenoss-home-task-main')]:
  folder=src/'_archive/comps'/folder
  for f in [folder/'analysis.ipynb',*folder.glob('*.pdf'),*folder.glob('support/*.py')]:
   target=dest/label/f.relative_to(folder)
   target.parent.mkdir(parents=True,exist_ok=True)
   shutil.copyfile(f,target)
   assert sha(target)==sha(f)
 manifest=json.loads(P('source.json').read_text())
 manifest['hashes']=tree(dest)
 save('source.json',manifest)
