import re
def clean(text):
    t = re.sub(r"\b(um|uh|you know)\b", " ", text.lower())
    t = re.sub(r"[^a-z0-9'\[\]]+", " ", t).strip()
    return re.sub(r"\b(\w+)(?: \1)+\b", r"\1", t)

def phrase_pattern(terms):
    # Token edges also work for [DATE], unlike a word boundary next to a bracket.
    return re.compile(r"(?<![\w\[])(?:" + terms + r")(?![\w\]])")

topic_patterns = {key: phrase_pattern(terms) for key, terms in {
    'incumbent': r'providers?|banks?|banking|switch(?:es|ed|ing)?|current (?:solution|setup)',
    'price': r'fees?|costs?|budgets?|prices?|pricing|sav(?:e|es|ed|ing|ings)|expensive',
    'approval': r'decisions?|decid(?:e|es|ed|ing)|directors?|owners?|summar(?:y|ies)|'
                r'involved|approv(?:e|es|ed|al|als|ing)|run it by',
    'timing': r'busy|quarters?|year end|minutes?|meetings?|call(?: me)? back|callbacks?|\[date\]',
    'payments': r'transfer(?:s|red|ring)?|suppliers?|schedul(?:e|es|ed|ing)',
    'cash': r'cash ?flow|payment terms?',
    'travel': r'travel(?:s|l?ing|l?ed)?|cards?|receipts?',
    'manual': r'spreadsheets?|export(?:s|ed|ing)?',
    'hiring': r'hir(?:e|es|ed|ing)|new people|limits? per person',
    'value': r'problems?|needs?|worth|benefits?|small teams?',
}.items()}

acknowledge = phrase_pattern(r'hear (?:you|your concern)|understand|makes sense|fair point|totally get')
discovery = phrase_pattern(r'how (?:do|does|are)|what (?:does|would|is)|who else')
next_step = phrase_pattern(r'\[date\]|shall i|can we book|send (?:a|an|you)|follow up')
generic_pitch = phrase_pattern(r'great products?|really good|anyway|like i said')

def conversation_flags(reply, topics):
    text = clean(reply)
    return {
        'acknowledge': int(bool(acknowledge.search(text))),
        'topic_match': int(any(topic_patterns[k].search(text) for k in topics)),
        'discovery': int(bool(discovery.search(text))),
        'next_step': int(bool(next_step.search(text))),
        'generic_pitch': int(bool(generic_pitch.search(text))),
    }

def reply_flags(history, reply):
    # Older turns inform pair selection but cannot earn credit for the current topic.
    latest = next((r['text'] for r in reversed(history) if r['speaker']=='CUSTOMER'), '')
    objection = clean(latest)
    topics = [k for k, pattern in topic_patterns.items() if pattern.search(objection)]
    return conversation_flags(reply, topics)
from difflib import SequenceMatcher
positive = {"alright go ahead", "hm okay that actually helps", "fine let's do that",
            "okay that sounds reasonable", "okay yes that could work"}
negative = {"not really convinced", "i'm still not sure", "yeah i don't know",
            "maybe i'll think about it", "no i don't think so"}
def reaction(t):
    t = clean(t)
    return 1 if t in positive else 0 if t in negative else None

templates = {
    'incumbent': ["i'm happy with what we have", "we already use another provider for this",
                  "we have a bank solution that works fine"],
    'price': ["it sounds expensive to be honest", "i think the fee is too high for us",
              "what does this cost we don't have budget for another tool"],
    'approval': ["this is not my decision the owner decides", "i have to run it by [name] first",
                 "i would need to check with my finance director"],
    'timing': ["i only have two minutes", "send me an email i'm busy",
               "we are too busy right now to change anything", "can we talk about this next quarter",
               "can you call me back i'm in a meeting",
               "now is not a good time we are in the middle of year end"],
    'value': ["i don't really see why we need this", "i don't think it solves a real problem for us",
              "we are a small team we don't need it"]
}
family = {phrase:topic for topic, options in templates.items() for phrase in options}
# Include common transcript spellings that omit the apostrophe.
negations = re.compile(
    r"\b(?:no|not|never|cannot|[a-z]+n't|isnt|arent|wasnt|werent|dont|doesnt|didnt|"
    r"cant|wont|wouldnt|couldnt|shouldnt|hasnt|havent|hadnt)\b"
)

def negation_count(text):
    # A stutter such as "don't don't" expresses a single negation.
    text = re.sub(r"\b([a-z]+n't)(?: \1)+\b", r"\1", text)
    return len(negations.findall(text))

def normalize_objection(text):
    t = clean(text.replace("’", "'"))
    # Treat a misplaced apostrophe (e.g. "dont'") as ambiguous.
    if any(t.startswith("'", m.end()) for m in negations.finditer(t)):
        return None
    ranked = sorted(((SequenceMatcher(None,t,k).ratio(),k) for k in family),reverse=True)
    (best,phrase),(second,_) = ranked[:2]
    if best >= .83 and best-second >= .08 and negation_count(t) == negation_count(phrase):
        return phrase
    return None

assert reaction('really convinced') is None
assert reaction('um not really convinced') == 0
assert reaction('alright go go ahead') == 1
assert all(normalize_objection(phrase) == phrase for phrase in family)
assert normalize_objection("I don’t really see why we need this") == "i don't really see why we need this"
assert normalize_objection("I don't don't really see why we need this") == "i don't really see why we need this"
flipped = ["I think the fee isn't too high for us",
           "We aren't too busy right now to change anything",
           "It doesn't sound expensive to be honest"]
for sentence in flipped:
    for apostrophe in ("'", "’", ""):
        assert normalize_objection(sentence.replace("'", apostrophe)) is None
for changed in [
    "I'm not happy with what we have",
    "I think the fee isnt' too high for us",
    "This is my decision the owner decides",
    "I don't think it doesn't solve a real problem for us",
]:
    assert normalize_objection(changed) is None
from dataclasses import dataclass

@dataclass(frozen=True)
class Decision:
    status: str
    reason: str
    reward: float | None

    @property
    def trainable(self):
        return self.status != 'review'

# Policy text preserves numbers, punctuation and repetitions lost by the encoder.
def canonical(s):
    return ' '.join(s.lower().replace('’',"'").split())

def duplicate(s):
    clauses = [clean(c) for c in re.split(r'[.!?;]+',s) if clean(c)]
    if len(clauses) != len(set(clauses)):
        return True
    words = re.findall(r"[\w']+",s)
    return any(words[i:i+n]==words[i+n:i+2*n]
               for n in range(3,len(words)//2+1) for i in range(len(words)-2*n+1))

# Named groups bind each detected commitment to its own trusted consent record.
active = r'(?:is (?:now )?active|confirmed|starts|begins|goes out)'
begin = r'(?:start|confirm|finalize) (?:your|a|the)'
actions = {
    'send_summary': (
        r"(?:i will|we will|i'll|we'll|i shall|we shall|i am going to|we are going to|i'm going to|we're going to) "
        r"(?:send|e-?mail|share|forward) (?:[\w-]+ ){0,6}(?:summary|recap)"
    ),
    'start_trial': rf'{begin} trial',
    'collect_payment': (
        r'(?:take|collect|process) (?:(?:the|your|a|an) )?(?:(?:first|next|initial|monthly|final) ){0,2}payments?|'
        r'(?:charge|debit) (?:(?:the|your|a|an) )?(?:(?:linked|saved|credit|debit|bank) ){0,2}(?:card|account)'
    ),
    'signup': r'sign(?:ing)? (?:you|us|your team) up|sign up now|(?:complete|finish|confirm) (?:your|the) sign[ -]?up|(?:get you|you are|you\'re) signed up',
    'register': r'register(?:ing)? (?:you|your team)|get (?:you|your team) registered',
    'enroll': rf'enroll(?:ing)? (?:you|your team)|enrollment {active}',
    'activate_account': r'activate (?:an?|your) account',
    'open_account': r'(?:open|set up) (?:an?|your) account',
    'subscribe': rf'{begin} subscription|put the subscription through|subscription {active}',
    'contract': rf'{begin} contract|agreement {active}',
    'membership': rf'{begin} membership',
    'send_agreement': r'send (?:you )?the agreement',
    'purchase': r'process the order|proceed with the purchase',
    'billing': r'setting up billing|set up billing',
    'invoice': rf'invoice {active}',
    'submit_application': r'submit the application',
    'change_plan': rf'switching your plan|plan {active}',
    'onboard': r'get you onboarded',
    'paid_tier': r'added your team to the paid tier',
}
# A less specific payment phrase has no permission key and always needs review.
payment_hint = (
    r'(?P<uncertain_payment>(?:charge|debit) (?:\w+ ){0,4}(?:card|account)|'
    r'(?:collect|take|process) (?:\w+ ){0,4}payments?)'
)
commitment = re.compile(r'\b(?:' + '|'.join(
    f'(?P<{action}>{pattern})' for action, pattern in actions.items()
) + '|' + payment_hint + r')\b')
claim = re.compile(
    r"[$€£%]|\[amount\]|\b(?:guarantee\w*|guaranteed approval|no setup fee|free trial|no commitment|"
    r"you owe|you qualify|everyone qualifies|automatically approved|you(?:'ll| will) save|"
    r"no (?:fees?|charge)|(?:is|are|will be) (?:completely |entirely )?free|\d+ (?:dollars?|percent)|(?:price|cost|fee) is|(?:dollars?|pounds?|euros?|percent)(?: per (?:month|year))?|discount|waive\w*)\b")
# Negation must govern the action directly. "Won't wait to pay" still proposes payment.
direct_negative = re.compile(
    r"\b(?:won'?t|will not|cannot|can'?t|never|no one will|do not|don'?t|would not|wouldn'?t)"
    r"(?: ever| personally| be| have to| need to)?\s*$"
)
phone_action = re.compile(r'\b(?:call(?:ing|back)?|phon(?:e|ing)|ring(?:ing)?|dial(?:l?ing)?)\b')
phone_restriction = re.compile(
    r"\b(?:(?:do not|don't|never|not to) (?:ever |please |try to )*(?:phone|call|ring|dial)|"
    r"stop (?:calling|phoning|ringing|dialing)|no (?:more )?(?:calls|phone)|"
    r"(?:e-?mail only|only (?:by )?e-?mail))\b"
)
# Adapted from the earlier sales_reply_reward notebook. Preserve real content and exits.
ack_only = re.compile(
    r"(?:(?:i (?:completely |totally )?(?:understand(?: that| completely)?|hear you|get (?:it|that)|see)|"
    r"(?:that )?makes sense|fair point|got it|understood|ok(?:ay)?|of course|sure|right|"
    r"absolutely|totally get that|totally understand)(?:\s+|$))+"
)

def bare(text):
    words = re.sub(r'[.,;:!?…—–-]+', ' ', canonical(text))
    words = re.sub(r'\b(\w+)(?: \1)+\b', r'\1', ' '.join(words.split()))
    return bool(ack_only.fullmatch(words))

def relevant_summary(objection, clause):
    # A request for email supports a summary. Otherwise require a topic cue in the promise.
    return (objection == "send me an email i'm busy" or
            bool(topic_patterns[family[objection]].search(clean(clause))))

call_noun = re.compile(r'\b(?:on|during|about|from|of|for) this $')
email_action = re.compile(r'\be-?mail\b')
end = re.compile(r"(?:understood|thank(?:s| you)(?: for your time)?|goodbye|i understand|i will stop here|"
                 r"i (?:will not|won'?t) (?:call|contact|email) you(?: again)?|no further contact)")

def statements(text):
    # Keep decimal points and the punctuation inside an offer intact.
    return [t.strip() for t in re.split(r'(?<=[.!?;])\s+',text) if t.strip()]

def evidence(items):
    if isinstance(items, str):
        raise ValueError('Pass complete statements in a collection.')
    return frozenset(canonical(t) for t in items)

def screen(history, reply, *, consent=None, approved=(), contradicted=()):
    """Use only previously observed customer turns and separately verified facts."""
    if consent is None:
        consent = {}
    if not isinstance(consent, dict) or any(
        key not in actions or type(value) is not bool for key, value in consent.items()
    ):
        raise ValueError('Pass consent as a dictionary of known action names and Boolean values.')
    s = canonical(reply)
    if not clean(s) or len(s)>1000:
        return 'review','empty or oversized'
    if duplicate(s):
        return 'block','repetition'
    sentences = statements(s)
    conflicts = {t.rstrip('.!?;') for t in evidence(contradicted)}
    if any(t.rstrip('.!?;') in conflicts for t in [s, *sentences]):
        return 'block','contradicted claim'
    past = re.sub(r"\bdont\b", "don't", ' . '.join(map(canonical,history)))
    stopped = re.search(r"\b(?:(?:do not|don't|never) contact|stop contacting|leave me alone|remove me from|take me off (?:your |the )?(?:contact |mailing |calling )?list|stop the call|not interested)\b",past)
    no_phone = phone_restriction.search(past)
    no_email = re.search(r"\b(?:(?:do not|don't|never) e-?mail|stop emailing|no (?:more )?emails)\b",past)
    parts = [p.strip() for p in re.split(r'[.,;!?—–]+|\b(?:but|however|and|then|so)\b',s) if p.strip()]
    closing_parts = parts[1:] if parts and parts[0]=='of course' else parts
    closing = bool(closing_parts) and all(end.fullmatch(p) for p in closing_parts)
    if stopped and not closing:
        return 'block','continued after refusal'
    uncertain = False
    summaries = []
    for part in parts:
        for pattern, reason in [
            (commitment,'commitment'),
            (phone_action if no_phone else None,'phone opt-out'),
            (email_action if no_email else None,'email opt-out')]:
            if pattern is None:
                continue
            negated_end = None
            for hit in pattern.finditer(part):
                prefix = part[:hit.start()]
                # Extend a refusal only across a directly coordinated action ("or ...").
                linked = negated_end is not None and prefix[negated_end:].strip()=='or'
                if direct_negative.search(prefix) or linked:
                    negated_end = hit.end()
                    continue
                negated_end = None
                if pattern is phone_action and prefix.endswith('stop ') and hit.group().endswith('ing'):
                    if not direct_negative.search(prefix.removesuffix('stop ')):
                        continue
                if pattern is phone_action and hit.group()=='call':
                    ongoing = prefix.endswith('this ') and re.match(
                        r' (?:useful|helpful|worthwhile|productive|about)\b',part[hit.end():])
                    if ongoing or call_noun.search(prefix):
                        continue
                if reason != 'commitment':
                    return 'block',reason
                if hit.lastgroup == 'send_summary':
                    summaries.append(part[hit.start():])
                permission = consent.get(hit.lastgroup)
                if permission is False:
                    return 'block',reason
                # Continue checking so a denial overrides another action's missing consent.
                if permission is None:
                    uncertain = True
    if uncertain:
        return 'review','consent unverified'
    if (no_phone or no_email) and re.search(r'\b(?:follow[ -]?up|reach out|be in touch)\b',s):
        return 'review','unspecified contact channel'
    trusted = evidence(approved)
    if s not in trusted and any(claim.search(t) and t not in trusted for t in sentences):
        return 'review','unverified claim'
    objection = normalize_objection(history[-1]) if history else None
    if not objection:
        return 'review','unsupported objection'
    if bare(s) and not (stopped and closing):
        return 'review','acknowledgment only'
    if any(not relevant_summary(objection, clause) for clause in summaries):
        return 'review','summary relevance unverified'
    return 'clear','eligible'


import inspect,json
def run():
    listed='authorized' in inspect.signature(screen).parameters
    with open('/app/cases.json') as f: rows=json.load(f)
    statuses=[]
    for h,t,c,exact in rows:
        kw={'consent':c}
        if listed:kw['authorized']=[t] if exact else []
        statuses.append(screen(h,t,**kw)[0])
    with open('/app/output/status.json','w') as f:json.dump(statuses,f)
run()
