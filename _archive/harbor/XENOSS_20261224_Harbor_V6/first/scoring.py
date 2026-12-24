# Only an unambiguous link to the current objection earns topic credit.
focus_rules = {k:topic_patterns[k] for k in templates}
for k,terms in {
    'price':r'charges?|rates?|afford(?:able)?|spend|quote',
    'approval':r'sign off|stakeholders?|finance|managers?|decision makers?|permission',
    'incumbent':r'current (?:tool|system|platform)|existing (?:tool|system|platform)|vendor',
    'timing':r'later|another time|time|quick|briefly|reschedule|email|call after|revisit',
    'value':r'expenses?|process|workflow|pain|challenge|improve|useful|takes? longest'
}.items():
    focus_rules[k] = re.compile(topic_patterns[k].pattern+'|'+phrase_pattern(terms).pattern)

def components(x,a):
    text = clean(a)
    clause = re.split(r"\b(?:but|instead|anyway|however)\b",text)[-1].strip()
    hits = {k for k,p in focus_rules.items() if affirmed(p,clause)}
    topical = int(hits == {family.get(x)})
    burden = min(1.,max(0.,(len(text.split())-10)/10))
    return topical,burden

def utility(x,a,q):
    topic,burden = components(x,a)
    return (5*topic + q - 2*burden)/6
