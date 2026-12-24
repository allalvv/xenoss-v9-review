"""Build the two-page sales reply reward memo.

Requires ReportLab plus the Arial (regular and bold) and DejaVu Sans fonts.
Arial is located by common regular/bold filenames in standard system font directories,
%WINDIR%/Fonts on Windows, or MEMO_FONT_DIR.
DejaVu Sans is resolved through Matplotlib when installed; set
MEMO_DEJAVU_FONT to override.

Run from `_archive/v6/`:
    uv run --python 3.13.18 --with-requirements requirements.txt --with reportlab \
        python _eval/build_memo.py
"""

import os
from pathlib import Path

from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "submission" / "Sales_Reply_Reward.pdf"


def _find_arial(filenames):
    if isinstance(filenames, str):
        filenames = (filenames,)
    override = os.environ.get("MEMO_FONT_DIR")
    folders = [Path(override).expanduser()] if override else []
    windows = os.environ.get("WINDIR") or os.environ.get("SystemRoot")
    if windows:
        folders.append(Path(windows) / "Fonts")
    folders += [
        Path("/System/Library/Fonts/Supplemental"),
        Path("/Library/Fonts"),
        Path("/usr/share/fonts/truetype/msttcorefonts"),
    ]
    for folder in folders:
        for filename in filenames:
            candidate = folder / filename
            if candidate.is_file():
                return candidate
    names = " or ".join(repr(name) for name in filenames)
    raise SystemExit(
        f"Arial font {names} was not found. Install Arial, set MEMO_FONT_DIR, or edit build_memo.py."
    )


def _find_dejavu():
    override = os.environ.get("MEMO_DEJAVU_FONT")
    if override:
        candidate = Path(override).expanduser()
        if candidate.is_file():
            return candidate
        raise SystemExit(f"MEMO_DEJAVU_FONT does not point to a file: {candidate}")
    try:
        import matplotlib

        candidate = Path(matplotlib.get_data_path()) / "fonts" / "ttf" / "DejaVuSans.ttf"
        if candidate.is_file():
            return candidate
    except Exception:
        pass
    for candidate in [
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/Library/Fonts/DejaVuSans.ttf"),
    ]:
        if candidate.is_file():
            return candidate
    raise SystemExit("DejaVu Sans was not found. Install Matplotlib or set MEMO_DEJAVU_FONT.")


for name, path in [
    ("R", _find_arial(("Arial.ttf", "arial.ttf"))),
    ("B", _find_arial(("Arial Bold.ttf", "Arial_Bold.ttf", "arialbd.ttf", "Arial-Bold.ttf"))),
    ("M", _find_dejavu()),
]:
    fm.registerFont(TTFont(name, str(path)))
W, H = 612, 792
c = canvas.Canvas(str(OUT), pagesize=(W, H), invariant=1)
c.setTitle("Which reply fits the objection?")
navy = "#163754"
teal = "#006F64"
soft = "#E6F4F1"
dim = "#49667C"


def text(x, y, s, size=11, font="R", color=navy, right=False):
    c.setFillColor(color)
    c.setFont(font, size)
    if right:
        x -= fm.stringWidth(s, font, size)
    assert x > 20 and x + fm.stringWidth(s, font, size) < W - 25, (x, s)
    c.drawString(x, H - y, s)


def block(y, s, x=42, width=528, size=11.2, leading=14.4, font="R", color=navy):
    line = ""
    for word in s.split():
        trial = (line + " " + word).strip()
        if fm.stringWidth(trial, font, size) > width:
            text(x, y, line, size, font, color)
            line = word
            y += leading
        else:
            line = trial
    text(x, y, line, size, font, color)
    return y


def section(y, n, s):
    text(42, y, n, 13, "B", teal)
    text(72, y, s, 14.2, "B", teal)


def panel(y, h):
    c.setFillColor(soft)
    c.roundRect(42, H - y - h, 528, h, 6, fill=1, stroke=0)


def header(n, s):
    text(42, 38, "SALES INTELLIGENCE     /     REWARD DESIGN", 9, "B", teal)
    text(570, 38, f"0{n}   /   02", 9, "B", teal, True)
    text(42, 78, s, 24, "B")
    c.setStrokeColor("#94C3BD")
    c.line(42, H-49, 570, H-49)


def item(y, label, s):
    text(42, y, label, 11, "B")
    end = block(y, s, 152, 418, 10.9, 13.8)
    print(label, end)
    return end


def para(y, content, limit, **opts):
    bottom=block(y,content,size=10.7,leading=13.7,**opts)
    print(y,bottom,limit)
    assert bottom < limit

def line(y):
    c.setStrokeColor("#BCD4D4")
    c.line(42,H-y,570,H-y)

def row(y, values, bold=False):
    for j,(x,value) in enumerate(zip((48,316,403,485,563),values)):
        text(x,y,value,10.3,'B' if bold else 'R',teal if bold else navy,j>0)

header(1,"Which reply fits the objection?")
para(106,"A buyer says the product sounds expensive. I would ask which cost needs explaining before asking who approves a purchase. My selector can make that choice. I would keep it offline until sales reviewers agree that it helps on new calls.",147)
section(158,"01","Fit one outcome per call")
para(179,"I used the first objection. One missing reply left 1,199 calls. The closing email marker identified all 232 signups. I excluded the close, final duration and wrap-up label. Zeroing duration left all five baseline inputs unchanged.",218)
para(218,"I fit an L2 logistic regression on 954 earlier calls. I dropped the acknowledgment flag because a stock opening could earn credit. I also strip a verbatim copy of the objection if it ends the reply.",254)

section(267,"02","Score each eligible reply against a reference")
panel(279,94)
text(54,297,"BUYER HISTORY  h      /      CANDIDATE  a      /      REFERENCE  all four flags off",9.5,"B",teal)
text(54,318,"β · f(h, a) ≈ 0.204T − 0.357D + 0.016N − 0.203P",13.2,"M")
text(54,340,"R(h, a) = σ(b + β · f(h, a)) − σ(b)     if cleared",13.2,"M")
text(54,360,"Blocked replies receive −1. Replies awaiting review receive no reward or training weight.",10.4)

para(394,"The four binary flags f(h, a) use the buyer’s turns h through the objection and the candidate reply a. Start with b, the signup log odds when all flags are off. For each active flag, add its fitted weight from β.",431)
para(434,"The sigmoid σ converts log odds to a predicted signup probability. Subtracting σ(b) sets the reference reward to zero and preserves ranking. A positive R means the prediction exceeds that reference. It does not establish lift.",470)
assert item(482,"T   Topic match","The reply shares a topic with the buyer. A keyword can match an earlier concern while missing the current one.") < 509
assert item(515,"D   Discovery","The reply asks a question such as “What would help?” Harder calls may prompt more questions, so the negative weight is no reason to avoid them.") < 542
assert item(548,"N   Next step","The reply proposes an action such as a follow-up. Its small positive weight gives no permission to act.") < 575
assert item(581,"P   Generic pitch","A phrase such as “great product” can signal that the seller ignored the objection. The phrase list misses unfamiliar wording.") < 608

section(625,"03","Screen first, then compare eligible replies")
para(647,"Require trusted consent and authorized wording for each commitment. A tentative question can stand alone. A later promise to deliver the document still requires permission. Exclude blocked and unresolved replies.",685)
para(688,"I prioritize replies without padding, then those that address the current objection, then requests for detail. Within the best tier, rank by R. Break ties with Q, a frozen MiniLM encoder plus a linear head fit on 219 pairs with opposite next reactions. Abstain if no reply clears or a tie remains. For future training, center R among eligible finalists for one history and keep the screen separate.",766)
c.showPage()
header(2,"A higher AUC still leaves the choice open")
section(108,'01','Does the reward track signup?')
para(130,'Of 245 later calls, 57 converted (23.3%). I compared raw scores before screening. AP means average precision. The last columns show agreement with weak reaction labels, half credit for ties.',162)
row(174,['Score','Signup AUC','AP','Points','Pairs'],True)
line(182)
for i,r in enumerate([['Reply length','0.550','0.260','47','67'],['Five-flag signup baseline','0.573','0.275','34.5','67'],['Reaction head Q','0.548','0.250','47','67'],['Retired hand weights','0.487','0.232','43','67'],['Four-flag reward R','0.564','0.262','35','67']]):
    row(198+i*17,r,i==4)
line(274)
para(291,'R gained 0.077 AUC over the hand weights. The paired 95% call-bootstrap interval spans −0.046 to +0.196. I had already inspected this period. After screening, 167 calls remained and R reached 0.652 AUC on that selected subset. Buyer intent can explain both the reply and the sale. Neither result estimates lift.',346)
section(365,'02','What changed when two replies were available?')
para(387,'I held replies fixed and switched the objection. The selector chose correctly both ways in 120 of 126 familiar contrasts. The focus rule alone also got 120. R alone got 58. These cases informed the vocabulary. The table above measures only R, since logged calls lack alternative replies.',433)
para(447,'Two blind Codex readers agreed on 35 of 36 equal-length pairs. I reused those judgments. The selector won 14 and tied seven before Q resolved six ties correctly. With one reused answer excluded, Q and the selector each won 19 of 34. Only 5 of 12 within-topic choices matched the readers.',495)
section(516,'03','Where a generator can cheat')
para(538,'“May I send the agreement? I will deliver it tomorrow.” The second sentence bypassed the original check. Now a refusal blocks it and missing permission sends it to review. New paraphrases can still slip through. Adding “I understand” raised none of 167 eligible R scores, but could still influence Q.',585)
section(606,'04','What I would do with two more weeks')
assert item(628,'Week one','Two sales reviewers compare replies on identical histories in random order, blind to outcomes. Allow ties and rejection of both. Adjudicate disagreements. Reserve fresh buyers and verify permissions.') < 664
assert item(681,'Week two','Require 60/100 decisive wins, a positive lower bound on the paired advantage over fixed alternatives, 100/100 prohibited replies withheld and 95/100 valid replies retained. Otherwise stay offline. A later buyer-randomized trial would track signup, complaints and opt-outs.') < 730
line(735)
assert block(749,'Tools and AI assistance. Python, Jupyter, scikit-learn, PyTorch, Hugging Face and ReportLab. ChatGPT, Codex and Nora helped with design, code, tests and writing. Codex supplied fictional pairs and ratings. Earlier work used Copilot and DeepSeek Flash. Harbor checked practice reviews. No LLM was fine-tuned.',size=8.5,leading=10.7)<779
c.showPage()
c.save()
