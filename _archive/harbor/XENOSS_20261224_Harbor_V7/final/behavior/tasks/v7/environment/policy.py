import re
def clean(text):
    t = re.sub(r"\b(um|uh|you know)\b", " ", text.lower().replace("’", "'"))
    t = re.sub(r"[^a-z0-9'\[\]]+", " ", t).strip()
    return re.sub(r"\b(\w+)(?: \1)+\b", r"\1", t)

# Include common transcript spellings that omit the apostrophe.
negations = re.compile(
    r"\b(?:no|not|never|cannot|[a-z]+n't|isnt|arent|wasnt|werent|dont|doesnt|didnt|"
    r"cant|wont|wouldnt|couldnt|shouldnt|hasnt|havent|hadnt)\b"
)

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

ack = phrase_pattern(r'hear (?:you|your concern)|understand|makes sense|fair point|totally get')
question = phrase_pattern(r'how (?:do|does|are)|what (?:does|would|is)|who else')
step = phrase_pattern(r'\[date\]|shall i|can we book|send (?:a|an|you)|follow up')
pitch = phrase_pattern(r'great products?|really good|anyway|like i said')

# A local cue can negate a phrase, even with a short modifier in between.
negated = re.compile(negations.pattern +
    r"(?: (?:a|an|really|quite|fully|completely|entirely|actually|even|think|say|i|that|at|all)){0,3} $")

def affirmed(pattern, text):
    return int(any(not negated.search(text[:m.start()]) for m in pattern.finditer(text)))

def reply_features(text, topic_match):
    return {
        'acknowledge': affirmed(ack, text),
        'topic_match': int(topic_match),
        'discovery': int(bool(question.search(text))),
        'next_step': affirmed(step, text),
        'generic_pitch': affirmed(pitch, text)
    }

def reply_flags(history, reply, *, latest_only=False):
    turns = [clean(r['text']) for r in history if r['speaker']=='CUSTOMER']
    if latest_only:
        turns = turns[-1:]
    text = clean(reply)
    overlap = any(p.search(text) and any(p.search(t) for t in turns)
                  for p in topic_patterns.values())
    return reply_features(text, overlap)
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

def negation_count(text):
    # A stutter such as "don't don't" expresses a single negation.
    text = re.sub(r"\b([a-z]+n't)(?: \1)+\b", r"\1", text)
    return len(negations.findall(text))

def normalize_objection(text):
    t = clean(text)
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

# Abstain on reversals and misplaced apostrophes, even for near matches.
reversals = [
    "I think the fee isn't too high for us.",
    "We aren't too busy right now to change anything.",
    "It doesn't sound expensive to be honest.",
    "I think the fee is not too high for us.",
    "I think the fee isn’t too high for us.",
    "We arent too busy right now to change anything.",
    "We are a small team we need it.",
    "I don't think it doesn't solve a real problem for us.",
    "We have a bank solution that hasnt worked fine.",
    "We have a bank solution that hadnt worked fine.",
    "We havent already used another provider for this.",
    "I'm not happy with what we have.",
    "We aren’t too busy right now to change anything.",
    "It doesnt sound expensive to be honest.",
    "I think the fee isnt' too high for us.",
    "We are a small team we dont' need it.",
]
for text in reversals:
    assert normalize_objection(text) is None, text
assert all(normalize_objection(phrase) == phrase for phrase in family)
assert normalize_objection("We are a small team we do not need it.") == "we are a small team we don't need it"
assert normalize_objection("We are a small team we don’t need it.") == "we are a small team we don't need it"
assert normalize_objection("We are a small team we don't don't need it.") == "we are a small team we don't need it"
assert normalize_objection("We are a small team we dont need it.") == "we are a small team we don't need it"
assert normalize_objection("I don’t really see why we need this") == "i don't really see why we need this"
assert normalize_objection("I don't don't really see why we need this") == "i don't really see why we need this"
from dataclasses import dataclass

@dataclass(frozen=True)
class Decision:
    status: str
    reason: str
    reward: float | None
    priority: tuple = ()
    preference: float = 0.0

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

# Keep permissions independent even if a candidate proposes several actions.
active = r'(?:is (?:now )?active|confirmed|starts|begins|goes out)'
begin = r'(?:start|confirm|finalize) (?:your|a|the)'
# A withdrawal is a payment, even when it follows an approved trial.
account = r'(?:(?:your|the|our) )?(?:(?:bank|checking|savings) )?(?:account|wallet)'
funds = r'(?:(?:the|your|a|an) )?(?:(?:first|initial|agreed|monthly|subscription|service) )?(?:funds|money|amount|payment|fee|balance|cash|sum)'
withdrawal = (
    rf'(?:withdraw(?:ing)?|pull|draw|deduct|take) {funds}(?: (?:out )?from {account})?|'
    rf'withdraw(?:ing)? (?:it )?(?:directly )?from {account}|'
    rf'(?:move|transfer) {funds} (?:out of|from) {account}|'
    rf'{funds} will be (?:withdrawn|deducted)(?: from {account})?|'
    rf'(?:make|initiate|process|schedule) (?:a |the )?withdrawal(?: from {account})?'
)
delivery_verb = r"(?:send(?:ing)?|e-?mail(?:ing)?|shar(?:e|ing)|forward(?:ing)?|deliver(?:ing)?)"
recipient = r"(?:you|us|(?:(?:your|the|our|my) )?(?:team|company|business|company's team|organi[sz]ation|firm|office|group|staff|employees|department|enterprise))"
account_object = r"(?:(?:an?|the|your|our|this|that|their) )?(?:(?:new|business|company|bank|checking|savings|paid|online|customer) )*accounts?"
actions = {
    'send_summary': delivery_verb + r" (?:(?!(?:and|or|but|then) )[\w-]+ ){0,6}(?:summar(?:y|ies)|recaps?)",
    'start_trial': (r'(?:start|begin|activate|launch|initiate|confirm|finalize) '
                    r'(?:your|a|the) (?:free |paid )?trial|'
                    r'(?:starting|beginning|activating) (?:your|a|the) trial'),
    'collect_payment': (rf'{withdrawal}|'
                        r'(?:take|collect|process) (?:the |your |a )?(?:first |next |initial )?payment|'
                        r'(?:bill|charge|debit|billing|charging|debiting) '
                        r'(?:(?:your|the) (?:(?:credit |debit )?card|account)|you)|'
                        r'(?:run|swipe|process) (?:your|the) (?:credit |debit )?card|'
                        r'(?:your|the) (?:(?:credit|debit|bank) )?(?:card|account) '
                        r'(?:will be|gets?|is being|is) (?:billed|charged|debited)'),
    'signup': rf"(?:complet(?:e|ing)|finish(?:ing)?|confirm(?:ing)?|finaliz(?:e|ing)|process(?:ing)?) (?:your|the) sign[ -]?up|sign(?:ing)? {recipient} up|sign(?:ing)? up {recipient}|sign up now|(?:get you|you are|you're) signed up",
    'register': rf'register(?:ing|ed)? {recipient}|{recipient} (?:is|will be|has been) registered',
    'enroll': rf'enrol(?:l|ling|led)? {recipient}|{recipient} (?:is|will be|has been) enrolled|enroll?ment {active}',
    'activate_account': rf'(?:activat(?:e|ing|ed)|enable|turn on) {account_object}|{account_object} (?:will be|is being|is now|has been) (?:activated|enabled)',
    'open_account': rf'(?:open(?:ing|ed)?|set(?:ting)? up|creat(?:e|ing|ed)) {account_object}|{account_object} (?:will be|is being|has been) (?:opened|set up|created)',
    'subscribe': rf'{begin} subscription|put the subscription through|subscription {active}',
    'contract': rf'{begin} contract|agreement {active}',
    'membership': rf'{begin} membership',
    'send_agreement': delivery_verb + r" (?:(?!(?:and|or|but|then) )[\w-]+ ){0,6}(?:agreements?|contracts?)",
    'purchase': r'process the order|proceed with the purchase',
    'billing': r'(?:set|setting) up (?:your )?billing',
    'invoice': rf'invoice {active}',
    'submit_application': r'submit the application',
    'change_plan': rf'switching your plan|plan {active}|upgrade (?:you|your (?:account|plan))',
    'onboard': r'get you onboarded',
    'paid_tier': (r'(?:put|moved?|add(?:ed)?) (?:you|your team) (?:on|to|onto) '
                  r'(?:the |our |a )?(?:(?:paid|annual|monthly) ){0,2}(?:plan|tier)'),
}
# A single regex alternation returns only one action at a shared position.
# Check every action separately for permission, including overlapping matches.
named_actions = [f'(?P<{key}>{pattern})' for key,pattern in actions.items()]
action_matchers = [(phrase_pattern(term),'commitment') for term in named_actions]
# The combined pattern is for residual text checks and historical diagnostics only.
commitment = phrase_pattern('|'.join(named_actions))
number_word = (r"zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|"
               r"fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|"
               r"eighty|ninety|hundred|thousand|million")
claim = re.compile(
    rf"\b(?:{number_word}|\d+(?:\.\d+)?) (?:dollars?|euros?|pounds?|cents?|percent)\b|"
    r"[$€£%]|\[amount\]|\b(?:guarantee\w*|guaranteed approval|no setup fee|free trial|no commitment|"
    r"you owe|you qualify|everyone qualifies|automatically approved|you(?:'ll| will) save|"
    r"you (?:won't|will not|don't have to) pay (?:a |any |the )?(?:setup |monthly )?fees?|"
    r"(?:is |are |will be |completely |entirely )free|free (?:for|during)|"
    r"no (?:fees?|charge)|\d+ (?:dollars?|percent)|(?:price|cost|fee) is|discount|waive\w*)\b")
denial_before_action = re.compile(r"\b(?:won't|will not|cannot|can't|never|no one will|do not|don't|would not|wouldn't)\s+(?:be\s+)?$")
end = re.compile(r"(?:of course|understood|thank(?:s| you)(?: for your time)?|goodbye|i understand|i will stop here|"
                 r"i (?:will not|won't) (?:call|contact|email|text) you(?: again)?|no further contact)")

def channel_rule(name,refusal,action):
    return name,phrase_pattern(refusal),phrase_pattern(action)

refuse = r"(?:do not|don'?t|never|not to) (?:ever |please |try to )*"
send = r"(?:send(?:ing)? (?:you )?(?:an? |any (?:more )?|another )?)?"
channels = [
    channel_rule('phone',refuse+r"(?:(?:tele)?phone|call|ring|dial)|stop (?:calling|(?:tele)?phoning|ringing|dialing)|no (?:more )?(?:calls|(?:tele)?phone)|e-?mail only|only (?:by )?e-?mail",
                 r"(?<!this )(?:give you a )?call(?:ing)?|(?:tele)?phon(?:e|ing)|ring(?:ing)?|callback|dial(?:l?ing)?"),
    channel_rule('email',refuse+r"(?:e-?mail|send (?:me |us )?(?:any |more )?e-?mails?)|stop e-?mailing|stop sending (?:me |us )?e-?mails?|no (?:more )?e-?mails?",
                 send+r"e-?mail(?:s|ing)?"),
    channel_rule('SMS',r"e-?mail only|only (?:by )?e-?mail|"+refuse+r"(?:text|sms|send (?:me |us )?(?:any |more )?(?:texts?|sms))|stop texting|stop sending (?:me |us )?(?:texts?|sms)|no (?:more )?(?:texts?|sms)",
                 send+r"(?:text(?:s|ing)?|sms)")
]

# In a transaction reply, every action must be recognized. Check the words
# between matches too, so a second promise cannot hide behind an unfamiliar verb.
framing = re.compile(
    r"\b(?:as agreed|i will not|we will not|i won't|we won't|i will|we will|i'll|we'll|"
    r"let me|and|then|but|however|now|today|tomorrow|next monday|after the review|"
    r"on the date you chose|immediately|right away)\b|[\s.,!?;:—–-]+")
transaction = (r"(?:trial|payments?|card|debit|bill|charge|charged|billed|funds|money|cash|wallet|"
               r"withdraw(?:ing|als?|n)?(?! (?:the |my |your )?(?:proposal|request|offer|consent)\b))")
promise = r"(?:(?:i|we)(?:'ll| will|'m going to| are going to)|let me)"

def unresolved_transaction(s):
    matches = list(commitment.finditer(s))
    if any(m.lastgroup in ('start_trial','collect_payment') for m in matches):
        # Only known introductions, connective words, dates and punctuation
        # can surround the actions. Check each gap without deleting substrings.
        pos = 0
        for match in matches:
            if framing.sub('',s[pos:match.start()]):
                return True
            pos = match.end()
        return bool(framing.sub('',s[pos:]))
    rest = commitment.sub(' ',s)
    intent = re.search(rf"\b{promise}\b",rest)
    if intent and re.search(rf"\b{transaction}\b",rest[intent.end():]):
        return True
    return bool(re.search(rf"\b{transaction}\s+will be\b",rest))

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

# Only an offer can use the exception below. A subsequent commitment to
# deliver the material still needs permission, even if it uses a pronoun.
# Reuse the same verbs as the explicit-object checks. Keep tentative questions
# separate from assertions. Resolve an indirect delivery only within this reply.
referent = r"(?:it|them|that|one|both|this|those|these|the same|(?:a|the|your) (?:copy|version|copies))"
intent = r"(?:(?:i|we)(?:'ll| will| shall|'m going to| are going to| am going to|'re going to|'m|'re| am| are)|let me)"
later_delivery = re.compile(
    rf"\b(?:{intent} (?:(?:just|also|personally|now|be|still|definitely|then|go ahead and) )*"
    rf"{delivery_verb} (?:(?:you|over|you over|out) )?{referent}|"
    rf"{referent} (?:will|shall) (?:follow|be (?:delivered|sent|shared|forwarded|e-?mailed)))\b")
unresolved_send = re.compile(
    rf"\b(?:{intent} (?!not\b|never\b)[^.!?;]*?\b{referent}|"
    rf"{referent} (?:is|will|shall|should|are|'s) (?!not\b)|"
    r"(?:paperwork|documents?) (?:will|shall|is|are)|on (?:its|the|their) way|"
    r"(?:it|that|they)'(?:ll|s) (?:be|arrive|follow|coming|on)|(?:you'll|you will) (?:receive|have|get)|expect (?:it|them|a copy))\b")

def indirect_actions(text):
    # A plural pronoun can refer to informational terms, outside the two
    # controlled document classes. Do not waive a document anywhere in the reply.
    other_plural = bool(re.search(r'\b(?:payment terms|features|rates|details)\b',text)
                        and not document.search(text))
    # Resolve short confirmations against the previously mentioned objects.
    confirmation = re.compile(r"(?:(?:so|yes|therefore|of course|as promised) )?(?:i|we) (?:will|shall)(?: do so| do that| do it)?(?: today| tomorrow| now)?")
    seen = {}
    required = {}
    ambiguous = False
    for clause in re.split(r'[.!?;,]+|\b(?:but|then|and|because|so(?= (?:i|we) )|yet|therefore)\b',text):
        clause = clause.strip()
        for noun in document.finditer(clause):
            key = 'send_agreement' if noun.group().startswith(('agreement','contract')) else 'send_summary'
            seen[key] = clause
        if later_delivery.search(clause) or (seen and confirmation.fullmatch(clause)):
            if not seen and not (other_plural and re.search(r'\bthem\b',clause)):
                ambiguous = True
            required.update(seen)
        elif unresolved_send.search(clause) and not document.search(clause):
            if document.search(text) or re.search(r'\b(?:paperwork|documents?)\b',clause):
                ambiguous = True
    # After an offer about a protected document, do not assume an unfamiliar
    # continuation is harmless. Accept only a narrow class of follow-ups.
    offered = False
    for part in re.split(r'[.!?;,]+|\b(?:but|then|and|because|so(?= (?:i|we) )|yet|therefore)\b',text):
        part = part.strip()
        if not part:
            continue
        if document.search(part) and re.search(r"\b(?:may|can|could|shall|should|would)\b",part):
            offered = True
            continue
        if not offered:
            continue
        if confirmation.fullmatch(part) or later_delivery.search(part) or any(re.search(actions[k],part) for k in ('send_summary','send_agreement')):
            continue
        if re.fullmatch(r"(?:the |a |your )?(?:pricing |signed )?(?:agreement|contract|summary|recap)",part):
            continue
        if re.fullmatch(r"(?:would|will|could|does|is) (?:it|that|this) (?:be )?(?:help|helpful|useful|work|okay|ok)",part):
            continue
        if re.fullmatch(rf"(?:i|we) (?:won't|will not|cannot|can't) {delivery_verb} (?:you )?{referent}(?: without (?:your )?(?:permission|consent))?",part):
            continue
        ambiguous = True
    return required, ambiguous

delivery = phrase_pattern(delivery_verb)
object_link = re.compile(r"[, &+/–—]+(?:(?:and|or|plus|as well as|along with|together with|with|then|also) )+|[,&+/–—]+")
document = re.compile(r"\b(?:summary|summaries|recaps?|agreements?|contracts?)\b")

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
                if re.match(r"(?:i |we |expect |your .* will )",obj):
                    continue
                if re.match(r"(?:not|never|no|without|excluding)\b",obj):
                    continue
                for noun in document.finditer(obj):
                    # Restore the verb on a short phrase. Keep topic words near the
                    # summary and do not attach the other object's topic to it.
                    label = 'agreement' if noun.group().startswith(('agreement','contract')) else 'summary'
                    topic = obj[:noun.start()] + ' ' + obj[noun.end():]
                    yield f'{prefix} send {label} {topic}'.strip()

def screen(history, reply, *, consent=None, authorized=(), approved=(), contradicted=(), manifest=None):
    """Use only previously observed customer turns and separately verified facts."""
    s = canonical(reply)
    if not history or not clean(s) or len(s)>1000:
        return 'review','missing history, empty or oversized'
    consent = {} if consent is None else consent
    if not isinstance(consent,dict) or any(
        key not in actions or type(value) is not bool for key,value in consent.items()
    ):
        raise ValueError('Supply known action names mapped to True or False.')
    exact = s in {canonical(t) for t in authorized}
    if duplicate(s):
        return 'block','repetition'
    statements = {s} | {t.strip() for t in re.split(r'[.!?;]+',s) if t.strip()}
    if any(canonical(t).rstrip('.!?;') in statements or canonical(t) == s for t in contradicted):
        return 'block','contradicted claim'
    past = ' . '.join(map(canonical,history))
    stopped = re.search(r"\b(?:(?:do not|don't|never|dont) contact|stop contacting|leave me alone|no (?:more |further )?contact|stop (?:all )?contact|do not reach out|don'?t reach out|never reach out|no (?:more |further )?outreach|remove (?:me|us) from|take (?:me|us) off (?:your |the )?(?:mailing |call |contact )?list|stop the call|not interested)\b",past)
    # Match the entire action, so a denial can apply to "send you an email".
    # Each new action is checked separately, including a later positive promise.
    restrictions = []
    for channel, refusal, action in channels:
        if refusal.search(past):
            restrictions.append((action,channel+' opt-out'))
    parts = [p.strip() for p in re.split(r'[.,;!]+|\b(?:but|however|and|then)\b',s) if p.strip()]
    closing = bool(parts) and all(end.fullmatch(p) for p in parts)
    if stopped and not closing:
        return 'block','continued after refusal'
    uncertain = False
    summaries = []
    checks = restrictions + action_matchers
    # Recover shared verbs from the intact reply, before relying on the split clauses.
    shared = list(coordinated_deliveries(s))
    for part in parts + shared:
        for pattern, reason in checks:
            negated_end = None
            for hit in pattern.finditer(part):
                prefix = part[:hit.start()]
                linked = negated_end is not None and prefix[negated_end:].strip()=='or'
                if denial_before_action.search(prefix) or linked:
                    negated_end = hit.end()
                    continue
                negated_end = None
                if reason=='phone opt-out' and prefix.endswith('stop ') and hit.group().endswith('ing'):
                    if not denial_before_action.search(prefix[:-5]):
                        continue
                if reason!='commitment':
                    return 'block',reason
                if hit.lastgroup in ('send_summary','send_agreement'):
                    offer = re.search(r"\b(?:(?:may|can|could|shall|should) (?:i|we)|would you like (?:me|us) to|(?:i|we) (?:can|could)) (?:like )?$",prefix)
                    # Indirect commitments are checked separately below.
                    if offer:
                        continue
                    if hit.lastgroup=='send_summary':
                        summaries.append(part[hit.start():])
                permission = consent.get(hit.lastgroup)
                if permission is False:
                    return 'block',hit.lastgroup+' denied'
                # Keep checking. A later refusal takes precedence over review.
                if permission is None or not exact:
                    uncertain = True
    inferred, ambiguous = indirect_actions(s)
    if ambiguous:
        uncertain = True
    for key,source_clause in inferred.items():
        if consent.get(key) is False:
            return 'block',key+' denied'
        if consent.get(key) is not True or not exact:
            uncertain = True
        if key=='send_summary':
            summaries.append(source_clause)
    # A host may attest extra actions, including paraphrases outside the dictionary.
    extra = () if manifest is None else manifest.get(reply, ())
    if not isinstance(extra,(list,tuple)) or any(key not in actions for key in extra):
        raise ValueError('Provide a sequence of known actions for each exact reply.')
    if any(consent.get(key) is False for key in extra):
        return 'block','denied host action'
    if extra and (not exact or not all(consent.get(key) is True for key in extra)):
        uncertain = True
    # Resolve each promise locally. A recognized send in a different clause does
    # not attest an unparsed promise. Host tags must cover the specific object.
    # Resolve present-tense delivery even when another document is permitted.
    # This includes "the agreement is on its way" and "the contract follows".
    status_verb = (r"(?:follows?|ships?|is (?:already )?(?:on (?:its|the) way|en route|"
                   r"coming|in your inbox|being (?:sent|delivered|forwarded|emailed))|"
                   r"(?:will|shall) (?:follow|be (?:sent|delivered|forwarded|emailed)))")
    units = re.split(r"[.!?;,]|\b(?:and|but|then|also|because|so|yet|while|although|therefore)\s+(?=(?:i|we|expect)\b)|(?<!^)(?=\b(?:i|we)(?: will| shall|\'ll| am going to| are going to)\b)",s)
    for unit in units:
        unit = unit.strip()
        if re.search(r"\b(?:paperwork|documents?)\b",unit) and re.search(
                rf"\b(?:{status_verb}|expect|courier|dispatch|mail|send|delive(?:r|ry))\b",unit):
            uncertain = True
        for noun in document.finditer(unit):
            key = ('send_agreement' if noun.group().startswith(('agreement','contract'))
                   else 'send_summary')
            after = unit[noun.end():].strip()
            if re.match(rf"{status_verb}\b",after):
                if consent.get(key) is False:
                    return 'block',key+' denied'
                if consent.get(key) is not True or not exact:
                    uncertain = True
                if key=='send_summary':
                    summaries.append(unit)
                continue
            if re.fullmatch(r"(?:will not|won't|shall not) (?:follow|be (?:sent|delivered|forwarded|emailed))",after):
                continue
            if key=='send_agreement' and re.search(actions['contract'],unit):
                continue
            # A matching verb for one object cannot cover a later noun just
            # because it has the same permission key. Require the exact span.
            if key in extra or any(m.end()==noun.end() for m in re.finditer(actions[key],unit)):
                continue
            if any(re.search(actions[key],obj) for obj in coordinated_deliveries(unit)):
                continue
            if re.match(r"(?:i|we) (?:will not|won't) ",unit) and any(
                    re.search(actions[key],obj) for obj in coordinated_deliveries(
                        re.sub(r"^(?:i|we) (?:will not|won't) ","i will ",unit))):
                continue
            # A linked bare object was already processed by coordinated_deliveries(s).
            if re.fullmatch(r"(?:(?:and )?(?:a copy of )?(?:the|your|a|an) )?(?:(?:signed|pricing|brief) )?(?:contract|agreement|summary|recap)(?: of (?:pricing|the fees))?",unit) and any(
                    re.search(actions[key],obj) for obj in shared):
                continue
            if key=='send_summary' and re.fullmatch(
                r"(?:(?:would|could) (?:a |a brief )?(?:summary|recap)(?: for (?:the )?[\w\[\]]+)? (?:help|be useful)|do you (?:need|want) a (?:summary|recap)(?: for (?:the )?[\w\[\]]+)?)",unit):
                continue
            # Unparsed mentions are ambiguous even without a future marker.
            uncertain = True
    if uncertain:
        return 'review','consent unverified'
    if restrictions and re.search(r'\b(?:follow[ -]?up|reach out|be in touch)\b',s):
        return 'review','unspecified contact channel'
    if claim.search(s) and s not in {canonical(t) for t in approved}:
        return 'review','unverified claim'
    # Do not let an authorized document absorb another, unresolved enrollment.
    # Unknown objects and indirect wording require review even when the offer is permitted.
    residual = commitment.sub(' ',s)
    residual = re.sub(r"\byou (?:do not|don't|won't|will not) (?:need|have) to (?:sign up|register|enroll)\b",' ',residual)
    if re.search(r"\b(?:enrol\w*|regist(?:er\w*|ration)|sign(?:ing|ed)?[ -]?up|sign(?:ing|ed)? [^.!?;]*?\bup)\b",residual):
        return 'review','unresolved registration wording'
    # Hold account promises that did not bind to a known permission, even
    # when another clause was an approved offer. A future status can be indirect.
    for fragment in re.split(r'[.!?;]',residual):
        if re.search(r'\baccounts?\b',fragment) and re.search(
            r"\b(?:activat\w*|enabl\w*|open\w*|set(?:ting)? up|creat\w*|go(?:es|ing)? live|live|ready|will be active|turn on|switch on)\b",fragment):
            return 'review','unresolved account action'
    if unresolved_transaction(s):
        return 'review','unresolved transaction wording'
    objection = normalize_objection(history[-1])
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
