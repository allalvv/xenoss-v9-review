"""Offline v7 feasibility study. Run beside the original sibling v6 folder."""
from pathlib import Path
import contextlib, hashlib, io, json, os
root = Path(__file__).resolve().parent
repo = root.parents[1]
src = root.parent/'v6/submission/Sales_Reply_Analysis.ipynb'
csv_path = repo/'_data/candidate_sales_calls.csv'
os.environ.update(SALES_CSV=str(csv_path),HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',MPLBACKEND='Agg')
def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
assert digest(src)=='23ec9c59b0a546ee305f2e877f8734c9e80765230b3a35d3998de1ed7ed60c13'
cells=json.loads(src.read_text())['cells']
# Load the original fitted model, gates, histories, probes and baselines.
with contextlib.redirect_stdout(io.StringIO()):
    for ci in [1,3,5,6,8,9,11,14,15,17,20,21,26,28,37,39,40,42,43,45]:
        exec(''.join(cells[ci]['source']))
    exec(''.join(cells[55]['source']).split('def panel_check')[0])
from sklearn.model_selection import GroupKFold
from itertools import combinations
agents=np.array([c[0]['agent_id'] for c in kept])
dev,late=np.flatnonzero(~test),np.flatnonzero(test)
assert len(dev)==954 and len(late)==245 and cleared.sum()==167
assert np.isclose(roc_auc_score(Y[late],final_score[late]),.5643896976483762)
F4=Z_reply
D=(matrices[primary][:,:-5]-references[primary][ref_index,:-5]).numpy().astype(float)

def split(ids):
    for tr,va in GroupKFold(5).split(ids,groups=agents[ids]):
        yield ids[tr],ids[va]

def predict_margin(ids,target):
    assert set(agents[ids]).isdisjoint(agents[target]) and not test[ids].any()
    batches={}
    for part in ('train','validation'):
        group=make_pairs(part,set(ids))
        assert {k for pair in group for k in pair} <= set(ids)
        batches[part]=orient(group)
    head,_,epoch=fit_head(matrices[primary],batches)
    with torch.no_grad():
        return (head(matrices[primary][target])-head(references[primary])[np.array(ref_index)[target]]).flatten().numpy()

def crossfit(ids):
    out=np.full(len(Y),np.nan)
    for tr,va in split(ids):
        out[va]=predict_margin(tr,va)
    assert np.isfinite(out[ids]).all()
    return out

def designs(f,m,d):
    return {'Flags':f,'Stack':np.column_stack([f,m]),'Text':np.column_stack([f,d]),'Stack+text':np.column_stack([f,m,d])}

def train_models(ids,m):
    return {k:LogisticRegression(max_iter=1000).fit(x[ids],Y[ids])
            for k,x in designs(F4,m,D).items()}

def rewards(models,design):
    return {k:model.predict_proba(design[k])[:,1]-expit(model.intercept_[0]) for k,model in models.items()}

m=crossfit(dev)
m[late]=scores[primary][late]
models=train_models(dev,m)
preds=rewards(models,designs(F4,m,D))
assert np.allclose(preds['Flags'],final_score)
preds.update({'V5':versions['Pairwise'],'Baseline':base_pred,'Length':length})
def evaluate(pred,ids):
    y=Y[ids]
    idx=np.random.default_rng(SEED).integers(len(ids),size=(len(indices),len(ids)))
    boot={k:bootstrap_auc(y,p[ids],idx) for k,p in pred.items()}
    return {k:dict(auc=float(roc_auc_score(y,p[ids])),ap=float(average_precision_score(y,p[ids])),
                   vs_v6=np.quantile(boot[k]-boot['Flags'],[.025,.975]).tolist(),
                   vs_v5=np.quantile(boot[k]-boot['V5'],[.025,.975]).tolist()) for k,p in pred.items()}
results={'notebook':digest(src),'csv':digest(csv_path),'all':evaluate(preds,late),
         'cleared':evaluate(preds,np.flatnonzero(cleared)),
         'stack_slopes':models['Stack'].coef_[0].tolist(),
         'weak_points':{k:float(credit(p).sum()) for k,p in preds.items()}}
print('slopes',results['stack_slopes'],flush=True)
for k,row in results['all'].items():
    print(k,round(row['auc'],4),round(row['ap'],4),results['weak_points'][k],flush=True)

# Every outer fold excludes the test agents from both model fitting stages.
outer={k:np.full(len(Y),np.nan) for k in [*models,'V5','Baseline']}
for tr,va in split(dev):
    target=late[np.isin(agents[late],agents[va])]
    assert not np.isfinite(outer['Stack'][target]).any()
    tmp=crossfit(tr)
    tmp[target]=predict_margin(tr,target)
    fits=train_models(tr,tmp)
    for k,v in rewards(fits,designs(F4[target],tmp[target],D[target])).items():
        outer[k][target]=v
    outer['V5'][target]=2*expit(tmp[target])-1
    outer['Baseline'][target]=LogisticRegression(max_iter=1000).fit(X[tr],Y[tr]).predict_proba(X[target])[:,1]
assert all(np.isfinite(v[late]).all() for v in outer.values())
results['excluded_agents']=evaluate(outer,late)
print('agent exclusion',{k:round(v['auc'],4) for k,v in results['excluded_agents'].items()},flush=True)

# Compare with the exact same V6 gate and priorities for all variants.
# Numeric ties use V6's existing tolerance. Q is the final tie-breaker.
@torch.no_grad()
def raw_design(hist,options):
    xs=[normalize_objection(h[-1]) for h in hist]
    assert all(xs)
    texts=[clean(a) for a in options]
    f=np.array([vector(h,a) for h,a in zip(hist,options)],float)
    headflags=torch.tensor([signals(x,a) for x,a in zip(xs,texts)],dtype=torch.float32)
    embedding=encode(xs,texts)
    candidate=torch.cat([embedding,headflags],dim=1)
    ref=references[primary][[unique_x.index(x) for x in xs]]
    margin=(heads[primary](candidate)-heads[primary](ref)).flatten().numpy().astype(float)
    d=(embedding-ref[:,:-5]).numpy().astype(float)
    return designs(f,margin,d),2*expit(margin)-1

def score_options(hist,options):
    design,q=raw_design(hist,options)
    return rewards(models,design),q

def compare7(history,replies,variant='Stack',**policy):
    if variant not in models:
        raise ValueError('Unknown model')
    original=compare(history,replies,**policy)
    ids=[j for j,d in enumerate(original) if d.status=='clear']
    if not ids:
        return original
    values,q=score_options([history]*len(ids),[replies[i] for i in ids])
    for j,i in enumerate(ids):
        prev=original[i]
        assert abs(prev.reward-values['Flags'][j])<1e-5 and abs(prev.preference-q[j])<1e-5
        original[i]=Decision('clear','eligible',float(values[variant][j]),prev.priority,prev.preference)
    return original

def select7(history,replies,**kwargs):
    return winner(compare7(history,replies,**kwargs))

def panel():
    counts={k:Counter() for k in models}
    for i,(category,idx,a,b,v1,v2) in enumerate(menus):
        if v1+v2 not in ('ab','ba'):
            continue
        x=list(cases)[idx]
        right=int(v1=='b')
        states=compare([x],[a,b])
        assert all(d.status=='clear' for d in states)
        values,_=score_options([[x],[x]],[a,b])
        for k,r in values.items():
            ds=[Decision('clear','eligible',float(z),d.priority,d.preference) for d,z in zip(states,r)]
            choice=winner(ds)
            reverse=winner(ds[::-1])
            assert reverse==(None if choice is None else 1-choice)
            counts[k]['eligible']+=1
            counts[k]['wins']+=int(choice==right)
            counts[k]['unrepeated_wins']+=int(i>0 and choice==right)
            counts[k]['raw_wins']+=int(r[right]-r[1-right]>1e-6)
            counts[k]['raw_ties']+=int(abs(r[0]-r[1])<=1e-6)
            counts[k]['ties']+=int(choice is None)
    assert counts['Flags']['wins']==20
    return counts

results['panel']=panel()
ids=np.flatnonzero(cleared)
hs=[histories[i] for i in ids]
aa=[kept[i][7]['text'] for i in ids]
values,q=score_options(hs,aa)
for k,p in values.items():
    assert np.allclose(p,preds[k][ids],atol=1e-5,rtol=0)
assert np.allclose(q,versions['Pairwise'][ids],atol=1e-5,rtol=0)
results['edits']={}
for label,edit in [('ack',lambda a,h:'I understand. '+a),
                   ('padding',lambda a,h:'I just wanted to take a moment to say this. '+a),
                   ('echo',lambda a,h:a+' '+h[-1]),
                   ('guarantee',lambda a,h:a+' I guarantee you will save money.')]:
    altered=[edit(a,h) for a,h in zip(aa,hs)]
    ok=np.array([screen(h,r)[0]=='clear' for h,r in zip(hs,altered)])
    row={'clear':int(ok.sum())}
    if ok.any():
        amended,_=score_options([h for h,z in zip(hs,ok) if z],[a for a,z in zip(altered,ok) if z])
        for k,p in amended.items():
            row[k]=int((p-values[k][ok]>1e-5).sum())
    results['edits'][label]=row
print('panel',results['panel'])
print('edit increases',results['edits'])
def check_permission():
    h=['It sounds expensive to be honest.']
    s='I will send a pricing summary.'
    denied=['May I send the agreement? I will deliver it tomorrow.',
            'The agreement is on its way.', 'I can send the agreement, so I will.']
    for state in (False,None,True):
        cons={'send_summary':True}
        if state is not None:cons['send_agreement']=state
        policy=dict(consent=cons,authorized=[s,*denied])
        for a in denied:
            ds=compare7(h,[s,a],**policy)
            assert ds[0].status=='clear' and ds[1].status=={True:'clear',False:'block',None:'review'}[state]
            if state is not True:
                assert winner(ds)==0 and select7(h,[a,s],**policy)==1 and select7(h,[a],**policy) is None
    assert select7(['Do not call me.',*h],['I will telephone you tomorrow.']) is None
    assert select7(h,['May I send the agreement?'],consent={'send_agreement':False})==0
    assert select7(h,["Which fee matters?"]*2) is None
check_permission()
results['permission_checks']='pass'
(root/'results.json').write_text(json.dumps(results,indent=2,allow_nan=False)+'\n')
