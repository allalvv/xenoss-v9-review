"""Build the two-page sales reply reward memo.

Requires ReportLab plus the Arial (regular and bold) and DejaVu Sans fonts.
Arial is located by common regular/bold filenames in standard system font directories,
%WINDIR%/Fonts on Windows, or MEMO_FONT_DIR.
DejaVu Sans is resolved through Matplotlib when installed; set
MEMO_DEJAVU_FONT to override.

Run from the repository root.
    uv run --python 3.13.18 --with-requirements requirements.txt \
        python _eval/build_memo.py
"""

import json
import os
import re
from io import BytesIO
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


def render_memo(cells):
    """Render the memo from executed notebook cells without changing either file."""
    for name, path in [
        ("R", _find_arial(("Arial.ttf", "arial.ttf"))),
        ("B", _find_arial(("Arial Bold.ttf", "Arial_Bold.ttf", "arialbd.ttf", "Arial-Bold.ttf"))),
        ("M", _find_dejavu()),
    ]:
        fm.registerFont(TTFont(name, str(path)))
    W, H = 612, 792
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=(W, H), invariant=1)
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
        if x <= 20 or x + fm.stringWidth(s, font, size) >= W - 25:
            raise ValueError(f"Memo text exceeds the page margin at y={y}")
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
        return block(y, s, 152, 418, 10.9, 13.8)


    def check_bottom(bottom, limit):
        if bottom >= limit:
            raise ValueError(f"Memo text ends at {bottom:.1f}, beyond the limit of {limit}")

    def para(y, content, limit, **opts):
        check_bottom(block(y, content, size=10.7, leading=13.7, **opts), limit)

    def line(y):
        c.setStrokeColor("#BCD4D4")
        c.line(42,H-y,570,H-y)

    def row(y, values, bold=False):
        for j,(x,value) in enumerate(zip((48,316,403,485,563),values)):
            text(x,y,value,10.3,'B' if bold else 'R',teal if bold else navy,j>0)

    # Read the switch count from the same outputs as the submitted notebook.
    log = "".join("".join(o.get("text", [])) for cell in cells for o in cell.get("outputs", []))
    match = re.search(r"Signup alone .*?'both right': (\d+)", log)
    if not match:
        raise SystemExit("Missing comparison results. Execute the notebook before building the memo.")
    switch_count = int(match[1])

    header(1,"Which reply fits the objection?")
    para(106,"A buyer says the product sounds expensive. Should I ask which cost concerns them or who approves a purchase? The selector picks the cost question. It struggles when both replies address price, so I would keep it offline.",147)
    section(158,"01","Fit one outcome per call")
    para(179,"I used the first objection. One missing reply left 1,199 calls. The closing email marker identified all 232 signups. I excluded the close, final duration and wrap-up label. Zeroing duration left all five baseline inputs unchanged.",218)
    para(218,"I fit one L2 logistic regression on 954 earlier calls to predict signup. All 772 slopes are learned together. The model sees only the proposed reply and the buyer’s words through the objection.",254)

    section(267,"02","Score each eligible reply against a reference")
    panel(279,94)
    text(54,297,"OBJECTION  x      /      BUYER HISTORY  h      /      REPLY  a      /      REFERENCE  “I understand”",9.1,"B",teal)
    text(54,318,"z = [ topic, discovery, next step, pitch, d(x, a), d(h, a) ]",12.5,"M")
    text(54,340,"R(h, a) = σ(b + β · z) − σ(b)     if cleared",13.2,"M")
    text(54,360,"Blocked replies receive −1. Replies awaiting review receive no reward or training weight.",10.4)

    para(394,"For each view, d is the frozen MiniLM vector for the buyer text paired with the cleaned reply minus the vector paired with “I understand.” Holding the buyer text fixed gives a common reference for the alternatives.",431)
    para(434,"The sigmoid σ converts fitted log odds to a predicted probability. Subtract the probability at the intercept b (−1.674) to give zero reward when all flags and differences are zero. Ranking stays the same.",470)
    check_bottom(item(482,"Four flags","The fitted weights are +0.174 for a shared topic, −0.281 for discovery, −0.033 for a next step and −0.042 for a generic pitch. I dropped the easy acknowledgment bonus."), 509)
    check_bottom(item(515,"Objection","The first 384 text features capture how the reply relates to the immediate concern. A familiar phrase may score well even if it gives little help."), 542)
    check_bottom(item(548,"History","The other 384 features include earlier buyer turns, most recent first. They can recover context or learn the buyer’s intent. The two views overlap."), 575)
    check_bottom(item(581,"Trade-off","Difficult calls may prompt more questions. A negative discovery coefficient gives no reason to discourage useful questions. These associations cannot establish lift."), 608)

    section(625,"03","Screen first, then compare eligible replies")
    para(647,"Screen the original wording. Respect contact restrictions. Check each commitment against trusted permission and authorized text. A denial blocks the whole reply. Missing evidence sends it to review.",685)
    para(688,"I prefer replies without filler, then those on topic, then requests for detail. Within the top tier I rank by R. For ties, apply Q to the stripped reply. This MiniLM head learned from 219 pairs with opposite next reactions. Abstain if none clear or a tie remains. If validated for training, center R among eligible finalists for one history. Keep review cases out of both loss and normalization.",766)
    c.showPage()
    header(2,"A higher AUC still leaves the choice open")
    section(108,'01','Does the reward track signup?')
    para(130,'Of 245 later calls, 57 converted (23.3%). I compared raw scores before screening. AP means average precision. The last columns show agreement with weak reaction labels, half credit for ties.',162)
    row(174,['Score','Signup AUC','AP','Points','Pairs'],True)
    line(182)
    for i,r in enumerate([['Reply length','0.550','0.260','47','67'],['Five-flag signup baseline','0.573','0.275','34.5','67'],['Standalone head Q','0.548','0.250','47','67'],['Four flags alone','0.564','0.262','35','67'],['Four flags and both views R','0.576','0.273','43','67']]):
        row(198+i*17,r,i==4)
    line(274)
    para(291,'R gained 0.011 AUC over four flags. The paired 95% call-bootstrap interval spans −0.073 to +0.097. Excluding evaluation agents from fitting gave 0.583 versus 0.567. On 190 unfamiliar replies with the usual split, R slipped to 0.559 versus 0.564. I had already inspected these calls. The 167 that cleared reached 0.645 AUC on R.',346)
    section(365,'02','What changed when two replies were available?')
    para(387,f'I held replies fixed and switched the objection. The selector chose correctly both ways in 120 of 126 familiar contrasts. The focus rule alone also got 120. R alone got {switch_count}. The examples informed the vocabulary. Each logged call has only one actual reply.',433)
    para(447,'Two blind Codex readers agreed on 35 of 36 fictional pairs of equal length. I reused those judgments. The selector matched 18, down from 20 with four flags. Q alone matched 19. The selector got only 3 of 12 within a topic. None needed a tie-break. Standalone Q used ordinary transcript cleaning.',495)
    section(516,'03','Where a generator can cheat')
    para(538,'“Good to know” raised 84 of 167 scores before I filtered unrelated preambles. Stock openings, repeats, padding and copied objections now raised none. A promise to send a summary raised 161 raw scores. All went to review. New paraphrases may evade the rules, and cleaning can hide useful detail.',585)
    section(606,'04','What I would do with two more weeks')
    check_bottom(item(628,'Week one','Two sales reviewers compare replies on identical histories in random order, blind to outcomes. Allow ties and rejection of both. Adjudicate disagreements. Reserve fresh buyers and verify permissions.'), 664)
    check_bottom(item(681,'Week two','Require 60/100 decisive wins, a positive lower bound on the paired advantage over fixed alternatives, 100/100 prohibited replies withheld and 95/100 valid replies retained. Otherwise stay offline. A later buyer-randomized trial would track signup, complaints and opt-outs.'), 730)
    line(735)
    check_bottom(block(749,'Tools and AI assistance. Python, Jupyter, scikit-learn, PyTorch, Hugging Face and ReportLab. ChatGPT, Codex and Nora helped with design, code, tests and writing. Codex supplied fictional pairs and ratings. Earlier work used Copilot and DeepSeek Flash. Harbor checked practice reviews. No LLM was fine-tuned.',size=8.5,leading=10.7), 779)
    c.showPage()
    c.save()
    return buffer.getvalue()


if __name__ == "__main__":
    notebook = OUT.with_name("Sales_Reply_Analysis.ipynb")
    pdf = render_memo(json.loads(notebook.read_bytes())["cells"])
    OUT.write_bytes(pdf)
    print(f"Generated {OUT.name} (2 pages).")
