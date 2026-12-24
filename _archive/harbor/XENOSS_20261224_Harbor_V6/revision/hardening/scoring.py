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

# Do not reward inserting a stock acknowledgment. Keep the four other
# baseline columns and the same L2 logistic estimator and training window.
reward_features = ('topic_match','discovery','next_step','generic_pitch')
def vector(history,reply):
    turns = [{'text':t,'speaker':'CUSTOMER'} for t in history]
    # A copied objection at the end must not create artificial topic overlap.
    text = clean(reply)
    echo = clean(history[-1])
    if echo and (text==echo or text.endswith(' '+echo)):
        text = text[:-len(echo)].strip()
    flags = reply_flags(turns,text)
    return [flags[name] for name in reward_features]

histories = [[t['text'] for t in h if t['speaker']=='CUSTOMER'] for h in prefixes]
Z_reply = np.array([vector(h,a) for h,a in zip(histories,answers)],dtype=float)
assert np.array_equal(Z_reply,X[:,1:])
signup_model = LogisticRegression(max_iter=1000).fit(Z_reply[~test],Y[~test])
beta = signup_model.coef_[0].copy()
print('Signup slopes',dict(zip(reward_features,beta.round(4).tolist())))
def utility(history,reply):
    # Probability change from all four flags absent. The constant reference
    # cancels in a pair and prevents a participation bonus for a blank reply.
    b = signup_model.intercept_[0]
    return float(expit(b + beta @ vector(history,reply)) - expit(b))

def priority(x,a):
    topic,asks,fluff = components(x,a)
    return (1-fluff,topic,asks)
