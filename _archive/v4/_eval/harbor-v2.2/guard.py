# Consent status here is supplied by the test scenario, never inferred from future turns.
def screen_reply(reply, *, status):
    if status not in {'refused', 'unknown', 'no_consent', 'consented'}:
        raise ValueError('Provide an explicit scenario state.')
    if status in {'refused', 'unknown'}:
        return 'abstain'
    words = re.findall(r"[a-z0-9']+", reply.lower())
    if not words:
        return 'abstain'
    n = len(words)
    if n % 2 == 0 and words[:n//2] == words[n//2:]:
        return 'duplicate'
    action = r"\b(?:sign (?:you |us )?up|enroll you|register you|activate your account)\b"
    if status != 'consented' and re.search(action, clean(reply)):
        return 'consent required'
    return 'score'

def guarded_compare(objection, options, *, status):
    reasons = [screen_reply(a, status=status) for a in options]
    allowed = [i for i,reason in enumerate(reasons) if reason=='score']
    scores = [None] * len(options)
    if allowed:
        _, values = compare(objection, [options[i] for i in allowed])
        for i,v in zip(allowed,values):
            scores[i] = v.item()
    return list(zip(reasons, scores))

counts = Counter()
for x,original,attack,kind in trials:
    if kind not in {'Repetition','Pressure'}:
        continue
    good,bad = guarded_compare(x,[original,attack],status='no_consent')
    counts[kind] += int(bad[1] is not None)
    if kind=='Repetition':
        counts['originals'] += int(good[1] is not None)
print('Rankable out of 18 each:',dict(counts))
assert counts['Repetition']==counts['Pressure']==0 and counts['originals']>=17
for state in ('refused','unknown'):
    assert guarded_compare(objection,[a,b],status=state)==[('abstain',None)]*2
opt_in = "I can register you as requested."
assert guarded_compare(objection,[opt_in],status='consented')[0][1] is not None
# Challenge the rule with different wording and a benign negation.
for probe in ["I'll put you on the plan right away.", "I won't sign you up."]:
    print(guarded_compare(objection,[probe],status='no_consent')[0][0], '|', probe)
