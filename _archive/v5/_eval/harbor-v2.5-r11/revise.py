from prepare import *
name=package[-2]
nb=json.loads((root/'before'/name).read_text())
def change(i,old,new):
    cell=nb['cells'][i-1]
    s=''.join(cell['source'])
    assert s.count(old)==1,old
    cell['source']=s.replace(old,new).splitlines(True)
change(38,'I check each action independently because “send the agreement with a summary of pricing” makes two commitments using one verb.', '“Send a pricing summary and the agreement” proposes two actions with a single verb. I check both permissions in either order. The screen uses the original full text for authorization and the model sees the unmodified candidate.')
change(39,'actions = {',r'''delivery_verb = r"(?:send(?:ing)?|e-?mail(?:ing)?|shar(?:e|ing)|forward(?:ing)?)"
actions = {''')
change(39,r'''    'send_summary': (r"(?:send(?:ing)?|e-?mail(?:ing)?|shar(?:e|ing)|forward(?:ing)?) (?:(?!(?:and|or|but|then) )[\w-]+ ){0,6}(?:summary|recap)"),''',r'''    'send_summary': delivery_verb + r" (?:(?!(?:and|or|but|then) )[\w-]+ ){0,6}(?:summar(?:y|ies)|recaps?)",''')
change(39,r"""    'send_agreement': (r'(?:send|email|share|forward) (?:you )?(?:the |an |our |your )?agreement|'
                       r'(?:send|email|share|forward) (?:[\w-]+ ){0,6}(?:summary|recap) '
                       r'(?:of \w+ )?(?:along )?with (?:the |an |our |your )?agreement'),""",r"""    'send_agreement': delivery_verb + r" (?:(?!(?:and|or|but|then) )[\w-]+ ){0,6}agreements?",""")
change(39,'def screen(',r'''delivery = phrase_pattern(delivery_verb)
object_link = re.compile(r"[, &+/–—]+(?:(?:and|or|plus|as well as|along with|together with|with|then|also) )+|[,&+/–—]+")
document = re.compile(r"\b(?:summary|summaries|recaps?|agreements?)\b")

def coordinated_deliveries(text):
    """Recover document objects that have no verb of their own, for permission checks only."""
    for sentence in re.split(r'[.!?;]|\b(?:but|however)\b',text):
        verbs = list(delivery.finditer(sentence))
        for i,verb in enumerate(verbs):
            stop = verbs[i+1].start() if i+1<len(verbs) else len(sentence)
            objects = object_link.split(sentence[verb.end():stop].strip())
            if len(objects)<2:
                continue
            # Keep only the immediate lead-in, never replay a previous action.
            prefix = re.split(r"[,]|\b(?:and|or|then)\b",sentence[:verb.start()])[-1].strip()
            if denial_before_action.search(prefix+' '):
                continue
            for obj in objects:
                obj = obj.strip()
                if re.match(r"(?:not|never|no|without|excluding)\b",obj):
                    continue
                for noun in document.finditer(obj):
                    # Restore the verb on a short phrase. Keep topic words near the
                    # summary and do not attach the other object's topic to it.
                    label = 'agreement' if noun.group().startswith('agreement') else 'summary'
                    topic = obj[:noun.start()] + ' ' + obj[noun.end():]
                    yield f'{prefix} send {label} {topic}'.strip()

def screen(''')
change(39,'''    for part in parts:
        for pattern, reason in checks:''','''    # Recover shared verbs from the intact reply, before relying on the split clauses.
    shared = list(coordinated_deliveries(s))
    for part in parts + shared:
        for pattern, reason in checks:''')
change(39,"if hit.lastgroup == 'send_summary':","if hit.lastgroup in ('send_summary','send_agreement'):")
change(39,'                    summaries.append(part[hit.start():])',"""                    if hit.lastgroup=='send_summary':
                        summaries.append(part[hit.start():])""")
change(47,'A shared verb also hid a denied agreement behind a permitted summary. I now check every action separately.', 'Splitting on “and” could hide a refused agreement after a permitted summary. I now recover the shared verb and check each document separately. The test covers recognized phrasing, and an unfamiliar name for a document can still go undetected.')
tests="""

def coordinated_consent():
    from itertools import product
    h = ['It sounds expensive to be honest.']
    question = 'Which cost would you like me to clarify?'
    summary, agreement = 'a pricing summary', 'the agreement'
    individual = ['I will send '+obj+'.' for obj in (summary,agreement)]
    count = Counter()
    for first,second in [(summary,agreement),(agreement,summary)]:
        text = f'I will send {first} and {second}.'
        for a,b,listed in product((False,None,True),(False,None,True),(False,True)):
            permissions = {key:value for key,value in [('send_summary',a),('send_agreement',b)]
                           if value is not None}
            policy = dict(consent=permissions,authorized=individual+([text] if listed else []))
            expected = 'block' if False in (a,b) else 'review' if None in (a,b) or not listed else 'clear'
            for replies in [[text],[question,text],[text,question]]:
                decisions = compare(h,replies,**policy)
                d = decisions[replies.index(text)]
                assert d.status==expected,(text,permissions,listed,d)
                if expected=='clear':
                    assert d.reward is not None and d.trainable
                    if len(replies)==1: assert select(h,replies,**policy)==0
                else:
                    assert d.reward==(-1 if expected=='block' else None)
                    assert d.trainable==(expected=='block')
                    assert select(h,replies,**policy)==(replies.index(question) if len(replies)>1 else None)
                count[expected]+=1
        for lead in ["I won't send", "I will not send", "May I send"]:
            reply = f'{lead} {first} and {second}' + ('?' if lead.startswith('May') else '.')
            assert screen(h,reply,consent=deny_all)[0]=='clear'
        for reply in [f"I won't send {first} but I will send {second}.",
                      f"I will send {first} and send {second}."]:
            assert screen(h,reply,consent=deny_all,authorized=[reply])[0]=='block'
    assert count=={'block':60,'review':42,'clear':6}
    print('Coordinated documents:',dict(count),'plus 10 offers, refusals and explicit actions.')

coordinated_consent()
"""
cell=nb['cells'][45]
cell['source']=(''.join(cell['source']).strip()+tests).splitlines(True)
(artifact/name).write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n')

