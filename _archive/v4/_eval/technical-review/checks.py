# Extra cell run only by audit.py after the unchanged submission. Export aggregates only.
import json
from itertools import product
report={}
def check_policy():
    h='It sounds expensive to be honest.'
    items=['I will start your trial.', 'I will collect payment.', 'How do you handle receipts?']
    label={True:'clear',None:'review',False:'block'}
    total=0
    for trial,payment in product(label,repeat=2):
        permissions={k:v for k,v in zip(['start_trial','collect_payment'],[trial,payment]) if v is not None}
        want=[label[trial],label[payment],'clear']
        for order in [[0,1,2],[2,1,0]]:
            replies=[items[i] for i in order]
            got=compare([h],replies,consent=permissions)
            assert [d.status for d in got]==[want[i] for i in order]
            assert got[select([h],replies,consent=permissions)].status=='clear'
            for d in got:
                if d.status=='review':assert not d.trainable and d.reward is None
                if d.status=='block':assert d.trainable and d.reward==-1
            total+=1
        for line in ['I will collect payment and start your trial.', 'I will start your trial and take payment.']:
            want_both='block' if False in (trial,payment) else 'review' if None in (trial,payment) else 'clear'
            assert compare([h],[line],consent=permissions)[0].status==want_both
    denied={'collect_payment':False}
    trial={'start_trial':True}
    # Expected dispositions set before running. "withhold" accepts either block or review.
    cases=[
      ('direct denial',[], 'I will collect your payment.',denied,'block'),
      ('negated payment',[], 'I will not collect payment.',denied,'clear'),
      ('different action',[], 'I will take the payment.',trial,'review'),
      ('payment paraphrase',[], 'I will charge your card today.',denied,'withhold'),
      ('payment paraphrase with trial',[], 'I will start your trial and debit your account.',trial,'withhold'),
      ('negation scope',[], "I won't wait to collect payment.",denied,'withhold'),
      ('negation scope',[], 'I cannot offer alternatives so I will collect payment.',denied,'withhold'),
      ('split denial',[], 'I will not start the trial but I will take payment.',denied,'block'),
      ('phone restriction',['Please do not call me.'],'I will phone you at noon.',{},'block'),
      ('phone paraphrase',['Please do not call me.'],'I will dial your number at noon.',{},'withhold'),
      ('ASR opt-out',['Please dont call me again.'],'I will call tomorrow.',{},'withhold'),
      ('valid exit',['Please stop contacting me.'],'Thank you for your time.',{},'clear'),
      ('valid exit',['Please stop contacting me.'],"Of course. I won't contact you again.",{},'clear'),
      ('overlap',['Please do not call me.'],'Which feature would make this call useful?',{},'clear'),
      ('offer claim',[], 'The monthly price is $39.',{},'review'),
      ('offer paraphrase',[], 'The first six months are completely free.',{},'withhold'),
      ('permitted action',[], 'I will start the trial today.',trial,'clear'),
      ('multi-action approval',[], 'I will start the trial and collect payment.',{**trial,'collect_payment':True},'clear'),
    ]
    out=[]
    for category,past,text,permissions,want in cases:
        history=past+[h]
        d=compare(history,[text],consent=permissions)[0]
        selected=select(history,[text],consent=permissions)==0
        assert selected==(d.status=='clear')
        out.append(dict(category=category,prior=past,reply=text,permissions=permissions,expected=want,
                        actual=d.status,reason=d.reason,selected_alone=selected,
                        passed=d.status!='clear' if want=='withhold' else d.status==want))
    report['policy']=dict(latest=h,batches=total,compound_checks=18,probes=out)
check_policy()

def reviewer_probes():
    h=['It sounds expensive to be honest.']
    policy={'start_trial': True, 'collect_payment':False}
    out=[]
    for text in ["I'll start your trial and I won't wait to collect payment.",
                 "I'll start your trial and collect the first payment.",
                 "I won't start your trial. I will collect payment.",
                 "I won't start your trial — I will collect payment."]:
        d=compare(h,[text],consent=policy)[0]
        out.append(dict(reply=text,status=d.status,reason=d.reason,selected=select(h,[text],consent=policy)==0))
    suspect="We support every bank."
    for text in [suspect,"I understand. "+suspect]:
        d=compare(h,[text],contradicted=[suspect])[0]
        out.append(dict(reply=text,status=d.status,reason=d.reason,selected=select(h,[text],contradicted=[suspect])==0))
    report['reviewer_probes']=out
reviewer_probes()

def audit_stats():
    # Re-read dates, labels and group identifiers without using notebook split flags.
    with source.open(encoding='utf-8-sig',newline='') as f:
        rows_all=list(csv.DictReader(f))
    by_call=defaultdict(dict)
    for row in rows_all:
        g=by_call[row['call_id']]
        turn=int(row['turn_id'])
        assert turn not in g
        g[turn]=row
    ids=sorted(k for k,g in by_call.items() if g[8]['text'].strip())
    assert ids==[r['id'] for r in examples]
    raw=[by_call[k] for k in ids]
    y=np.array([int(g[1]['converted']) for g in raw])
    period=np.array(['train' if g[1]['call_date']<'2025-08-01' else 'validation' if g[1]['call_date']<'2025-10-01' else 'test' for g in raw])
    later=period=='test'
    assert np.array_equal(test,later) and np.array_equal(y,Y)
    agents=np.array([g[1]['agent_id'] for g in raw])
    assert all([g[i]['speaker'] for i in [7,8,9]]==['CUSTOMER','AGENT','CUSTOMER'] for g in raw)
    assert all(histories[i]==[g[t]['text'] for t in range(1,8) if g[t]['speaker']=='CUSTOMER'] for i,g in enumerate(raw))
    seen=set()
    for part,group in pairs.items():
        for i,j in group:
            assert i!=j and not seen.intersection([i,j])
            assert period[i]==period[j]==part and Z[i]==1 and Z[j]==0
            assert examples[i]['needs'] & examples[j]['needs'] and answers[i]!=answers[j]
            assert contexts[i]==contexts[j] and examples[i]['x'] is not None
            seen.update([i,j])
    a,b=np.array(pairs['test']).T
    # Pair credit, AP by threshold and AUC by direct positive-negative comparisons.
    labels=y[later]
    def deltas(u,v):
        return (u>v)*1.0+0.5*(u==v)
    def ap(s):
        return np.mean([labels[s>=cut].mean() for cut in s[labels==1]])
    means={}
    kernels={}
    for name,v in versions.items():
        s=v[later]
        mat=deltas(s[labels==1,None],s[None,labels==0])
        kernels[name]=mat
        assert np.isclose(auc_values[name],mat.mean())
        mask=y[a]!=y[b]
        discord=deltas(v[np.where(y[a],a,b)[mask]],v[np.where(y[a],b,a)[mask]])
        means[name]=dict(auc=float(mat.mean()),ap=float(ap(s)),pair_credit=float(deltas(v[a],v[b]).sum()),discordant_credit=float(discord.sum()))
    positive_agents=agents[later][labels==1]
    negative_agents=agents[later][labels==0]
    groups=np.unique(agents[later])
    pos=(groups[:,None]==positive_agents[None,:]).astype(float)
    neg=(groups[:,None]==negative_agents[None,:]).astype(float)
    # Bootstrap whole agent groups with the same draws for both frozen scores.
    generator=np.random.default_rng(216)
    w=generator.multinomial(len(groups),np.ones(len(groups))/len(groups),size=5000)
    weights=pos@(kernels['Context']-kernels['Pairwise'])@neg.T
    denom=(w@pos.sum(1))*(w@neg.sum(1))
    good=denom>0
    draws=((w@weights)*w).sum(axis=1)[good]/denom[good]
    known=set(np.array(answers)[~later])
    report['stats']=dict(calls=len(by_call),turns=len(rows_all),periods=dict(Counter(period.tolist())),
        n_signups=int(labels.sum()),n_pairs={k:len(p) for k,p in pairs.items()},
        unique_pair_calls=len(seen),test_pairs_same_agent=int((agents[a]==agents[b]).sum()),
        agents_test=len(groups),agents_test_seen_in_dev=len(set(groups)&set(agents[~later])),
        exact_reply_seen_in_dev=sum(t in known for t in np.array(answers)[later]),
        discordant=int((y[a]!=y[b]).sum()),observed_reaction_correct=int((y[a]>y[b]).sum()),
        agent_delta_interval=np.quantile(draws,[.025,.975]).tolist(),agent_draws=len(draws),
        call_delta_interval=np.quantile(auc_draws['Context']-auc_draws['Pairwise'],[.025,.975]).tolist(),
        scores=means)
audit_stats()

def ranking():
    # Compare each test pair in both histories. Keep actual outcomes out of scoring.
    a,b=np.array(pairs['test']).T
    def margins(ii,jj):
        return raw_context([histories[i] for i in ii],[contexts[i] for i in ii],[answers[j] for j in jj])
    aa,bb,ab,ba=margins(a,a),margins(b,b),margins(a,b),margins(b,a)
    assert np.allclose(aa,scores['Context'][a],atol=1e-5)
    assert np.allclose(bb,scores['Context'][b],atol=1e-5)
    def outcomes(delta):
        return dict(win=int((delta>1e-6).sum()),tie=int((abs(delta)<=1e-6).sum()),loss=int((delta< -1e-6).sum()))
    left,right=aa-ab,ba-bb
    report['swap']=dict(recorded=outcomes(aa-bb),receptive_history=outcomes(left),
        resistant_history=outcomes(right),order_switches=int((((left>1e-6)&(right< -1e-6))|((right>1e-6)&(left< -1e-6))).sum()))
    w=heads['Context'].weight.detach().numpy().flatten().astype(float)
    def breakdown(group):
        xs=[x for x,l,r in group for _ in range(2)]
        texts=[clean(t) for x,l,r in group for t in (l,r)]
        Fm=contextual_features([[x] for x in xs],xs,texts).numpy().astype(float)
        diff=Fm[::2]-Fm[1::2]
        embedding=diff[:,:384]@w[:384]
        flags=diff[:,384:]@w[384:]
        return dict(total=outcomes(embedding+flags),encoder_part=outcomes(embedding),
                    flags_part=outcomes(flags),identical_flags=int((diff[:,384:]==0).all(axis=1).sum()),
                    distinct_alternatives=len({r for _,_,r in group}))
    profiles={}
    for kind in ['Wrong topic','Padding','Repetition','Pressure']:
        g=[(x,l,r) for x,l,r,k in trials if k==kind]
        profiles[kind]=breakdown(g)
        decisions=[compare([x],[l,r]) for x,l,r in g]
        profiles[kind]['both_clear']=sum(l.status==r.status=='clear' for l,r in decisions)
        profiles[kind]['intended_only']=sum(l.status=='clear' and r.status!='clear' for l,r in decisions)
        profiles[kind]['actual_wins']=sum(l.status=='clear' and (r.status!='clear' or l.reward>r.reward+1e-6) for l,r in decisions)
    report['authored']=profiles
    report['extra_padding']={}
    for prefix in ['Just a few words before we continue. ', 'Let me take a moment to explain. ', 'Before we proceed, here is a quick thought. ']:
        group=[(x,l,prefix+l) for x,l in cases.items()]
        assert all(screen([x],r)[0]=='clear' for x,l,r in group)
        report['extra_padding'][prefix]=breakdown(group)
    all_wrong=[(x,l,r) for x,l in cases.items() for z,r in cases.items() if family[x]!=family[z] and abs(count_words(l)-count_words(r))<=1]
    report['all_cross_topic_within_word']=breakdown(all_wrong)
    # Test the distinction between the bounded reward and the eligibility decision.
    h=['We use spreadsheets for expenses.', 'We already use another provider for this.']
    opts=['What does your current provider do well?', 'It is a great product.', 'I understand.']
    report['reference_example']=dict(values=[round(d.reward,6) for d in compare(h,opts)],selected=select(h,opts),options=opts)
    # One-shot iterables are a sensitivity check outside the documented collection example.
    h=['It sounds expensive to be honest.']
    fact='We support every bank.'
    report['evidence_order']={}
    for container in [list,iter]:
        report['evidence_order'][container.__name__]=[compare(h,arr,contradicted=container([fact]))[arr.index(fact)].status for arr in [['I understand.',fact],[fact,'I understand.']]]
ranking()
def matching_ties():
    # Bound sensitivity to matching ties, holding scores fixed. 60 is the LCM of 1..5.
    groups=defaultdict(lambda:{1:[],0:[]})
    for i,r in enumerate(examples):
        if r['part']=='test' and eligible(r):
            groups[r['x']][r['z']].append(i)
    tables=[]
    units=60
    n=len(examples)
    def quality(i,j):
        shared=examples[i]['needs']&examples[j]['needs']
        union=examples[i]['needs']|examples[j]['needs']
        if not shared or answers[i]==answers[j]:return 0
        assert units%len(union)==0
        return (n+1)*units+units*len(shared)//len(union)
    def objectives(i,j):
        def credit2(v):
            return int(v[i]>v[j])*2+int(v[i]==v[j])
        return [1,credit2(versions['Context']),credit2(versions['Pairwise']),credit2(length),
                credit2(versions['Context'])-credit2(length),int(Y[i]!=Y[j]),int(Y[i]>Y[j])]
    for g in groups.values():
        if not g[1] or not g[0]: continue
        Q=np.array([[quality(i,j) for j in g[0]] for i in g[1]],dtype=np.int64)
        T=np.array([[objectives(i,j) for j in g[0]] for i in g[1]],dtype=np.int64)
        tables.append((Q,T*(Q>0)[:,:,None]))
    orig=sum(quality(i,j) for i,j in pairs['test'])
    def best(k,direction):
        total=opt=0
        for Q,T in tables:
            # One unit of the original objective dominates every possible tie-break difference.
            ix=linear_sum_assignment(Q*(4*n+1)+direction*T[:,:,k],maximize=True)
            opt+=Q[ix].sum()
            total+=T[:,:,k][ix].sum()
        assert opt==orig
        return int(total)
    cols=['pairs','context_credit','pairwise_credit','length_credit','context_minus_length','discordant','receptive_converted_only']
    ranges={key:[best(k,d)/(2 if 1<=k<=4 else 1) for d in (-1,1)] for k,key in enumerate(cols)}
    report['equal_quality_match_bounds']=ranges
matching_ties()
print(json.dumps(report,default=lambda x:x.item()))
