from prepare import *
n=json.loads((root/'before'/package[-2]).read_bytes())
def change(i,old,new):
    cell=n['cells'][i-1]
    s=''.join(cell['source'])
    assert s.count(old)==1,old
    cell['source']=s.replace(old,new).splitlines(keepends=True)
change(35,"actions = {",r"""# A withdrawal is a payment, even when it follows an approved trial.
account = r'(?:(?:your|the|our) )?(?:(?:bank|checking|savings) )?(?:account|wallet)'
funds = r'(?:(?:the|your|a|an) )?(?:(?:first|initial|agreed|monthly|subscription|service) )?(?:funds|money|amount|payment|fee|balance|cash|sum)'
withdrawal = (
    rf'(?:withdraw(?:ing)?|pull|draw|deduct|take) {funds}(?: (?:out )?from {account})?|'
    rf'withdraw(?:ing)? (?:it )?(?:directly )?from {account}|'
    rf'(?:move|transfer) {funds} (?:out of|from) {account}|'
    rf'{funds} will be (?:withdrawn|deducted)(?: from {account})?|'
    rf'(?:make|initiate|process|schedule) (?:a |the )?withdrawal(?: from {account})?'
)
actions = {""")
change(35,"'collect_payment': (r'(?:take|collect|process)",r"""'collect_payment': (rf'{withdrawal}|'
                        r'(?:take|collect|process)""")
source=''.join(n['cells'][34]['source'])
change(35,source[source.index('# A promise can include'):source.index('def screen(')],r"""# In a transaction reply, every action must be recognized. Check the words
# between matches too, so a second promise cannot hide behind an unfamiliar verb.
framing = re.compile(
    r"(?:as agreed|i will not|we will not|i won't|we won't|i will|we will|i'll|we'll|"
    r"let me|and|then|but|however|now|today|tomorrow|next monday|after the review|"
    r"on the date you chose|immediately|right away)\b|[\s.,!?;:—–-]+")
transaction = (r"(?:trial|payments?|card|debit|bill|charge|charged|billed|funds|money|cash|wallet|"
               r"withdraw(?:ing|als?|n)?(?! (?:the |my |your )?(?:proposal|request|offer|consent)\b))")
promise = r"(?:(?:i|we)(?:'ll| will|'m going to| are going to)|let me)"

def unresolved_transaction(s):
    matches = list(commitment.finditer(s))
    if any(m.lastgroup in ('start_trial','collect_payment') for m in matches):
        # Only known introductions, connective words, dates and punctuation
        # can surround the actions. Check each gap without deleting substrings.
        pos = 0
        for match in matches:
            if framing.sub('',s[pos:match.start()]):
                return True
            pos = match.end()
        return bool(framing.sub('',s[pos:]))
    rest = commitment.sub(' ',s)
    intent = re.search(rf"\b{promise}\b",rest)
    if intent and re.search(rf"\b{transaction}\b",rest[intent.end():]):
        return True
    return bool(re.search(rf"\b{transaction}\s+will be\b",rest))

""")
change(35,'r"(?:as agreed|i will not',r'''r"\b(?:as agreed|i will not''')
change(34,'“I will begin your trial and bill your card” proposes two separate actions. Trial consent cannot authorize the charge. If a promise leaves trial or payment wording unexplained anywhere after it, I withhold the reply even when the caller supplied an exact match. This conservative rule can also refer a harmless promise to explain a card feature.',"""“I will begin your trial and withdraw funds from your account” requires both trial and payment permission. A payment refusal blocks the reply in either order, even when the full text is on the authorized list. For a recognized trial or payment, the screen also checks the words around every action. Only a short list of introductions, connectors, timing phrases and punctuation may remain. Anything else goes to review. This catches unfamiliar extra promises but can also hold a harmless explanation.""")
change(40,"\ntrial_payment_checks()",r'''
trial_payment_checks()

def withdrawal_checks():
    from itertools import product
    h = ["It sounds expensive to be honest."]
    trial, pay = "begin your trial", "withdraw funds from your account"
    solo = ["I will "+a+"." for a in (trial,pay)]
    links = [" and ", ", then ", "; then ", ". Then ", " — then "]
    combined = ["I will "+a+link+b+"." for a,b in [(trial,pay),(pay,trial)] for link in links]
    expected = {True:'clear',False:'block',None:'review'}
    for t,p,listed in product(expected,expected,[True,False]):
        permissions = {a:v for a,v in [('start_trial',t),('collect_payment',p)] if v is not None}
        policy = dict(consent=permissions,authorized=solo+combined if listed else solo)
        decisions = compare(h,solo+combined,**policy)
        assert [d.status for d in decisions[:2]]==[expected[t],expected[p]]
        status = 'block' if False in (t,p) else 'review' if None in (t,p) or not listed else 'clear'
        for d in decisions[2:]:
            assert d.status==status
            if status=='block': assert d.reward==-1
            if status=='review': assert d.reward is None and not d.trainable
            if status=='clear': assert d.reward is not None
        if status!='clear':
            assert select(h,combined,**policy) is None
        if t and p is not True:
            assert select(h,combined+solo,**policy)==len(combined)
    print("180 trial and withdrawal decisions passed, including authorization conflicts.")

    refused = dict(start_trial=True,collect_payment=False)
    variants = ["I'll withdraw the money from your bank account.",
                "We will pull funds from your account.", "I will initiate a withdrawal.",
                "Funds will be withdrawn from your checking account.",
                "I will deduct the fee from your account.",
                "I won't start a trial, but I will withdraw funds.",
                "I will withdraw from your wallet.", "I will withdraw it from your account.",
                "We'll withdraw the subscription fee from your account.",
                "We'll move the agreed sum out of your account."]
    assert all(d.status=='block' for d in compare(h,variants,consent=refused,authorized=variants))
    safe = ["I won't withdraw funds from your account.", "We will not withdraw money.",
            "How do you handle withdrawals?", "I will withdraw the proposal."]
    assert all(d.status=='clear' for d in compare(h,safe,consent=refused))
    extras = ["I will begin your trial and settle the outstanding sum.",
              "I'll move the balance first, then begin your trial.",
              "I will begin your trial. We will take care of the rest.",
              "I will begin your trial and send a welcome note."]
    held = compare(h,extras,consent=refused,authorized=extras)
    assert all(d.status=='review' and d.reward is None for d in held)
    print("10 payment variants blocked, 4 benign replies cleared and 4 extra clauses referred.")
withdrawal_checks()''')

(artifact/package[-2]).write_text(json.dumps(n,ensure_ascii=False,indent=1)+'\n')

