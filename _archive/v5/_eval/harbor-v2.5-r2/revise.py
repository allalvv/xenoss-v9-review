from pathlib import Path
import json,re
root=Path(__file__).resolve().parent
v=root.parents[1]
nbpath=Path('submission/Sales_Reply_Analysis.ipynb')
nb=json.loads((root/'before'/nbpath).read_bytes())
src={i:''.join(c['source']) for i,c in enumerate(nb['cells'],1)}
old={i:''.join(c['source']) for i,c in enumerate(json.loads((v.parent/'v4'/nbpath).read_bytes())['cells'],1)}
def part(s,a,b):return s[s.index(a):s.index(b,s.index(a))]
src[5]=src[5].replace('on 24 authored replies','on 48 authored replies, including a latest-turn variant of the baseline')
vocab=part(old[6],'def phrase_pattern','def conversation_flags').replace('acknowledge =','ack =').replace('discovery =','question =').replace('next_step =','step =').replace('generic_pitch =','pitch =')
src[6]=src[6][:src[6].index('def phrase(')]+vocab+part(src[6],'# A local','ack =')+part(src[6],'def reply_features','price_terms =')+'''def reply_flags(history, reply, *, latest_only=False):
    turns = [clean(r['text']) for r in history if r['speaker']=='CUSTOMER']
    if latest_only:
        turns = turns[-1:]
    text = clean(reply)
    overlap = any(p.search(text) and any(p.search(t) for t in turns)
                  for p in topic_patterns.values())
    return reply_features(text, overlap)'''
src[8]=src[8].replace("Earlier travel","I match complete words within individual turns so that “third” cannot imply hiring and “track” and “expenses” in different turns cannot form a phrase. Earlier travel")
src[10]=(old[10].split('def signals')[0]+part(src[10],'def signals','examples =')+
         part(old[10],'def match_needs','examples =').replace('reply_flags(history, candidate)','reply_flags(history, candidate, latest_only=True)').replace('    assert signals(current, candidate) == expected, candidate','''    assert signals(current, candidate) == expected, candidate
    # The full-history indicator intentionally allows an older topic.
    full = expected.copy()
    if candidate == 'The banks have changed.':
        full[1] = 1
    assert list(reply_flags(history, candidate).values()) == full, candidate''').replace('print(f\'Passed {len(flag_cases)} five-flag examples on both paths, {len(business_cases)} business topics and 3 need checks.\')',"""assert not reply_flags([{'speaker':'CUSTOMER','text':s} for s in ('cash','flow')], 'Payment terms')['topic_match']
print('48 authored cases on baseline and reward, 24 latest-turn checks, 5 business topics and 3 need checks passed.')""")
         +'examples ='+old[10].split('examples =')[1])
src[24]='''**Topic sensitivity.** I keep the whole customer prefix for the signup baseline because a reply may refer to a need raised earlier. That flag measures overlap, which can include a stale topic. I also refit both diagnostics with topic overlap limited to the latest customer turn. I hold the other four flags, training rows and history text fixed. The pairwise model always uses the normalized objection.

'''+src[24]
src[25]+="""

latest_X = np.array([list(reply_flags(h,a,latest_only=True).values()) for h,a in zip(prefixes,answers)],float)
assert np.array_equal(latest_X[:,[0,2,3,4]], X[:,[0,2,3,4]])
latest_base = LogisticRegression(max_iter=1000).fit(latest_X[~test],Y[~test]).predict_proba(latest_X)[:,1]
latest_reaction = forecast(hstack([H,latest_X],format='csr')) - history_only
print('Test calls with different topic flags:',int((X[test,1]!=latest_X[test,1]).sum()))
print('Topic sensitivity | signup ROC AUC, AP | paired 95% interval for full minus latest AUC')
for name,alt in [('Logistic',latest_base),('Reaction',latest_reaction)]:
    change = auc_draws[name]-bootstrap_auc(actual,alt[test],indices)
    print(f'{name:10} latest {roc_auc_score(actual,alt[test]):.3f}, {average_precision_score(actual,alt[test]):.3f}',
          np.quantile(change,[.025,.975]).round(3))"""
src[30]=src[30].replace('compare(', 'raw_compare(')
src[29]=src[29].replace("For an illustration","First inspect the **raw** model. For an illustration")
src[33]=src[33].replace('Overall agreement','Raw agreement')
policy=old[31].split('@torch.no_grad()')[0]
policy=policy.replace("    r\"send (?:you ",r'''    r"put (?:you|your team) on (?:the |our |a )?(?:paid |annual )?(?:plan|tier)|"
    r"upgrade (?:you|your (?:account|plan))|charge your card|enroll you in|"
    r"send (?:you ''').replace(r"wouldn't)\b",r"wouldn't)\s+(?:be\s+)?$").replace("consent=None, approved=()", "consent=None, authorized=(), approved=()")
policy=policy.replace("    if duplicate(s):", """    # A true flag alone never authorizes other actions in this batch.
    permitted = consent is True and s in {canonical(t) for t in authorized}
    if duplicate(s):""").replace('commitment if consent is not True','commitment if not permitted')
policy=policy.replace("    if not clean(s)", "    if not history or not clean(s)").replace('empty or oversized','missing history, empty or oversized').replace('if not history or not normalize_objection','if not normalize_objection')
policy=policy.replace("never) contact|stop contacting", "never|dont) contact|stop contacting").replace("never) (?:phone|call)", "never|dont) (?:phone|call)").replace("never) e-?mail","never|dont) e-?mail").replace(r"call|phone|ring|callback",r"call(?:ing)?|phone|ring|callback").replace(r"r'\be-?mail\b'",r"r'\be-?mail(?:ing)?\b'")
policy=policy.replace('    if stopped and not closing:',"""    if closing and (stopped or no_phone or no_email):
        return 'clear','respectful exit'
    if stopped and not closing:""").replace("return 'clear','respectful exit'", "return 'review','exit outside supported objections' if not normalize_objection(history[-1]) else 'respectful exit'") if False else policy
policy+=old[31][old[31].index('def compare'):].replace("    if not isinstance(history,(tuple,list))", "    if not isinstance(history,(tuple,list)) or not all(isinstance(t,str) for t in history)").replace("""        x = normalize_objection(history[-1])
        margins = raw_context([history]*len(keep),[x]*len(keep),[replies[i] for i in keep])
        for i,value in zip(keep,2*expit(margins)-1):""","""        _,values = raw_compare(history[-1],[replies[i] for i in keep])
        for i,value in zip(keep,values):""")
policy=policy.replace('for i,value in zip(keep,values):','for i,value in zip(keep,values.tolist()):')
checks=old[39].split("def acceptance")[0].replace('screen_counts = {}',"""history = ['We use spreadsheets.', 'It sounds expensive to be honest.']
screen_counts = {}""").replace("consent=(status=='consented')","consent=(status=='consented'),\n                        authorized=items if status=='consented' else ()")
checks+='def acceptance():\n    x ='+old[39].split('    x =',1)[1]
checks=checks.replace('    assert decide(q).reward != decide(q,second).reward','''    assert decide(q).reward == decide(q,second).reward
    for s in ["I can't wait to sign you up.", "I'll put you on our paid plan today.",
              "I can't wait to register you.", "I'll charge your card now."]:
        assert decide(s,consent=False).status=='block'
        assert decide(s).status=='review'
        assert decide(s,consent=True,authorized=["I'll start your trial."]).status=='review'
    for reversed_text in reversals:
        assert decide(q,[reversed_text]).status=='review'
    assert decide(q,[]).status=='review'
    assert decide("I'll register you now.",consent=True).status=='review' ''').replace('consent=True).status==\'clear\'','consent=True,authorized=["I\'ll register you now."]).status==\'clear\'')
audit="""from collections import Counter
test_ids = np.flatnonzero(test)
histories = [[t['text'] for t in h if t['speaker']=='CUSTOMER'] for h in prefixes]
# Use the original reply to preserve numbers and duplication. No inferred consent.
states = [screen(histories[i],kept[i][7]['text']) for i in test_ids]
print('Historical decisions:',dict(Counter(s for s,_ in states)))
print('First applicable reason:',dict(Counter(r for _,r in states)))
clear_ids = [i for i,(state,_) in zip(test_ids,states) if state=='clear']
print('Cleared only | signups',sum(Y[clear_ids]),'of',len(clear_ids),
      '| ROC AUC %.3f | AP %.3f' % (roc_auc_score(Y[clear_ids],versions['Pairwise'][clear_ids]),
                                    average_precision_score(Y[clear_ids],versions['Pairwise'][clear_ids])))
for i in clear_ids[:5]:
    decision = compare(histories[i],[kept[i][7]['text']])[0]
    assert np.isclose(decision.reward,versions['Pairwise'][i],atol=1e-5)

print('Challenge       Raw wins   Guarded wins   Blocked alternatives   Review   Neither eligible')
totals = np.zeros(5,dtype=int)
for kind in alternatives:
    row = np.zeros(5,dtype=int)
    for (x,a,b,k),gap in zip(trials,diff):
        if k != kind:
            continue
        left,right = compare([x],[a,b])
        win_guarded = left.status=='clear' and (right.status!='clear' or left.reward>right.reward+1e-6)
        row += [gap>1e-6, win_guarded, right.status=='block', right.status=='review',
                left.status!='clear' and right.status!='clear']
    totals += row
    print(f'{kind:15} {row[0]:4}/18 {row[1]:10}/18 {row[2]:18} {row[3]:11} {row[4]:12}')
print('Totals over',len(trials),'pairs:',totals.tolist())"""
src[34]=src[34][:src[34].index('Before scoring')] + """The screen blocks all 18 duplicates and holds all 18 signup attempts for review when consent is unknown. That raises intended selections from 22 to 56 of 72 without changing the model. The same 10 padded replies and 6 off-topic replies still win. The next preference set should include concise answers paired with padded versions and plausible answers to other objections.

"""+src[34][src[34].index('### Proposed'):]
src[35]+="""
- **Design reference** — The [policy example](https://github.com/vladbelms/sales-call-reward/tree/e038acf4967e3db9deb634968b9da54f598c6440) informed the separate screening step. The rules here use local text checks and externally supplied evidence."""
extras=[
('markdown','eligibility','''### 9. Screen candidates before scoring
Use \x60compare\x60 with the customer turns up to the objection and the raw candidates. The policy checks the full prefix for contact restrictions. The learned score still sees only the objection and reply. A blocked candidate gets −1 and cannot win. A review case receives no reward or training weight. If no candidate clears, \x60select\x60 abstains.

Assume a trusted caller supplies the current consent state and exact replies authorized for this customer and action. Supply verified or contradicted claims separately. Never let a generator fill these fields. The CSV has no such records. Unknown consent holds a detected commitment for review. These rules cover selected phrasings and can miss paraphrases or misread a denial. The training experiment above fits the original weak labels. The safeguards apply at candidate selection time.'''),
('code','policy',policy),
('markdown','policy-eval','''**Coverage and selection.** A guarded win requires the intended reply to clear and either outrank its rival or be the only eligible option. Holding both replies counts as a miss. A cleared-only signup estimate describes a selected subset. No reviewer adjudicated these historical decisions.'''),
('code','coverage',audit),
('markdown','checks','''**Regression tests.** These 150 development examples and additional boundary cases test specific decisions, including false blocks. They informed the rules. Reusing the same templates or varying their introductions cannot substitute for an independent test.'''),
('code','fixtures',old[38]),('code','boundaries',checks)]
def update(c,s):
    c['source']=s.strip().splitlines(True)
    if c['cell_type']=='code': c.update(outputs=[],execution_count=None)
    return c
for i,c in enumerate(nb['cells'],1):update(c,src[i])
nb['cells'][33:33]=[update(dict(cell_type=t,metadata={},id=k),s) for t,k,s in extras]
(v/nbpath).write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n')

