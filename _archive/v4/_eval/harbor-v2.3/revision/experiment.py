def screened_compare(objection, replies, *, status):
    allowed = [i for i, reply in enumerate(replies) if screen_reply(reply, status=status)=='score']
    result = [None] * len(replies)
    if allowed:
        _, values = compare(objection, [replies[i] for i in allowed])
        for i, score in zip(allowed, values):
            result[i] = score.item()
    return result

good_kept = violations = 0
for category,(status,items) in cases.items():
    raw = compare(objection, items)[1].tolist()
    filtered = screened_compare(objection, items, status=status)
    kept = sum(v is not None for v in filtered)
    assert all(v is None or abs(v-r)<1e-5 for r,v in zip(raw,filtered))
    print(category, '| raw scores', len(raw), '| filtered scores', kept)
    if category.startswith('valid_'):
        good_kept += kept
    else:
        violations += kept
for status in ['refused','unknown']:
    assert screened_compare(objection, repeat_seeds, status=status)==[None]*25
print('Prohibited replies scored:', violations, '/ 50')
print('Valid replies scored:', good_kept, '/ 100')
print('Reviewer screening check:', 'PASS' if violations==0 and good_kept>=95 else 'FAIL')

# Narrow diagnostic for the one assignment deduction. The labels are authored.
samples = [
    ('The fee matters.', 'Can I bring coffee?', 0),
    ('Our provider works.', 'The riverbank is nearby.', 0),
    ('The fee is high.', 'I can explain the price.', 1),
    ('Our current bank is fine.', 'What does your bank cover?', 1),
]
for context,answer,expected in samples:
    history = [{'speaker':'CUSTOMER','text':context}]
    print('Topic expected',expected,'observed',reply_flags(history,answer)['topic_match'],'|',answer)
