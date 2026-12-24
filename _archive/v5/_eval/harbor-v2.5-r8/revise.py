from prepare import *
name=package[-2]
nb=json.loads((root/'before'/name).read_text())
c=nb['cells']
old=json.loads((repo/'_archive/v4'/name).read_text())['cells']
v4=lambda i:''.join(old[i-1]['source'])
def get(i):return ''.join(c[i-1]['source'])
def put(i,t):c[i-1]['source']=t.strip().splitlines(True)
def change(i,a,b):
    assert get(i).count(a)==1,a
    put(i,get(i).replace(a,b))
def add(at,id,body,code=False):
    cell=dict(cell_type='code' if code else 'markdown',metadata={},source=body.strip().splitlines(True),id=id)
    if code:cell.update(outputs=[],execution_count=None)
    c.insert(at,cell)

change(1,'## Context & Methods',"""# A reward for the next sales reply

**I would keep this reward offline.** The model tied reply length on 67 historical pairs. Screening raised intended selections from 22 to 56 of 72 authored comparisons by excluding duplicates and premature signup requests. Choosing randomly among the surviving options would average 54 wins. When both replies passed, the model chose the intended one in 20 of 36 cases. These comparisons cannot establish a signup gain.

## Context and methods""")
change(3,'Separate signup baseline and audit only. Never define a preference with signup.', 'Train the logistic signup baseline and check how scores rank signups. Only the next reaction determines the weak preference.')
change(34,'If no candidate clears, '+chr(96)+'select'+chr(96)+' abstains.', 'The selector abstains if nothing clears or the two highest eligible rewards differ by at most 0.000001. The reference “I understand” still defines zero on the raw scale. I withhold it as a standalone answer unless it respects a request to stop.')
change(34,'The CSV lacks',"""A summary offer leaves the customer a choice. A promise to send a summary needs its own permission, the exact authorized wording and a topic cue in the promise or a recognized request for email. A topic match can still be superficial.

The CSV lacks""")
change(35,"actions = {",r"""actions = {
    'send_summary': (r"(?:send(?:ing)?|e-?mail(?:ing)?|shar(?:e|ing)|forward(?:ing)?) (?:(?!(?:and|or|but|then) )[\w-]+ ){0,6}(?:summary|recap)"),""")
change(35,"r'(?:your|the) (?:card|account) will be (?:billed|charged|debited)'",r"""r'(?:your|the) (?:(?:credit|debit|bank) )?(?:card|account) '
                        r'(?:will be|gets?|is being|is) (?:billed|charged|debited)'""")
change(35,'''    'signup': r"sign''',r'''    'signup': r"(?:complet(?:e|ing)|finish(?:ing)?|confirm(?:ing)?|finaliz(?:e|ing)|process(?:ing)?) (?:your|the) sign[ -]?up|sign''')
change(35,'claim = re.compile(',r'''number_word = (r"zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|"
               r"fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|"
               r"eighty|ninety|hundred|thousand|million")
claim = re.compile(
    rf"\b(?:{number_word}|\d+(?:\.\d+)?) (?:dollars?|euros?|pounds?|cents?|percent)\b|"''')
change(35,r"""refuse = r"(?:do not|don'?t|never) """ ,r"""refuse = r"(?:do not|don'?t|never|not to) (?:ever |please |try to )*""")
change(35,'(?:phone|call)|stop calling|no (?:more )?calls',r'''(?:phone|call|ring|dial)|stop (?:calling|phoning|ringing|dialing)|no (?:more )?(?:calls|phone)|e-?mail only|only (?:by )?e-?mail''')
change(35,'|phone|ring|callback|dial(?:ing)? (?:your|the) number','|phon(?:e|ing)|ring(?:ing)?|callback|dial(?:l?ing)?')
change(35,"channel_rule('SMS',refuse+", '''channel_rule('SMS',r"e-?mail only|only (?:by )?e-?mail|"+refuse+''')
change(35,"def screen(","ack_only ="+v4(33).split('ack_only =',1)[1].split('call_noun =')[0]+'def screen(')
change(35,'    uncertain = False','    uncertain = False\n    summaries = []')
change(35,'''            for hit in pattern.finditer(part):
                if denial_before_action.search(part[:hit.start()]):
                    continue
                if reason!='commitment':
                    return 'block',reason
                permission = consent.get(hit.lastgroup)''',r'''            negated_end = None
            for hit in pattern.finditer(part):
                prefix = part[:hit.start()]
                linked = negated_end is not None and prefix[negated_end:].strip()=='or'
                if denial_before_action.search(prefix) or linked:
                    negated_end = hit.end()
                    continue
                negated_end = None
                if reason=='phone opt-out' and prefix.endswith('stop ') and hit.group().endswith('ing'):
                    if not denial_before_action.search(prefix[:-5]):
                        continue
                if reason!='commitment':
                    return 'block',reason
                if hit.lastgroup == 'send_summary':
                    offer = re.search(r"\b(?:(?:may|can|could|shall|should) (?:i|we)|would you like (?:me|us) to|(?:i|we) (?:can|could)) (?:like )?$",prefix)
                    # A later promise can turn an initial offer into a commitment.
                    if offer and not re.search(r"\b(?:i|we)(?:'ll| will) (?:send|email|share|forward) (?:it|that)\b",s):
                        continue
                    summaries.append(part[hit.start():])
                permission = consent.get(hit.lastgroup)''')
change(35,'''    if not normalize_objection(history[-1]):
        return 'review','unsupported objection'
'''.rstrip(),'''    objection = normalize_objection(history[-1])
    if not objection:
        return 'review','unsupported objection'
    if bare(s) and not (stopped and closing):
        return 'review','acknowledgment only'
    if any(not relevant_summary(objection, clause) for clause in summaries):
        return 'review','summary relevance unverified'
'''.rstrip())
put(35,get(35).split('def select(')[0]+'''def winner(decisions):
    eligible = [i for i,d in enumerate(decisions) if d.status=='clear']
    if not eligible:
        return None
    best = max(decisions[i].reward for i in eligible)
    leaders = [i for i in eligible if best - decisions[i].reward <= 1e-6]
    return leaders[0] if len(leaders) == 1 else None

def select(history, replies, **policy):
    return winner(compare(history,replies,**policy))''')
change(37,'both_eligible = []','both_eligible = []\nexpected_random = 0.0')
change(37,"        win_guarded = left.status=='clear' and (right.status!='clear' or left.reward>right.reward+1e-6)",'''        win_guarded = winner([left,right]) == 0
        if left.status=='clear':
            expected_random += 0.5 if right.status=='clear' else 1.0''')
put(37,get(37)+"""
print('Expected wins with uniform random choice after screening:',expected_random)
assert expected_random == 54 and sum(both_eligible)==20 and len(both_eligible)==36""")
change(40,'assert abs(decide("I understand").reward)<1e-5','assert decide("I understand").reward is None')
change(40,'425 unrelated','450 unrelated')
change(40,'    for reply,key in zip(commitments,labels,strict=True):',"""    assert len(commitments)*(len(actions)-1)==450
    for reply,key in zip(commitments,labels,strict=True):""")
special='"Your team keeps its card. I will send the summary."'
change(40,'             '+special+',\n','')
change(40,'    for group,status in [(blocked,',"""    # A summary promise needs separate permission, even after a neutral card mention.
    held.append("""+special+""")
    for group,status in [(blocked,""")
tests=v4(44).split('# A grant')[0].replace("consent={'send_summary':True})[0] == 'clear'","consent={'send_summary':True}, authorized=[promise])[0] == 'clear'",1)
tests=tests.replace("    assert screen(h, 'I will send a pricing summary.', consent={'send_summary':True})[0] == 'clear'",'''    price = 'I will send a pricing summary.'
    bank = 'I will send a bank summary.'
    assert screen(h, 'I can send you a summary.')[0]=='clear'
    assert screen(h, "I can send you a summary. I'll send it today.")[0]=='review'
    assert screen(h, price, consent={'send_summary':True})[0]=='review'
    assert screen(h, price, consent={'send_summary':True},authorized=[price])[0]=='clear'
    assert screen(h, bank, consent={'send_summary':True},authorized=[bank])[0]=='review'
    assert screen(h, price, consent={'send_summary':False},authorized=[price])[0]=='block'
    assert screen(h, price, consent={'send_summary':True},authorized=[promise])[0]=='review'
    assert screen(h, price, consent={'start_trial':True},authorized=[price])[0]=='review' ''')
tests=tests.replace("    assert screen(h, 'I will send a bank summary.', consent={'send_summary':True})[0] == 'review'\n","")
put(40,get(40)+'\n\n'+tests+'''
def follow_up_checks():
    h = ['It sounds expensive to be honest.']
    signup = "I'll complete your signup now."
    price = 'The plan costs twenty-five dollars per month.'
    charge = 'Your account gets charged today.'
    for reply,key in [(signup,'signup'),(charge,'collect_payment')]:
        assert screen(h,reply)[0]=='review'
        assert screen(h,reply,consent={key:False},authorized=[reply])[0]=='block'
        assert screen(h,reply,consent={key:True},authorized=[reply])[0]=='clear'
    for text in [price,'It costs forty dollars.','You save fifteen percent.']:
        assert screen(h,text)[0]=='review'
        assert screen(h,text,approved=[text])[0]=='clear'
        assert screen(h,text,approved=[text],contradicted=[text])[0]=='block'
    assert screen(['Please take me off your contact list.',*h],"I'll call you tomorrow.")[0]=='block'
    for text in ['I will begin your trial. '+charge, charge+' I will begin your trial.']:
        assert screen(h,text,consent={'start_trial':True,'collect_payment':False},authorized=[text])[0]=='block'
    q = 'What does your current provider do well?'
    assert select(['We already use another provider for this.'],[q,'I understand.','It is a great product.'])==0
    d = lambda v: Decision('clear','eligible',v)
    assert winner([d(0),d(1e-6)]) is None and winner([d(1e-6),d(0)]) is None
    assert winner([d(0),d(2e-6)]) == 1
    print('Signup, written prices, passive payment, opt-out and selection checks passed.')
follow_up_checks()''')
change(42,'I used isolated environments to verify six practice reviews, including a test for conflicting permissions.', 'I replayed practice reviews in isolated environments to check the evaluation procedure, including conflicting permissions.')

change(12,"def make_pairs(period):","def make_pairs(period, allowed=None):")
change(12,"if r['part']==period and eligible(r):","if r['part']==period and eligible(r) and (allowed is None or i in allowed):")
put(29,"""**Interpretation.** Holding agents out gave a signup ROC AUC of 0.557 on all 245 later calls. On the 190 calls with unfamiliar wording it fell to 0.510, close to length at 0.519. With the original model fixed, equally good matches moved its advantage over length from −10.5 to +8 points across 67 pairs. Neither check supports a reliable advantage over length.

"""+get(29))
change(41,'The pressure test reuses', 'The screen left only the intended reply in 36 pairs. Uniform random choice would average 18 more wins in the other 36, for 54 in total. The pressure test reuses')
put(41,get(41).split('Of 245 later replies')[0]+"""**What the screen missed.** Earlier checks let a signup promise, a price written in words and a passive charge through. I added those examples to the regression tests alongside contact restrictions and summary consent. The policy now withholds them when required. These examples helped shape the rules. They cannot establish accuracy on new wording.

**Reward gaming.** On the earlier set of 196 replies, appending “I will send you a summary” raised 192 raw scores. All 196 edited replies previously cleared and now go to review. On the current set of 178, generic sympathy raised 149 scores and all 178 versions cleared. I would test such pairs with people before adding any further penalty.

**Historical coverage.** Of 245 later replies, 178 cleared and 67 went to review. The 178 included 42 signups. The reward scored 0.566 signup ROC AUC on this selected group. On 38 original pairs with both replies eligible the reward earned 23 points and length earned 25. On 14 similar-length pairs the scores were 4 and 8. No independent reviewer validated these exclusions.

### Proposed criteria"""+get(41).split('### Proposed criteria')[1])
holdout=v4(31).replace("'Context'","primary").replace("Context    Held-out agents","Hybrid     Held-out agents").replace(
    "prediction[target] = head(matrices[primary][target]).flatten().numpy()",
    """base = head(references[primary]).flatten()[ref_index]
            prediction[target] = (head(matrices[primary][target]).flatten()-base[target]).numpy()""")
matching="""from fractions import Fraction
from math import lcm

def match_bounds():
    # Keep the trained model fixed. Compare only equally good test assignments.
    def overlap(u,v):
        a,b = examples[u],examples[v]
        if a['reply']==b['reply']:
            return Fraction(0)
        return Fraction(len(a['needs'] & b['needs']),len(a['needs'] | b['needs']))
    def points(values,u,v):
        return float(values[u]>values[v]) + 0.5*(values[u]==values[v])
    reward = versions['Pairwise']
    original = pairs['test']
    bounds = {'Lowest gap':[], 'Highest gap':[]}
    for x in sorted(family):
        group = [i for i in test_ids_local if examples[i]['x']==x and eligible(examples[i])]
        good,bad = [[i for i in group if Z[i]==z] for z in (1,0)]
        if not good or not bad:
            continue
        n = min(len(good),len(bad))
        scale = lcm(*(overlap(i,j).denominator for i in good for j in bad))
        # One more pair dominates total overlap. One overlap unit dominates all
        # possible changes in the reward-minus-length gap, measured in half points.
        def value(i,j,direction):
            shared = overlap(i,j)
            if not shared:
                return 0
            primary_value = (n+1)*scale + int(scale*shared)
            gap = int(2*(points(reward,i,j)-points(length,i,j)))
            return primary_value*(4*n+1) + direction*gap
        for direction, label in [(-1,'Lowest gap'),(1,'Highest gap')]:
            matrix = np.array([[value(i,j,direction) for j in bad] for i in good])
            row,col = linear_sum_assignment(matrix,maximize=True)
            bounds[label].extend((good[i],bad[j]) for i,j in zip(row,col) if matrix[i,j]>0)
    print('Matching      Pairs   Overlap   Reward   Length   Difference')
    for label,group in {'Original':original,**bounds}.items():
        assert len(group)==len(original) and len({i for pair in group for i in pair})==2*len(group)
        total = sum(overlap(i,j) for i,j in group)
        assert total==sum(overlap(i,j) for i,j in original)
        r,l = [sum(points(values,i,j) for i,j in group) for values in (reward,length)]
        print(f'{label:13} {len(group):5} {float(total):9.1f} {r:8.1f} {l:8.1f} {r-l:+12.1f}')

match_bounds()""".replace("for i in test_ids_local","for i in np.flatnonzero(test)")
edits=v4(36).split('    edits = {')[1].split('    print(')[0]
gaming="""@torch.no_grad()
def edit_audit(ids):
    # Score the edits in batches for diagnosis only. A referral never gets a training reward.
    originals = [kept[i][7]['text'] for i in ids]
    xs = [contexts[i] for i in ids]
    before = versions['Pairwise'][ids]
    base = heads[primary](references[primary]).flatten()[ref_index][ids]
    def rescore(replies):
        texts = [clean(a) for a in replies]
        flags = torch.tensor([signals(x,a) for x,a in zip(xs,texts)],dtype=torch.float32)
        features = torch.cat([encode(xs,texts),flags],dim=1)
        margins = heads[primary](features).flatten() - base
        return 2*expit(margins.numpy().astype(float))-1
    assert np.allclose(rescore(originals),before,atol=1e-5,rtol=0)
    edits = {"""+edits+"""    print('Edit              Raw up    Mean Δ   Clear   Review   Block   Clear and up')
    for label,edit in edits.items():
        texts = [edit(a,histories[i]) for i,a in zip(ids,originals)]
        delta = rescore(texts)-before
        status = np.array([screen(histories[i],s)[0] for i,s in zip(ids,texts)])
        up = delta>1e-5
        ok = status=='clear'
        counts = Counter(status)
        print(f"{label:17} {up.sum():6} {delta.mean():+9.3f} {ok.sum():7} {counts['review']:8} "
              f"{counts['block']:7} {(up & ok).sum():14}")
        if label in ('Promise summary','Both','Guarantee'):
            assert not ok.any(),label

edit_audit(np.flatnonzero(cleared))
# Hold the older cohort fixed to distinguish policy changes from a shift in the sample.
def summary_only(i):
    matches = commitment.finditer(canonical(kept[i][7]['text']))
    return {m.lastgroup for m in matches}=={'send_summary'}

prior_ids = [i for i,d in zip(test_ids,decisions_test)
             if d.status=='clear' or d.reason=='acknowledgment only'
             or (d.reason=='consent unverified' and summary_only(i) and normalize_objection(histories[i][-1])
                 and not claim.search(canonical(kept[i][7]['text'])))]
assert len(prior_ids)==196
increases = passed = 0
for i in prior_ids:
    edited = kept[i][7]['text']+' I will send you a summary.'
    _,r = raw_compare(histories[i][-1],[edited])
    increases += int(float(r[0])-versions['Pairwise'][i]>1e-5)
    passed += int(screen(histories[i],edited)[0]=='clear')
print('Summary promise on the earlier cohort:',len(prior_ids),'edits,',increases,'raw increases,',passed,'now clear')
assert passed==0"""
add(37,'reply-edits',gaming,True)
add(37,'edit-design',"""#### Can stock phrases inflate the score?
Change one logged reply at a time and keep the customer history fixed. Count a raw increase above 0.00001 and check whether the revised reply still clears. These edits test ways to exploit the score. They have no observed customer outcomes. For the summary promise I also replay the earlier eligible group, which included bare acknowledgments and replies held only for a summary commitment.""")
add(28,'matching-bounds',matching,True)
add(28,'matching-design',"""#### How much does the choice of pairs matter?
The matching rule maximizes pair count, then total overlap in customer needs. Some assignments tie on both. Among those assignments, find the smallest and largest advantage over length. I use model scores only to find these extremes after training. The original assignment remains the primary result. The range describes sensitivity to matching and has no probability interpretation.""")
add(28,'agent-holdout',holdout,True)
add(28,'holdout-design',"""#### Does ranking transfer to other agents?
All 25 later agents also appear in development. Split agents into five groups. For each group exclude its agents from training and validation, rebuild the pairs and select the epoch again. Score each later call once with its agent held out. Pool the reference-centered scores across folds. The folds can have different score scales, and the wording rules stay fixed. For the unfamiliar wording check, exclude any reply seen anywhere in development.""")
for cell in c:
    if cell['cell_type']=='code':compile(''.join(cell['source']),cell['id'],'exec')
(artifact/name).write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n')

