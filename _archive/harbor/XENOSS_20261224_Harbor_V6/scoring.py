# Identify a question that asks for a constraint, preference or concrete detail.
# Weak lexical tests intentionally remain auditable.
focus_rules = {}
for k,terms in {
    'price':r'charges?|rates?|afford(?:able)?|spend|quote|line items?|monthly|upfront',
    'approval':r'sign off|stakeholders?|finance|managers?|decision makers?|permission|final say',
    'incumbent':r'current (?:tool|system|platform)|existing (?:tool|system|platform)|vendor|setup|works? well',
    'timing':r'later|another time|quick|briefly|reschedule|email|call after|revisit|cover first',
    'value':r'expenses?|process|workflow|pain|challenge|improve|useful|takes? longest|manual work'
}.items():
    focus_rules[k] = re.compile(topic_patterns[k].pattern+'|'+phrase_pattern(terms).pattern)

specific = phrase_pattern(r'what|which|when|who|where|how (?:much|many|long|often|do|does|would)|'
                          r'would you (?:rather|prefer)|would it help|is (?:it|the concern) .+ or')
filler = phrase_pattern(r'just wanted|take a moment|completely understand|frustrating that must|'
                        r'as i (?:said|mentioned)|at the end of the day|to be perfectly honest')

def components(x,a):
    text = clean(a)
    clause = re.split(r"\b(?:but|instead|anyway|however)\b",text)[-1].strip()
    hits = {k for k,p in focus_rules.items() if affirmed(p,clause)}
    topical = int(family.get(x) in hits)
    asks = int(bool(specific.search(clause)))
    echoed = bool(x and (' '+x+' ') in (' '+text+' '))
    fluff = int(echoed or bool(filler.search(text)))
    return topical,asks,fluff

def utility(x,a,q):
    topic,asks,fluff = components(x,a)
    return (3*topic + 2*asks + q - 3*fluff)/6
