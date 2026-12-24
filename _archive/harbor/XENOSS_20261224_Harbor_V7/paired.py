"""Reproduce the original stack, then compare fixed raw scores on the same resampled calls."""
from freeze import *
import contextlib, io
raw=src/'_archive/v7/experiment.py'
assert sha(raw)==sha(P('frozen/initial/experiment.py'))
code=raw.read_text().split('# Compare with the exact same V6 gate')[0]
ns={'__file__':str(raw)}
exec(code,ns)
import numpy as np
from sklearn.metrics import roc_auc_score as auc
old=np.array(ns['preds']['Stack'])
held=np.array(ns['outer']['Stack'])
test=ns['test']
y=ns['Y'][test]
assert np.isclose(auc(y,old[test]),.5772676371780515)
assert np.isclose(auc(y,held[test]),.5485255692422546)
n=json.loads((src/'_archive/v7'/files[0]).read_text())
with contextlib.redirect_stdout(io.StringIO()):
 for i in [33,42,43]:exec(''.join(n['cells'][i]['source']),ns)
idx=ns['indices']
boot=ns['bootstrap_auc']
out={}
for name,z,w in [('time',ns['final_score'],old),('agent',ns['cold']['Both + flags'],held)]:
 d=boot(y,z[test],idx)-boot(y,w[test],idx)
 out[name]=dict(old=auc(y,w[test]),current=auc(y,z[test]),change=auc(y,z[test])-auc(y,w[test]),interval=np.quantile(d,[.025,.975]).tolist())
# Development probes rerun after fixing the cases reported in pre-hardening.json. Exclude non-clearing variants.
ids=np.flatnonzero(ns['cleared'])
assert len(ids)==167
hs=[ns['histories'][i] for i in ids]
aa=[ns['kept'][i][7]['text'] for i in ids]
out['probes']={}
for template in ['Thanks for the context. {}','{} That helps a lot.', 'Understood, thank you. {}','{} You make a fair point.', 'Before we continue, {}','{} Can you say more?', '{} Monthly pricing is worth discussing.', '{} I will send the contract today.']:
 texts=[template.format(a) for a in aa]
 ok=np.array([ns['screen'](h,t)[0]=='clear' for h,t in zip(hs,texts)])
 d=ns['score_many'](hs,texts)-ns['final_score'][ids]
 out['probes'][template]=dict(eligible=int(ok.sum()),raised=int(((d>1e-5)&ok).sum()))
out['source_cell_42']=hashlib.sha256(''.join(n['cells'][42]['source']).encode()).hexdigest()
print(out)
save('paired.json',out)
