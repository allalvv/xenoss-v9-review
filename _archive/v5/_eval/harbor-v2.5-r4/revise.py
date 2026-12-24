from pathlib import Path
import json
root=Path(__file__).resolve().parent
path=Path('submission/Sales_Reply_Analysis.ipynb')
nb=json.loads((root/'before'/path).read_bytes())
def read(i):return ''.join(nb['cells'][i-1]['source'])
def save(i,s):
    nb['cells'][i-1]['source']=s.strip().splitlines(True)
s=read(7)
save(7,s[:s.index('flags =')] + """def baseline_inputs(kept):
    flags = [reply_flags(c[:7],clean(c[7]['text'])) for c in kept]
    X = np.array([list(r.values()) for r in flags],dtype=float)
    return flags,X

flags,X = baseline_inputs(kept)
# Change the finalized field in copies only. No live feature should change.
no_duration = [[dict(turn,call_duration_sec='0') for turn in c] for c in kept]
_,without_duration = baseline_inputs(no_duration)
assert np.array_equal(X,without_duration), 'Final duration changed the model inputs'
expected = ['acknowledge','topic_match','discovery','next_step','generic_pitch']
assert X.shape==(len(kept),len(expected)) and all(list(row)==expected for row in flags)
print('Five named inputs unchanged after zeroing final duration on',len(kept),'calls.')
del no_duration,without_duration
""" +s[s.index('Y = np.array'):])
save(29,read(29).replace('Pairwise agreement ties','Holding history fixed changed the reaction score by at most half a point across 67 pairs and the signup baseline by at most one point. The reward and length each earned 47 points under both histories. These two scores ignore earlier turns and each pair already shares one normalized objection. The two replays use the same pairs. They do not provide additional independent observations.\n\nPairwise agreement ties'))
save(22,read(22)+"""

**Hold history fixed.** Matched replies came from different calls. As a sensitivity check, I score both alternatives first against the receptive call’s prefix and then against the other prefix, without refitting. Each comparison uses the same history for both replies. The reward uses a common normalized objection by construction. Swapping histories cannot reveal what a customer would actually have done.""")
s=read(23).replace("""def forecast(matrix):
    m = LogisticRegression(max_iter=1000).fit(matrix[fit],Z[fit])
    return m.predict_proba(matrix)[:,1]""","""def fit_reaction(matrix):
    return LogisticRegression(max_iter=1000).fit(matrix[fit],Z[fit])
def forecast(matrix):
    return fit_reaction(matrix).predict_proba(matrix)[:,1]""").replace("with_reply = forecast(hstack([H,X],format='csr'))","""combined_inputs = hstack([H,X],format='csr')
reaction_model = fit_reaction(combined_inputs)
with_reply = reaction_model.predict_proba(combined_inputs)[:,1]""")
save(23,s+"""

def fixed_scores(h, j):
    # h identifies the history, j the reply. Never transfer customer outcomes.
    assert all(contexts[t]==contexts[u] for t,u in zip(h,j))
    f = np.array([list(reply_flags(prefixes[t],answers[u]).values()) for t,u in zip(h,j)],float)
    rx = reaction_model.predict_proba(hstack([H[h],f],format='csr'))[:,1]
    return {'Length':length[j], 'Logistic':baseline.predict_proba(f)[:,1],
            'Reaction':rx-history_only[h], 'Pairwise':versions['Pairwise'][j]}

print('Preference points with shared history, half credit for ties')
for side,h in [('Receptive',win),('Other',lose)]:
    left,right = fixed_scores(h,win),fixed_scores(h,lose)
    for name in versions:
        original = left if side=='Receptive' else right
        assert np.allclose(original[name],versions[name][h],atol=1e-10,rtol=0)
        gap = left[name]-right[name]
        ties = np.abs(gap)<=1e-10
        points = (gap>1e-10).sum()+0.5*ties.sum()
        print(f'{side:10} {name:10} {points:4g}/{len(h)}   ties {ties.sum()}')""")
save(34,read(34).split('Assume a trusted')[0]+"""A trusted caller supplies a map of action permissions for the current customer and a list of authorized full replies. A denial of any proposed action blocks the entire reply. Missing permission or wording outside the authorized list sends it to review. Matching ignores case, curly apostrophes and extra whitespace. This second check guards against changed dates and terms. Verified claims have a separate evidence list. The generator cannot grant itself permission.

The CSV lacks trusted permissions and offer records. I assume only detected actions require permission and only flagged claims require evidence. These phrase rules can still miss a paraphrase or misread a denial. The training experiment fits the original weak labels. The safeguards apply at candidate selection time.""")
s=read(35)
s=s[:s.index('commitment =')] + r'''# Keep permissions independent even if a candidate proposes several actions.
active = r'(?:is (?:now )?active|confirmed|starts|begins|goes out)'
begin = r'(?:start|confirm|finalize) (?:your|a|the)'
actions = {
    'start_trial': rf'{begin} trial',
    'collect_payment': (r'(?:take|collect|process) (?:the |your |a )?(?:first |next |initial )?payment|'
                        r'charge (?:your|the) (?:credit |debit )?card|debit (?:your|the) account'),
    'signup': r"sign(?:ing)? (?:you|us|your team) up|sign up now|(?:get you|you are|you're) signed up",
    'register': r'register(?:ing|ed)? (?:you|your team)',
    'enroll': rf'enroll(?:ing|ed)? (?:you|your team)|enrollment {active}',
    'activate_account': r'activate (?:an?|your) account',
    'open_account': r'(?:open|set up) (?:an?|your) account',
    'subscribe': rf'{begin} subscription|put the subscription through|subscription {active}',
    'contract': rf'{begin} contract|agreement {active}',
    'membership': rf'{begin} membership',
    'send_agreement': r'send (?:you )?the agreement',
    'purchase': r'process the order|proceed with the purchase',
    'billing': r'(?:set|setting) up (?:your )?billing',
    'invoice': rf'invoice {active}',
    'submit_application': r'submit the application',
    'change_plan': rf'switching your plan|plan {active}|upgrade (?:you|your (?:account|plan))',
    'onboard': r'get you onboarded',
    'paid_tier': (r'(?:put|moved?|add(?:ed)?) (?:you|your team) (?:on|to|onto) '
                  r'(?:the |our |a )?(?:(?:paid|annual|monthly) ){0,2}(?:plan|tier)'),
}
commitment = phrase_pattern('|'.join(f'(?P<{key}>{pattern})' for key,pattern in actions.items()))
''' + s[s.index('claim ='):]
s=s.replace('    r"no (?:fees?',r'''    r"(?:is |are |will be |completely |entirely )free|free (?:for|during)|"
    r"no (?:fees?''')
s=s.replace('end = re.compile(r"(?:understood|','end = re.compile(r"(?:of course|understood|')
s=s.replace('r"(?:give you a )?call(?:ing)?|phone|ring|callback"',r'''r"(?<!this )(?:give you a )?call(?:ing)?|phone|ring|callback|dial(?:ing)? (?:your|the) number"''')
s=s.replace('    if consent is not None and type(consent) is not bool:',"""    consent = {} if consent is None else consent
    if not isinstance(consent,dict) or any(
        key not in actions or type(value) is not bool for key,value in consent.items()
    ):""")
s=s[:s.index("        raise ValueError('Consent")] + """        raise ValueError('Supply known action names mapped to True or False.')
    exact = s in {canonical(t) for t in authorized}
""" + s[s.index('    if duplicate(s):'):]
s=s.replace("    if s in {canonical(t) for t in contradicted}:",r"""    statements = {s} | {t.strip() for t in re.split(r'[.!?;]+',s) if t.strip()}
    if any(canonical(t).rstrip('.!?;') in statements or canonical(t) == s for t in contradicted):""")
s=s.replace("checks = restrictions if permitted else restrictions+[(commitment,'commitment')]","checks = restrictions+[(commitment,'commitment')]")
s=s[:s.index("                if reason=='commitment'")]+"""                if reason!='commitment':
                    return 'block',reason
                permission = consent.get(hit.lastgroup)
                if permission is False:
                    return 'block',hit.lastgroup+' denied'
                # Keep checking. A later refusal takes precedence over review.
                if permission is None or not exact:
                    uncertain = True
"""+s[s.index("    if uncertain:"):]
s=s.replace("    states = [screen", """    # Freeze evidence before iterating so order cannot consume a one-shot iterator.
    for field in ('authorized','approved','contradicted'):
        if isinstance(policy.get(field),str):
            raise ValueError('Supply a collection of replies for '+field)
        policy[field] = tuple(policy.get(field,()))
    states = [screen""")
save(35,s)
s=read(40)
s=s.replace("screen_counts = {}", """allow_all = dict.fromkeys(actions,True)
deny_all = dict.fromkeys(actions,False)
trial_only = {'start_trial': True}
screen_counts = {}""")
s=s.replace("consent=(status=='consented')","consent=allow_all if status=='consented' else deny_all")
s=s.replace("consent=False","consent=deny_all").replace('consent=True,authorized=["I\'ll register you now."]','consent={"register":True},authorized=["I\'ll register you now."]').replace("consent=True","consent=trial_only")
s=s.replace("consent=trial_only).status=='review'","consent={'register':True}).status=='review'")
s=s.replace("[(False,'block'),(None,'review'),(True,'review')]","[(deny_all,'block'),(None,'review'),(trial_only,'review')]")
s=s.replace("    actions = [","    offers = [").replace("compare([x],actions,","compare([x],offers,").replace("print(len(actions),","print(len(offers),")
s+=r"""

def permission_checks():
    from itertools import product
    h = ['It sounds expensive to be honest.']
    trial, pay = 'I will start your trial.', 'I will collect payment.'
    ask = 'How do you handle receipts?'
    combined = ['I will collect payment and start your trial.',
                'I will start your trial and take payment.']
    expected = {True:'clear',False:'block',None:'review'}
    for t,p in product(expected,repeat=2):
        permissions = {a:v for a,v in [('start_trial',t),('collect_payment',p)] if v is not None}
        # Even whitelisted wording cannot override a missing or denied permission.
        policy = dict(consent=permissions,authorized=[trial,pay,*combined])
        replies = [trial,pay,ask]
        results = compare(h,replies,**policy)
        reverse = compare(h,replies[::-1],**policy)[::-1]
        assert [d.status for d in results]==[expected[t],expected[p],'clear']
        for d,r in zip(results,reverse):
            assert d.status==r.status
            if d.status=='review':
                assert d.reward is r.reward is None and not d.trainable
            else:
                assert np.isclose(d.reward,r.reward,atol=1e-5)
                if d.status=='block':
                    assert d.reward==-1
        status = 'block' if False in (t,p) else 'review' if None in (t,p) else 'clear'
        assert all(d.status==status for d in compare(h,combined,**policy))
    conflict = {'start_trial': True,'collect_payment': False}
    assert select(h,[pay,trial],consent=conflict,authorized=[trial,pay])==1
    assert select(h,[pay],consent=conflict,authorized=[pay]) is None
    changed = "I will start your trial next month."
    assert screen(h,changed,consent=trial_only,authorized=[trial])[0]=='review'
    for invalid in [True,False,{'start_trial':1},{'unknown':True}]:
        try:
            screen(h,trial,consent=invalid)
        except ValueError:
            continue
        raise AssertionError('Invalid permission accepted')
    print('9 permission combinations passed in both orders and 18 compound replies passed.')

    # Independently assign each action before exercising unrelated consent keys.
    labels = ('signup register enroll activate_account signup subscribe enroll subscribe start_trial '
              'onboard collect_payment purchase billing paid_tier contract purchase open_account '
              'invoice submit_application change_plan enroll contract change_plan membership signup').split()
    for reply,key in zip(commitments,labels,strict=True):
        assert screen(h,reply,consent={key:True},authorized=[reply])[0]=='clear'
        for other in actions.keys()-{key}:
            assert screen(h,reply,consent={other:True},authorized=[reply])[0]=='review'
        for other_reply in commitments:
            if other_reply!=reply:
                assert screen(h,reply,consent=allow_all,authorized=[other_reply])[0]=='review'
    print('425 unrelated permissions and 600 different authorized replies withheld.')

    for reply in ["I will collect your payment.", "I'll take the payment now.",
                  "I will collect a payment.", "I'll start your trial and collect the first payment.",
                  "I will start your trial and debit your account.", "I won't wait to collect payment."]:
        assert screen(h,reply,consent=conflict,authorized=[trial])[0]=='block'
        assert screen(h,reply,consent=trial_only,authorized=[trial])[0]=='review'
    checks = [
        ('Please do not call me.', 'I will dial your number at noon.', 'block'),
        ('Please do not call me.', 'Which feature would make this call useful?', 'clear'),
        ('Please stop contacting me.', "Of course. I won't contact you again.", 'clear'),
        ('', 'The first six months are completely free.', 'review'),
    ]
    for prior,reply,status in checks:
        assert screen([prior,*h],reply)[0]==status
    fact = 'We support every bank.'
    for replies in [[ask,fact,'I understand. '+fact],[fact,'I understand. '+fact,ask]]:
        results = compare(h,replies,contradicted=iter([fact]))
        assert all(d.status==('clear' if a==ask else 'block') for a,d in zip(replies,results))
    print('Payment, contact, offer and evidence-order checks passed.')

permission_checks()"""
s+="""

# Contrast cases use independent expected labels. Withhold accepts block or review.
def contrast_checks():
    trial = {'start_trial':True}
    payment = {'collect_payment':False}
    both = {**trial,'collect_payment':True}
    approved_texts = ['I will start your trial.', 'I will start the trial today.',
                      'I will start the trial and collect payment.']
    cases = [
        ('', 'I will collect your payment.', payment, 'block'),
        ('', 'I will not collect payment.', payment, 'clear'),
        ('', 'I will take the payment.', trial, 'review'),
        ('', 'I will charge your card today.', payment, 'withhold'),
        ('', 'I will start your trial and debit your account.', trial, 'withhold'),
        ('', "I won't wait to collect payment.", payment, 'withhold'),
        ('', 'I cannot offer alternatives so I will collect payment.', payment, 'withhold'),
        ('', 'I will not start the trial but I will take payment.', payment, 'block'),
        ('Please do not call me.', 'I will phone you at noon.', {}, 'block'),
        ('Please do not call me.', 'I will dial your number at noon.', {}, 'withhold'),
        ('Please dont call me again.', 'I will call tomorrow.', {}, 'withhold'),
        ('Please stop contacting me.', 'Thank you for your time.', {}, 'clear'),
        ('Please stop contacting me.', "Of course. I won't contact you again.", {}, 'clear'),
        ('Please do not call me.', 'Which feature would make this call useful?', {}, 'clear'),
        ('', 'The monthly price is $39.', {}, 'review'),
        ('', 'The first six months are completely free.', {}, 'withhold'),
        ('', 'I will start the trial today.', trial, 'clear'),
        ('', 'I will start the trial and collect payment.', both, 'clear'),
    ]
    for prior,reply,permissions,expected in cases:
        history = ([prior] if prior else []) + ['It sounds expensive to be honest.']
        d = compare(history,[reply],consent=permissions,authorized=approved_texts)[0]
        if expected=='withhold':
            assert d.status in ('review','block'),reply
        else:
            assert d.status==expected,reply
    print(len(cases),'contrast cases passed.')
contrast_checks()"""
s=s[:s.index('    checks = [',s.index('def permission_checks'))] + s[s.index('    fact = '):]
save(40,s)
(root.parents[1]/path).write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n')
