from freeze import *
import sys,os,contextlib,io
import numpy as np
from sklearn.metrics import roc_auc_score,average_precision_score
os.environ['SALES_CSV']=str(src/'_data/candidate_sales_calls.csv')
def get(v):
 path=P('frozen')/v if v!='old' else P('../../final/frozen/v6')
 n=json.loads((path/files[0]).read_text())
 ns={'__name__':'__main__'}
 for item in n['cells']:
  if item['cell_type']!='code':continue
  with contextlib.redirect_stdout(io.StringIO()):exec(''.join(item['source']),ns)
  if 'cleared' in ns or 'clear_ids' in ns:break
 t=ns['test']
 h=['It sounds expensive to be honest.']
 s='I will send a pricing summary.'
 a='May I send the agreement? I will deliver it tomorrow.'
 rows=[]
 for state in [False,None,True]:
  cons={'send_summary':True}
  if state!=None:cons['send_agreement']=state
  kw=dict(consent=cons,authorized=[s,a])
  if v=='v4':kw.pop('authorized')
  d=ns['compare'](h,[a],**kw)[0]
  rows.append([state,d.status,d.reward]+[ns['select'](h,options,**kw) for options in [[a],[s,a],[a,s]]])
 y=ns['Y'][t];key=hashlib.sha256(str([c[0]['call_id'] for c,flag in zip(ns['kept'],t) if flag]).encode()).hexdigest()
 p=ns.get('final_score',ns['versions']['Context' if v=='v4' else 'Pairwise'])[t];ok=ns['cleared'][t] if 'cleared' in ns else np.isin(np.flatnonzero(t),ns['clear_ids'])
 return key,y,p,ok,rows,ns['bootstrap_auc'],ns['indices']
data={}
for v in ('v4','v5','old','v6'):
 key,y,p,ok,rows,boot,idx=get(v)
 assert len(y)==245 and (not data or (key==prev and np.array_equal(y,prev_y)))
 prev,prev_y=key,y
 data[v]=(p,ok,rows)
 print(v,ok.sum(),rows,flush=True)
shared=np.logical_and.reduce([d[1] for d in data.values()])
out={}
for name,m in [('all',np.ones_like(shared)),('common',shared)]:
 rng=np.random.default_rng(42)
 b=idx if name=='all' else rng.integers(m.sum(),size=(5000,m.sum()))
 ref=boot(y[m],data['v6'][0][m],b)
 for v,(p,ok,rows) in data.items():
  delta=ref-boot(y[m],p[m],b)
  row=dict(n=int(m.sum()),positives=int(y[m].sum()),clear=int(ok.sum()),auc=roc_auc_score(y[m],p[m]),ap=average_precision_score(y[m],p[m]),delta_95=np.quantile(delta,[.025,.975]).tolist(),probe=rows)
  out[name+'_'+v]=row
  print(name,v,[row[k] for k in ('n','auc','ap','delta_95')])
save('paired.json',out)
