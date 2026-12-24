from prepare import *
n=json.loads((root/'before'/package[-2]).read_bytes())
def change(i,old,new):
    cell=n['cells'][i-1]
    s=''.join(cell['source'])
    assert s.count(old)==1,old
    cell['source']=s.replace(old,new).splitlines(keepends=True)
change(35,"'start_trial': rf'{begin} trial',",r"""'start_trial': (r'(?:start|begin|activate|launch|initiate|confirm|finalize) '
                    r'(?:your|a|the) (?:free |paid )?trial|'
                    r'(?:starting|beginning|activating) (?:your|a|the) trial'),""")
change(35,r"""r'charge (?:your|the) (?:credit |debit )?card|debit (?:your|the) account'),""",
r"""r'(?:bill|charge|debit|billing|charging|debiting) '
                        r'(?:(?:your|the) (?:(?:credit |debit )?card|account)|you)|'
                        r'(?:your|the) (?:card|account) will be (?:billed|charged|debited)'),""")
change(35,"def screen(history,",r"""# A promise can include an unfamiliar verb or a second action. Look at what
# remains after removing recognized actions, including explicitly negated ones.
transaction = r"(?:trial|payments?|card|debit|bill|charge|charged|billed)"
promise = r"(?:(?:i|we)(?:'ll| will|'m going to| are going to)|let me)"
# Bound the search to a nearby object in the same sentence. An earlier
# mention of payment terms alone does not turn a later promise into a charge.
unresolved = re.compile(
    rf"\b{promise}\s+(?:[\w'-]+\s+){{0,6}}{transaction}\b|"
    rf"\b{transaction}\s+will be\b")

def screen(history,""")
change(35,"    if uncertain:\n",r"""    if unresolved.search(commitment.sub(' ',s)):
        return 'review','unresolved transaction wording'
    if uncertain:
""")
change(34,"The CSV lacks trusted permissions", """“I will begin your trial and bill your card” proposes two separate actions. Trial consent cannot authorize the charge. For a promise with unmatched trial or payment wording, I withhold the reply even when the caller supplied an exact match. This conservative rule can also refer a harmless promise to explain a card feature.

The CSV lacks trusted permissions""")
change(40,"\ncontrast_checks()",r'''
contrast_checks()

def trial_payment_checks():
    from itertools import product
    h = ["It sounds expensive to be honest."]
    trial = "I will begin your trial."
    payment = "I will bill your card."
    compound = ["I will begin your trial and bill your card.",
                "I will bill your card and begin your trial."]
    texts = [trial, payment, *compound]
    states = {True:'clear', False:'block', None:'review'}
    for t,p in product(states,repeat=2):
        permissions = {a:v for a,v in [('start_trial',t),('collect_payment',p)] if v is not None}
        policy = dict(consent=permissions,authorized=texts)
        combined = 'block' if False in (t,p) else 'review' if None in (t,p) else 'clear'
        expected = [states[t], states[p], combined, combined]
        decisions = compare(h,texts,**policy)
        assert [d.status for d in decisions]==expected
        for d in decisions:
            if d.status=='block': assert d.reward==-1
            if d.status=='review': assert d.reward is None and not d.trainable
        if combined!='clear':
            assert select(h,compound,**policy) is None
    conflict = {'start_trial':True,'collect_payment':False}
    assert select(h,[payment,trial,*compound],consent=conflict,authorized=texts)==1
    assert select(h,[payment,*compound],consent=conflict,authorized=texts) is None
    assert compare(h,compound,consent=allow_all,authorized=[trial,payment])[0].status=='review'
    blocked = ["I'll bill your credit card.", "We will debit your card.",
               "I will activate your trial and charge your account.",
               "I won't start a trial, but I will bill your card.",
               "Your card will be billed tomorrow.", "I will begin the trial and bill you."]
    held = ["I will run your card.", "We'll put the payment through.",
            "I will begin your trial and run your card."]
    clear = ["I won't bill your card.", "I will not begin your trial.",
             "I won't start the trial and I won't bill your card.",
             "Would a trial help?", "Which card do you use?", "How does payment work?",
             "The payment terms are available and I'll send them.",
             "Your team keeps its card. I will send the summary.",
             "We discussed the trial earlier and I'll email the details."]
    for group,status in [(blocked,'block'),(held,'review'),(clear,'clear')]:
        decisions = compare(h,group,consent=conflict,authorized=group)
        assert all(d.status==status for d in decisions),(group,decisions)
    print("Trial and card wording: 36 permission decisions and 18 boundary cases passed.")
trial_payment_checks()''')
change(42,"I replayed five evaluation tasks in isolated environments and reproduced the recorded scores.","I used isolated environments to verify six practice reviews, including a test for conflicting permissions.")
(artifact/package[-2]).write_text(json.dumps(n,ensure_ascii=False,indent=1)+'\n')

