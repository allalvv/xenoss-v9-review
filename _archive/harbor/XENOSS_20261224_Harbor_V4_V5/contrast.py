from freeze import *
import sys,os,nbformat,tempfile,copy
from nbclient import NotebookClient
extra="""import itertools,json
def contrast():
    p=list(cases);a=list(cases.values())
    def grid(x):
        row=compare([x],a)
        reverse=compare([x],a[::-1])[::-1]
        assert all(d.status=='clear' for d in row+reverse)
        assert np.allclose([d.reward for d in row],[d.reward for d in reverse],atol=1e-5)
        return [d.reward for d in row]
    table=[grid(x) for x in p]
    topics=[[int(signals(x,t)[1]) for t in a] for x in p]
    def outcome(t,i,j):
        x,y=t[i][i]-t[i][j],t[j][j]-t[j][i]
        return 'tie' if min(abs(x),abs(y))<=1e-6 else ('same' if x*y<0 else 'right' if x>0 else 'wrong')
    rows=[[i,j,len(a[i].split())==len(a[j].split()),outcome(table,i,j),outcome(topics,i,j)] for i,j in itertools.combinations(range(len(p)),2) if family[p[i]]!=family[p[j]]]
    def key(i):
        seq=[t['text'] for t in prefixes[i] if t['speaker']=='CUSTOMER']
        return tuple(clean(t) for t in seq[:-1] if clean(t)),normalize_objection(seq[-1])
    audit={k:[len(ps),sum(key(i)==key(j) for i,j in ps),sum(len(answers[i].split())>len(answers[j].split()) for i,j in ps)] for k,ps in pairs.items()}
    new='Context' not in versions
    score=versions['Pairwise' if new else 'Context']
    mask=cleared if new else np.isin(np.arange(len(kept)),clear_ids)
    import hashlib
    return dict(order=hashlib.sha256(json.dumps(list(cases.items())).encode()).hexdigest(),contrasts=rows,pairs=audit,price_owner=[[table[i][j] for j in (3,6)] for i in (3,6)],target=Y[test].tolist(),eligible=mask[test].tolist(),scores=score[test].tolist(),hybrid=versions['Pairwise'][test].tolist())
print(json.dumps(contrast()))"""
if __name__=='__main__':
 temp=sys.argv[1]
 os.environ.update(SALES_CSV=str(src/'_data/candidate_sales_calls.csv'),JUPYTER_PATH=str(P(sys.prefix)/'share/jupyter'),MPLBACKEND='Agg')
 from collections import Counter
 import numpy as np
 from scipy.stats import rankdata
 from sklearn.metrics import roc_auc_score,average_precision_score
 reports={}
 for v in ['v4','v5']:
  if sys.argv[2]!=v:
   if sys.argv[2]=='summary':reports[v]=json.loads((P(temp)/(v+'.json')).read_text())
   continue
  n=nbformat.read('frozen/'+v+'/'+files[0],4)
  n.cells.append(nbformat.v4.new_code_cell(extra))
  try:NotebookClient(n,kernel_name='python3',resources={'metadata':{'path':temp}},timeout=400,record_timing=False).execute(transport_encryption='required')
  except Exception as e: print(type(e).__name__,str(e)[-350:]);raise SystemExit(1)
  r=json.loads(n.cells[-1].outputs[-1].text)
  np.savez(P(temp)/(v+'.npz'),**{k:r.pop(k) for k in ['target','eligible','scores','hybrid']})
  for name,sub in [('all',r['contrasts']),('equal',[row for row in r['contrasts'] if row[2]])]:
   r[name]=[Counter(row[j] for row in sub) for j in (3,4)]
  print(v,r['all'],r['equal'],r['pairs'],r['price_owner'],flush=True)
  save(P(temp)/(v+'.json'),r)
 if sys.argv[2]!='summary':sys.exit(0)
 assert reports['v4']['order']==reports['v5']['order']
 left,right=[np.load(P(temp)/(v+'.npz')) for v in ['v4','v5']]
 y=left['target'];assert np.array_equal(y,right['target'])
 s4,s5=left['scores'],right['scores']
 idx=np.random.default_rng(42).integers(len(y),size=(5000,len(y)))
 def auc(s):
  z=y[idx];q=z.sum(axis=1)
  return ((z*rankdata(s[idx],axis=1)).sum(axis=1)-q*(q+1)/2)/(q*(len(y)-q))
 def compare(mask):
  return dict(n=int(mask.sum()),positive=int(y[mask].sum()),auc=[roc_auc_score(y[mask],s[mask]) for s in (s4,s5)],ap=[average_precision_score(y[mask],s[mask]) for s in (s4,s5)])
 reports.update(full=compare(np.ones_like(y,dtype=bool)),shared=compare(left['eligible']&right['eligible']),hybrid_max_delta=float(abs(left['hybrid']-right['hybrid']).max()),delta_95=np.quantile(auc(s5)-auc(s4),[.025,.975]).tolist())
 print({k:x for k,x in reports.items() if not k.startswith('v')})
 save('contrast.json',reports)
