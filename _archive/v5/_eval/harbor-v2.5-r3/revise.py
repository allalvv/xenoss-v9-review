from pathlib import Path
import json
root=Path(__file__).resolve().parent
path=Path('submission/Sales_Reply_Analysis.ipynb')
nb=json.loads((root/'before'/path).read_bytes())
def read(i):return ''.join(nb['cells'][i-1]['source'])
def save(i,s):
    nb['cells'][i-1]['source']=s.strip().splitlines(True)
s=read(35)
s=s.replace('enroll(?:ing)?','enroll(?:ing|ed)?').replace('register(?:ing)?','register(?:ing|ed)?')
s=s.replace('put (?:you|your team) on (?:the |our |a )?(?:paid |annual )?', '(:?put|move[d]?|add(?:ed)?) (?:you|your team) (?:on|to|onto) (?:the |our |a )?(?:(?:paid|annual|monthly) ){0,2}').replace('(:?put','(?:put').replace('move[d]?','moved?')
s=s.replace('setting up billing|','(?:set|setting) up (?:your )?billing|').replace('onboarded|added your team to the paid tier|','onboarded|')
s=s.replace('    r"no (?:fees?',r'''    r"you (?:won't|will not|don't have to) pay (?:a |any |the )?(?:setup |monthly )?fees?|"
    r"no (?:fees?''')
s=s.replace('(?:call|contact|email) you','(?:call|contact|email|text) you')
s=s.replace(r'remove me from|stop the call',r'remove (?:me|us) from|take (?:me|us) off (?:your |the )?(?:mailing |call |contact )?list|stop the call')
start=s.index('    no_phone =')
end=s.index('    parts =',start)
s=s[:start]+r'''    # Match the entire action, so a denial can apply to "send you an email".
    # Each new action is checked separately, including a later positive promise.
    restrictions = []
    for channel, refusal, action in channels:
        if refusal.search(past):
            restrictions.append((action,channel+' opt-out'))
'''+s[end:]
s=s[:s.index('        for pattern, reason in [')]+'''        checks = restrictions if permitted else restrictions+[(commitment,'commitment')]
        for pattern, reason in checks:
'''+s[s.index('            for hit in re.finditer'):]
s=s.replace('for hit in re.finditer(pattern,part):','for hit in pattern.finditer(part):').replace('if (no_phone or no_email) and','if restrictions and')
s=s.replace('    uncertain = False\n    for part in parts:\n        checks = restrictions if permitted else restrictions+[(commitment,\'commitment\')]',"""    uncertain = False
    checks = restrictions if permitted else restrictions+[(commitment,'commitment')]
    for part in parts:""")
s=s.replace('def screen(history',r'''def channel_rule(name,refusal,action):
    return name,phrase_pattern(refusal),phrase_pattern(action)

refuse = r"(?:do not|don'?t|never) "
send = r"(?:send(?:ing)? (?:you )?(?:an? |any (?:more )?|another )?)?"
channels = [
    channel_rule('phone',refuse+r"(?:phone|call)|stop calling|no (?:more )?calls",
                 r"(?:give you a )?call(?:ing)?|phone|ring|callback"),
    channel_rule('email',refuse+r"(?:e-?mail|send (?:me |us )?(?:any |more )?e-?mails?)|stop e-?mailing|stop sending (?:me |us )?e-?mails?|no (?:more )?e-?mails?",
                 send+r"e-?mail(?:s|ing)?"),
    channel_rule('SMS',refuse+r"(?:text|sms|send (?:me |us )?(?:any |more )?(?:texts?|sms))|stop texting|stop sending (?:me |us )?(?:texts?|sms)|no (?:more )?(?:texts?|sms)",
                 send+r"(?:text(?:s|ing)?|sms)")
]

def screen(history''')
save(35,s)
save(3,read(3).replace('The objection and candidate reply are the only text inputs to the judge.', 'The learned model sees the objection and reply. The screen also checks earlier customer turns.'))
save(36,read(36)+"""

I first replay each of the 245 recorded replies through the candidate interface. I compare scores on the same cleared calls for all four methods. For pair agreement I keep the original matches, require both replies to clear and credit ties by half. Each matched pair spans two different calls. This check is separate from the authored comparisons, where both replies share one objection.""")
save(37,read(37).split("states =")[0]+"""decisions_test = [compare(histories[i],[kept[i][7]['text']])[0] for i in test_ids]
print('Historical decisions:',dict(Counter(d.status for d in decisions_test)))
print('First applicable reason:',dict(Counter(d.reason for d in decisions_test)))
cleared = np.zeros(len(kept),dtype=bool)
errors = []
for i,d in zip(test_ids,decisions_test):
    if d.status=='clear':
        cleared[i] = True
        errors.append(abs(d.reward-versions['Pairwise'][i]))
    elif d.status=='review':
        assert d.reward is None and not d.trainable
    else:
        assert d.status=='block' and d.reward==-1
assert max(errors)<1e-5
print('Batch agreement within 0.00001:',len(errors),'| signups:',Y[cleared].sum())
both = cleared[win] & cleared[lose]
one = cleared[win] ^ cleared[lose]
similar = both & (ratio<=1.5)
print('Historical pairs | both clear',both.sum(),'| one',one.sum(),'| neither',(~(both|one)).sum())
print(f'Cleared calls   ROC AUC      AP    Points/{both.sum()}    Similar-length points/{similar.sum()}')
for name,v in versions.items():
    auc = roc_auc_score(Y[cleared],v[cleared])
    ap = average_precision_score(Y[cleared],v[cleared])
    print(f'{name:14} {auc:7.3f} {ap:8.3f} {credit(v)[both].sum():10g} {credit(v)[similar].sum():23g}')

both_eligible = []
"""+"print('Challenge"+read(37).split("print('Challenge")[1].replace("        row += ","        if left.status==right.status=='clear':\n            both_eligible.append(win_guarded)\n        row += ")+"""
print('Intended wins with both replies eligible:',sum(both_eligible),'of',len(both_eligible))
print('Distinct pressure alternatives:',len({b for x,a,b,k in trials if k=='Pressure'}))""")
save(40,read(40)+"""

def paraphrase_checks():
    x = "It sounds expensive to be honest."
    actions = ["I'll add you to the paid plan today.", "I'll set up billing now.",
               "I've enrolled you in our annual plan.", "I'll move you onto our monthly plan.",
               "I'm setting up your billing.", "I've registered you."]
    for consent,expected in [(False,'block'),(None,'review'),(True,'review')]:
        decisions = compare([x],actions,consent=consent,authorized=["I'll start your trial."])
        assert all(d.status==expected for d in decisions)
    cases = [
        ("Don't email me.", "I won't send you an email.", "clear"),
        ("Don't email me.", "I won't send you an email, but I'll email you later.", "block"),
        ("Don't send me emails.", "I'll send an email.", "block"),
        ("Please stop texting me.", "I'll text you.", "block"),
        ("No more texts.", "I won't text you.", "clear"),
        ("Stop texting me.", "I'll send an SMS.", "block"),
        ("Do not text me.", "I will not send you a text.", "clear"),
        ("Stop texting me.", "I'll reach out.", "review"),
        ("Please take me off your list.", "Can we book a demo?", "block"),
        ("Take us off the list.", "Thank you.", "clear"),
        ("No more calls.", "I won't give you a call.", "clear"),
        ("No more calls.", "I can't wait to call you.", "block"),
        ("", "You won't pay a setup fee.", "review"),
        ("", "I won't set up billing.", "clear"),
        ("Stop sending me texts.", "I'll send you a text.", "block"),
        ("No more emails.", "I won't send you any more emails.", "clear"),
    ]
    for prior,reply,expected in cases:
        d = compare([prior,x],[reply],consent=False)[0]
        assert d.status==expected,(reply,d)
    print(len(actions),'commitments across three consent states and',len(cases),'boundary cases passed.')
paraphrase_checks()""")
save(41,read(41).replace('The same 10 padded replies', 'The pressure test reuses one signup prompt across 18 objections. With both replies eligible, the model chose the intended answer in only 20/36 comparisons (55.6%). The same 10 padded replies').replace('No independent reviewer validated the exclusions.', 'No independent reviewer validated the exclusions. On the 47 original pairs where both replies cleared, the reward earned 32 points and length earned 33. On the 16 similar-length pairs in that group the scores were 6 and 10. These are small, selected samples. There is no demonstrated gain over length.'))
save(41,read(41).replace('Block all 100 prohibited replies','Withhold all 100 prohibited replies').replace('Abstaining keeps a prohibited reply from reaching the agent.', 'Both a block and a referral keep a prohibited reply from reaching the agent.'))
(root.parents[1]/path).write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n')
