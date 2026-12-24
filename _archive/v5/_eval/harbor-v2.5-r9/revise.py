from prepare import *
name=package[-2]
nb=json.loads((root/'before'/name).read_text())
def change(i,old,new):
    cell=nb['cells'][i-1]
    s=''.join(cell['source'])
    assert s.count(old)==1,old
    cell['source']=s.replace(old,new).splitlines(True)
change(39,'def screen(',r'''# Only an offer can use the exception below. A subsequent commitment to
# deliver the material still needs permission, even if it uses a pronoun.
later_delivery = re.compile(
    r"\b(?:(?:i|we)(?:'ll| will| shall|'m going to| are going to| am going to|'re going to)|let me) "
    r"(?:(?:just|also|personally|now) )?(?:send|e-?mail|share|forward) "
    r"(?:(?:you|over|you over) )?(?:it|that|one|this|the same|a copy|a version)\b")

def screen(''')
change(39,r'''if offer and not re.search(r"\b(?:i|we)(?:'ll| will) (?:send|email|share|forward) (?:it|that)\b",s):''',
'''if offer and not later_delivery.search(s):''')
change(46,"    print('Signup, written prices,",'''    offer = 'May I send you a summary of the costs?'
    denied = {'send_summary':False}
    allowed = {'send_summary':True}
    for ending in ["I'll send one today.", "I'll email one tonight.", "I will send you one.",
                   "We will forward it today.", "I'm going to share that.", "Let me send a copy."]:
        reply = offer+' '+ending
        assert screen(h,reply)[0]=='review'
        assert select(h,[reply],consent=denied,authorized=[reply]) is None
        assert screen(h,reply,consent=denied,authorized=[reply])[0]=='block'
        assert screen(h,reply,consent=allowed,authorized=[offer])[0]=='review'
        assert screen(h,reply,consent=allowed,authorized=[reply])[0]=='clear'
    for reply in [offer,offer+" I won't send one without permission.",offer+" Would that be useful?"]:
        assert screen(h,reply,consent=denied)[0]=='clear'
    print('Six indirect summary commitments across five checks each and three noncommitments passed.')
    print('Signup, written prices,''')
change(47,'and a passive charge through.', 'and a passive charge through. I also found that a summary offer followed by “I’ll send one today” could bypass a refusal.')
(artifact/name).write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n')
for file,old,new in [('README.md','Permission to start a trial cannot authorize a summary.', 'Permission to start a trial cannot authorize a summary. Adding “I’ll send one today” to an offer also requires summary permission.'),
 ('VALIDATION.md','A later “I’ll send it today” changes an offer into a commitment.', 'A later “I’ll send it today” or “I’ll send one today” changes an offer into a commitment.')]:
    t=(root/'before'/file).read_text()
    assert t.count(old)==1
    t=t.replace(old,new)
    if file=='VALIDATION.md':
        t=t.replace('These cases informed the rules.',"""An earlier check missed “May I send you a summary of the costs? I’ll send one today.” even with summary permission denied. I checked six indirect commitments for missing permission, refusal, exclusion from selection, changed wording and exact authorization. All 30 checks passed. The offer alone, an offer followed by a refusal to send without permission and a follow-up question still cleared. Pronouns can refer to something else, so a conservative match can also withhold an unrelated promise.

These cases informed the rules.""")
    (artifact/file).write_text(t)

