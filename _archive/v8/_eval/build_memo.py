"""Rebuild the archived two-page memo with ReportLab."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase.pdfmetrics import stringWidth
c=Canvas(str(Path(__file__).resolve().parents[1] / "submission" / "Sales_Reply_Reward.pdf"),pagesize=(612,792),invariant=True)
c.setTitle("Which reply should the agent try next?")
ink='#152C39'
muted='#415866'
teal='#006759'
paper='#E7F4EE'
def text(y,s,size=10,bold=False,x=46,color=ink,font=None):
    f=font or ('Helvetica-Bold' if bold else 'Helvetica')
    assert x+stringWidth(s,f,size)<=570,(y,s)
    c.setFont(f,size)
    c.setFillColor(HexColor(color))
    c.drawString(x,792-y,s)
def box(y,h,color=paper):
    c.setFillColor(HexColor(color))
    c.rect(46,792-y-h,520,h,fill=1,stroke=0)
def para(y,s,bottom,x=46,width=518,size=10.4):
    p=Paragraph(s,ParagraphStyle('copy',fontName='Helvetica',fontSize=size,leading=size*1.35,textColor=HexColor(ink)))
    _,h=p.wrap(width,900)
    assert y+h<=bottom,(y+h,bottom,s[:36])
    p.drawOn(c,x,792-y-h)
def top(page,title,subtitle):
    text(41,'SALES REPLY REWARD    /    RESEARCH NOTE',9,True,color=teal)
    text(41,'0%d   /   02'%page,9,True,518,teal)
    box(52,1,teal)
    text(89,title,26,True)
    para(106,subtitle,159,size=11.2)
    box(744,1,'#BCDFD2')
    text(760,'Offline study   /   Frozen encoder   /   No language model fine-tuning',9,False,color=muted)
    text(760,'0%d'%page,9,True,550,teal)
def head(y,s):
    text(y,s,14,True,color=teal)
top(1,'Which reply should the agent try next?',
    'I would test two eligible questions against the same buyer history. A signup model can favor an eager buyer even when the agent asks the wrong question. I would keep this experiment offline.')
head(181,'A buyer answers the question we almost asked')
box(194,90)
text(213,'Earlier     “We need faster exports. Search is fine.”',11,True,59)
text(232,'Now         “We already use another provider for this.”',11,False,59)
text(255,'A     Which export delays affect your current setup?',11,True,59,teal)
text(272,'B     Which search delays affect your current setup?',11,False,59)
para(297,'The signup selector chose B. Both questions passed the same checks. I removed the resolved clause for relevance scoring only. The remaining concern scored 0.58 against A and 0.24 against B. When I reversed the concern, the choice switched to B. The last objection and both drafts stayed fixed.',350)
head(371,'A pairwise reward for a fixed history')
box(384,64,ink)
text(405,'R(a | h, b) =  +1 if a wins,  0 if b wins,  -1 for a confirmed violation',11,True,59,'#FFFFFF')
text(428,'Mask unresolved replies, ties and pairs without two eligible choices from preference updates.',10,False,59,'#FFFFFF')
para(461,'<b>1   Check the full text.</b> Use the buyer turns through the objection and trusted records. A refusal rules out a continued pitch. Check each promised action against its own permission and approved wording. Missing evidence sends the draft to review. A single eligible reply can be selected without creating a preference label.',526)
para(533,'<b>2   Rank eligible drafts.</b> Prefer, in order, no filler, a topical answer and a specific question. For two questions tied at the top, compare each with the unresolved clause of the preceding buyer turn. Use cosine between frozen MiniLM embeddings. I require a top score of 0.20 and a gap of 0.05. These are exploratory cutoffs.',596)
para(604,'<b>3   Handle uncertainty.</b> A weak match or missing prior turn falls back to four flags. For ambiguous clauses I retain the richer signup comparator. Both fit logistic regression on 954 earlier calls. Ranks use the change in predicted signup against a zero-feature reference. The reaction head breaks numerical ties.',668)
para(675,'The flags cover topic overlap, discovery, next steps and generic pitches. The richer comparator adds two embedding differences against “I understand”, using the objection alone and with history. The notebook keeps both to test whether that extra complexity helps.',735)
c.showPage()
top(2,'What did earlier context add?',
    'In twelve new contrasts, the pair rule switched correctly in both directions every time. Simple similarity to the extracted concern did just as well. I would take the simpler rule into human review.')
head(174,'Change the concern and keep both replies fixed')
box(187,23,ink)
for x,t in [(57,'Choice rule'),(310,'First 32'),(393,'Next 24'),(475,'Both ways')]:
    text(203,t,10,True,x,'#FFFFFF')
for i,row in enumerate([('Screened signup selector','16','12','0 / 12'),('Whole-turn similarity','24','20','9 / 12'),('Extracted concern alone','29','24','12 / 12'),('Proposed pair rule','30','24','12 / 12')]):
    if i%2:box(210+i*21,21)
    for x,val in zip([57,316,399,479],row):
        text(224+i*21,val,10.4,i==3,x)
para(306,'The first 32 choices informed the revision. The next 24 came from 12 more menus. Codex wrote the labels. On 35 reused model choices the rule matched 20, including only 5 of 12 within a topic. In a separate set of 72 familiar challenges, screening forced 36 decisions. Random choice after screening expects 54 wins, shorter-first 62.5. The rule got 72. Every padding example favored brevity.',374)
head(395,'Check against signups and look for failures')
para(407,'On 245 later calls, adding five reply flags to buyer text raised signup ROC AUC from 0.485 to 0.522. The paired 95% difference interval ran from -0.004 to +0.079. Across equally good matches of 67 call pairs, the preference head ranged from 10.5 points behind length to 8 ahead. The richer signup comparator reached 0.576 AUC and 0.273 average precision. It trailed four flags on unfamiliar replies, 0.559 to 0.564. Logged signups cannot tell us which alternative would have worked better.',487)
para(494,'<b>Two failures changed the design.</b> “Please hang up” once left a sales question eligible. I now check for call-ending requests and allow a polite exit. A trusted host stop overrides the text. Adding “I appreciate the context” to the worse draft changed two choices in 32. I strip selected openings only after checking actions and claims. The fallback still asks about monthly fees when installation is the problem.',574)
head(595,'Two weeks to decide whether to proceed')
para(607,'<b>Week 1.</b> Reserve unseen buyers. Two sales reviewers independently compare shuffled, length-balanced replies, blind to outcomes. Allow ties and rejection of both. Adjudicate disagreements. Include speech errors, negations and mixed permissions.',658)
para(661,'<b>Week 2.</b> Require 60/100 decisive matches, a paired 95% advantage above zero over the best simple rule, 100/100 prohibited replies withheld and at least 95/100 valid replies retained. Otherwise stay offline. Later, randomize suggestions by buyer and track signups, complaints and opt-outs.',708,size=9.9)
para(712,'Tools included Python, Jupyter, scikit-learn, PyTorch, MiniLM, ReportLab and OpenAI Codex for code, writing and synthetic tests. Earlier work used ChatGPT, NIS, DeepSeek Flash, Copilot and Harbor. See notebook for attribution.',743,size=8.5)
c.showPage()
c.save()
