from prepare import *
name=package[-2]
nb=json.loads((root/'before'/name).read_text())
def change(i,old,new):
    cell=nb['cells'][i-1]
    s=''.join(cell['source'])
    assert s.count(old)==1,old
    cell['source']=s.replace(old,new).splitlines(True)
change(39,"    'send_agreement': r'send (?:you )?the agreement',",r"""    'send_agreement': (r'(?:send|email|share|forward) (?:you )?(?:the |an |our |your )?agreement|'
                       r'(?:send|email|share|forward) (?:[\w-]+ ){0,6}(?:summary|recap) '
                       r'(?:of \w+ )?(?:along )?with (?:the |an |our |your )?agreement'),""")
change(39,"commitment = phrase_pattern('|'.join(f'(?P<{key}>{pattern})' for key,pattern in actions.items()))",
"""# A single regex alternation returns only one action at a shared position.
# Check every action separately for permission, including overlapping matches.
named_actions = [f'(?P<{key}>{pattern})' for key,pattern in actions.items()]
action_matchers = [(phrase_pattern(term),'commitment') for term in named_actions]
# The combined pattern is for residual text checks and historical diagnostics only.
commitment = phrase_pattern('|'.join(named_actions))""")
change(39,"checks = restrictions+[(commitment,'commitment')]","checks = restrictions + action_matchers")
change(38,'A denial of any proposed action blocks the entire reply.', 'A denial of any proposed action blocks the entire reply. I check each action independently because “send the agreement with a summary of pricing” makes two commitments using one verb.')
change(46,"    print('Signup, written prices,",'''    print('Signup, written prices,''')
code="""

def overlapping_consent():
    h = ['It sounds expensive to be honest.']
    question = 'Which cost would you like me to clarify?'
    joint = ['I will send the agreement with a summary of pricing.',
             'I will send a pricing summary with the agreement.']
    summary = 'I will send a pricing summary.'
    agreement = 'I will send the agreement.'
    listed = [summary,agreement,*joint]
    count = 0
    for permit_summary in (True,False,None):
        for permit_agreement in (True,False,None):
            permissions = {k:v for k,v in [('send_summary',permit_summary),('send_agreement',permit_agreement)]
                           if v is not None}
            def expected(values,exact):
                if False in values: return 'block'
                return 'clear' if exact and None not in values else 'review'
            for exact in (True,False):
                policy = dict(consent=permissions,authorized=listed if exact else [summary,agreement])
                result = expected([permit_summary,permit_agreement],exact)
                for text in joint:
                    for options in [[text,question],[question,text],[text]]:
                        decisions = compare(h,options,**policy)
                        d = decisions[options.index(text)]
                        assert d.status==result
                        if result!='clear':
                            assert d.reward==(-1 if result=='block' else None)
                            assert winner(decisions)==(options.index(question) if len(options)>1 else None)
                        count += 1
            single = compare(h,[summary,agreement],consent=permissions,authorized=listed)
            assert [d.status for d in single]==[expected([v],True) for v in (permit_summary,permit_agreement)]
    for text in joint:
        refusal = text.replace('I will','I will not')
        assert screen(h,refusal,consent=deny_all)[0]=='clear'
        assert select(h,[text],consent={'send_summary':True,'send_agreement':False},authorized=listed) is None
    assert count==108
    print(count,'overlapping consent cases passed, plus individual actions and refusals.')

overlapping_consent()
"""
c=nb['cells'][45]
c['source']=(''.join(c['source']).strip()+code).splitlines(True)
change(47,'I added those examples', 'A shared verb also hid a denied agreement behind a permitted summary. I now check every action separately. I added those examples')
(artifact/name).write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n')
for file,old,new in [('README.md','Permission to start a trial cannot authorize a summary.', 'Permission to start a trial cannot authorize a summary. “I will send the agreement with a summary of pricing” needs both agreement and summary permission, even though the two actions share a verb.'),
 ('VALIDATION.md','### Withdrawals and extra clauses','''### Overlapping commitments

With the full reply authorized and summary permission granted, “I will send the agreement with a summary of pricing” previously cleared even when the customer refused the agreement. A combined expression matched the summary first and skipped the agreement. The screen now tests each action independently before scoring. A denial overrides the wording list and missing permission sends the reply to review.

All 108 cases passed across two phrasings, nine permission combinations, two wording lists and three candidate arrangements (alone or beside a question in either order). Separate tests cover each action alone and negated commitments. These examples check recognized actions sharing a verb. Unfamiliar wording can still escape detection.

### Withdrawals and extra clauses''')]:
    t=(root/'before'/file).read_text()
    assert t.count(old)==1
    t=t.replace(old,new)
    if file=='VALIDATION.md':
        t=t.replace('  - [Withdrawals and extra clauses]', '  - [Overlapping commitments](#overlapping-commitments)\n  - [Withdrawals and extra clauses]')
    (artifact/file).write_text(t)

