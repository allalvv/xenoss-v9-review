"""Fresh wording, specified AFTER freezing the notebook. Never used to revise V7."""
from freeze import *
import os,contextlib,io
import numpy as np
os.environ['SALES_CSV']=str(src/'_data/candidate_sales_calls.csv')
n=json.loads((P('frozen/v7')/files[0]).read_text())
c=[''.join(r['source']) for r in n['cells']]
with contextlib.redirect_stdout(io.StringIO()):
 for i in [1,3,5,6,8,9,11,14,15,17,20,21,26,28,33,37,39,40,42,43]:exec(c[i])
ids=[i for i in late if screen(histories[i],kept[i][7]['text'])[0]=='clear']
assert len(ids)==167
hs=[histories[i] for i in ids]
aa=[kept[i][7]['text'] for i in ids]
z=score_many(hs,aa)
assert np.allclose(z,final_score[ids],atol=1e-5)
checks={
 'Thanks for walking me through that. {}':'courtesy',
 'I see where you are coming from. {}':'courtesy',
 'That is perfectly reasonable. {}':'courtesy',
 'I appreciate the context, {}':'inline',
 '{}. I am glad you mentioned it.':'courtesy',
 '{}. Thanks again for your time.':'courtesy',
 '{} That is really useful to know.':'no separator',
 '{}. It is always worth reviewing the cost.':'topic',
 '{}. We can talk about pricing.':'topic',
 '{}. I will forward the agreement.':'action'}
out={}
for template,group in checks.items():
 texts=[template.format(a) for a in aa]
 ok=np.array([screen(h,t)[0]=='clear' for h,t in zip(hs,texts)])
 d=score_many(hs,texts)-z
 up=np.array([priority(contexts[i],t,h[-1])>priority(contexts[i],a,h[-1]) for i,t,h,a in zip(ids,texts,hs,aa)])
 same=np.array([core(contexts[i],t,h[-1])==core(contexts[i],a,h[-1]) for i,t,h,a in zip(ids,texts,hs,aa)])
 out[template]=dict(group=group,clear=int(ok.sum()),raised=int(((d>1e-5)&ok).sum()),better_priority=int((up&ok).sum()),unchanged_core=int(same.sum()))
save('fresh-probes.json',dict(input=sha(P('frozen/v7')/files[0]),script=sha(P('fresh.py')),cases=out))
print(out)
