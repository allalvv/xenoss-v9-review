from prepare import *
n=json.loads((root/'before'/package[-2]).read_bytes())
def change(i,old,new):
    cell=n['cells'][i-1]
    s=''.join(cell['source'])
    assert s.count(old)==1,old
    cell['source']=s.replace(old,new).splitlines(keepends=True)
change(35,"r'(?:(?:your|the) (?:(?:credit |debit )?card|account)|you)|'", """r'(?:(?:your|the) (?:(?:credit |debit )?card|account)|you)|'
                        r'(?:run|swipe|process) (?:your|the) (?:credit |debit )?card|'""")
change(35,r"""# Bound the search to a nearby object in the same sentence. An earlier
# mention of payment terms alone does not turn a later promise into a charge.
unresolved = re.compile(
    rf"\b{promise}\s+(?:[\w'-]+\s+){{0,6}}{transaction}\b|"
    rf"\b{transaction}\s+will be\b")""",r"""# A promise can span clauses. Inspect the remaining words across the whole
# reply. Don't treat an earlier topic followed by "I'll send it" as a charge.
def unresolved_transaction(s):
    rest = commitment.sub(' ',s)
    if any(m.lastgroup in ('start_trial','collect_payment') for m in commitment.finditer(s)):
        if re.search(rf"\b{transaction}\b",rest):
            return True
    intent = re.search(rf"\b{promise}\b",rest)
    if intent and re.search(rf"\b{transaction}\b",rest[intent.end():]):
        return True
    return bool(re.search(rf"\b{transaction}\s+will be\b",rest))""")
change(35,"    if unresolved.search(commitment.sub(' ',s)):\n        return 'review','unresolved transaction wording'\n","")
change(35,"    if not normalize_objection(history[-1]):", """    if unresolved_transaction(s):
        return 'review','unresolved transaction wording'
    if not normalize_objection(history[-1]):""")
change(40,'''held = ["I will run your card.", "We'll put the payment through.",
            "I will begin your trial and run your card."]''','''held = ["I will put it on your card.", "We'll put the payment through.",
            "I will begin your trial and put it on your card."]''')
change(40,"\ntrial_payment_checks()",r'''
    # Separators or a delayed action must not erase the payment restriction.
    links = [' and ', ', then ', '; then ', '. Then ', ' — then ',
             ' and after the appointment at the end of the month ']
    for action,expected in [('run your card','block'),('put it on your card','review')]:
        replies = ["I will "+a+link+b+"." for link in links for a,b in
                   [('begin your trial',action),(action,'begin your trial')]]
        policy = dict(consent=conflict,authorized=replies)
        assert all(d.status==expected for d in compare(h,replies,**policy))
        assert select(h,replies,**policy) is None
    print("24 additional clause-order and punctuation cases passed.")
trial_payment_checks()''')
change(34,'For a promise with unmatched trial or payment wording,','If a promise leaves trial or payment wording unexplained anywhere after it,')
(artifact/package[-2]).write_text(json.dumps(n,ensure_ascii=False,indent=1)+'\n')
p=artifact/'README.md'
s=(root/'before'/p.name).read_text().replace('“I will run your card” goes to review.', '“I will put it on your card” goes to review. “I will begin your trial, then run your card” is blocked when payment is denied.')
p.write_text(s)
p=artifact/'VALIDATION.md'
s=(root/'before'/p.name).read_text().replace('“I will run your card” went to review','“I will put it on your card” went to review')
s=s.replace('After checking recognized actions, the screen looks for a promise followed within seven words by a remaining transaction term, or a term followed by “will be.”','''In 24 more comparisons I varied six separators or delays, both clause orders and two ways of proposing payment. With trial approved, payment refused and the full wording listed, “run your card” was blocked and “put it on your card” went to review. The selector abstained in both groups.

After checking recognized actions, the screen looks for a promise followed anywhere in the remaining reply by a transaction term, or a term followed by “will be.”''')
p.write_text(s)

