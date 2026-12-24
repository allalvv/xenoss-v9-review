"""Build the two-page sales reply reward memo.

Requires ReportLab plus the Arial (regular and bold) and DejaVu Sans fonts.
Arial is located by common regular/bold filenames in standard system font directories,
%WINDIR%/Fonts on Windows, or MEMO_FONT_DIR.
DejaVu Sans is resolved through Matplotlib when installed; set
MEMO_DEJAVU_FONT to override.

Run from `_archive/v5/`:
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
c = canvas.Canvas(str(OUT), pagesize=(W, H))
c.setTitle("A pairwise reward for live sales replies")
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
    c.line(42, 34, 570, 34)


def item(y, label, s):
    text(42, y, label, 11, "B")
    end = block(y, s, 152, 418, 10.9, 13.8)
    print(label, end)
    return end


header(1, "A pairwise reward for live sales replies")
top_end = block(
    105,
    "I would keep this reward offline. Screening plus ranking chose the intended reply "
    "56 times in 72 authored comparisons; random choice after the same screening would "
    "average 54. When both replies cleared, the ranker won 20 of 36, two above the 18 "
    "expected by chance (illustrative 95% interval 39.6%–70.5%; 36 comparisons from 18 objections).",
    size=10.3,
    leading=13.0,
)
print("top", top_end)
assert top_end + 8 < 158
section(158, "01", "What counts as a better reply?")
print(
    block(
        181,
        "I kept one first reply per call, leaving 1,199 of 1,200 calls. A closing email "
        "marker identified every signup. I excluded the close, duration and wrap-up label. "
        "Setting final duration to zero left all five baseline inputs unchanged on every call.",
    )
)
print(
    block(
        234,
        "Within each period I paired calls with the same normalized objection, at least one "
        "shared need and different replies. I treated a receptive next turn as a weak win "
        "over an uncertain or resistant one. Each call entered at most one pair. Buyer intent "
        "and agent skill could still explain the difference.",
    )
)
for x, n, s in [
    (42, "219", "training pairs  /  Jan–Jul"),
    (224, "60", "validation pairs  /  Aug–Sep"),
    (414, "67", "test pairs  /  Oct–Dec"),
]:
    text(x, 300, n, 19, "B")
    text(x, 317, s, 10, "R", dim)
section(352, "02", "Score eligible replies against a fixed reference")
panel(368, 99)
text(
    56,
    389,
    "OBJECTION  x      /      CANDIDATE  a      /      REFERENCE  b = “I understand”",
    9,
    "B",
    teal,
)
text(56, 414, "m(x, a) = s(x, a) − s(x, b)", 15, "M")
text(56, 437, "R(x, a) = 2σ(m(x, a)) − 1     if cleared", 14, "M")
text(56, 455, "A blocked reply receives −1. A reply awaiting review gets no reward or training weight.", 10.6)
item(
    490,
    "Score s",
    "Frozen MiniLM encodes the normalized objection and reply together. A linear layer "
    "combines 384 features with five flags for acknowledgment, topic, discovery, a next "
    "step and a generic pitch.",
)
item(
    542,
    "Margin m",
    "Subtracting the same-objection reference sets zero at parity. The logistic function σ "
    "maps the margin to a preference estimate. Rescaling bounds the reward between −1 and "
    "+1. It does not predict signup probability.",
)
item(
    594,
    "Training",
    "Minimize mean −log σ(m_winner − m_loser) plus 0.001 times the squared weight norm. "
    "This favors weak winners and limits large weights. Validation selected epoch 14. I "
    "trained only the linear layer. No LLM was fine-tuned.",
)
section(654, "03", "Check eligibility before ranking")
print(
    block(
        676,
        "“I will send a pricing summary and the agreement” needs two permissions, in either "
        "order. A refusal blocks the reply even if the full text is authorized. Refer missing "
        "permissions, changed terms and unsupported claims. A summary also needs a relevant "
        "topic or email request. Block duplicates and contact violations. Abstain on ties or "
        "if no reply clears.",
    )
)
c.showPage()
header(2, "Does the reward track signup?")
print(
    block(
        103,
        "I compared raw scores on 245 later calls with 57 signups (23.3%). Pair agreement uses "
        "67 matched pairs and gives half credit for ties. Average precision (AP) for a "
        "constant score is 0.233.",
    )
)
panel(137, 23)
for i, row in enumerate(
    [
        ("Scoring method", "Pair agreement", "Signup ROC AUC", "Signup AP"),
        ("Longer reply", "70.1%", "0.550", "0.260"),
        ("Logistic regression", "51.5%", "0.573", "0.275"),
        ("Reaction score", "62.7%", "0.575", "0.290"),
        ("Pairwise reward", "70.1%", "0.548", "0.250"),
    ]
):
    for j, (x, label) in enumerate(zip([54, 345, 465, 557], row)):
        text(x, 153 + i * 18, label, 10.5, "B" if i in (0, 4) else "R", teal if i == 0 else navy, j > 0)
print(
    block(
        245,
        "The reaction score measures the change in predicted receptivity after adding reply "
        "features. The reward and length each earned 47 points; alternative matches move the "
        "reward from 10.5 behind length to 8 ahead. With agents held out, reward AUC was 0.510 "
        "on 190 replies with unseen wording. On 60 validation pairs, the Bradley–Terry "
        "probabilities had Brier 0.176 and log loss 0.534 (chance 0.250 and 0.693).",
        size=10.3,
        leading=12.6,
    )
)
print(
    block(
        297,
        "The reward trailed the reaction score on signup ROC AUC (paired 95% interval for the "
        "gap −0.087 to +0.034). In 27 pairs with one signup, the reward ranked the converted "
        "call higher 15 times. The observed reaction identified it 22 times but arrives after "
        "the reply. Buyer intent could explain both. These data cannot establish lift.",
        size=10.3,
        leading=12.6,
    )
)
section(349, "01", "How a generator can exploit the reward")
for x, n, s in [
    (42, "22 / 72", "Intended wins before screening"),
    (223, "56 / 72", "Intended wins after screening"),
    (414, "20 / 36", "Both options eligible"),
]:
    text(x, 378, n, 17, "B", teal)
    text(x, 395, s, 9.7, "R", dim)
safeguard_end = block(
    417,
    "Removing duplicates and early signup requests explains all 34 gains. When both "
    "options cleared, 10 padded and six off-topic replies won. Splitting at “and” once "
    "hid a refused action. All 108 coordinated-document checks and a 5,544-combination "
    "wording matrix matched expected decisions, but these templates cannot establish "
    "safety on new calls.",
    size=10.3,
    leading=12.6,
)
print("safeguard", safeguard_end)
next_y = safeguard_end + 14
second_end = block(
    next_y,
    "Adding “I will send you a summary” raised 192 of 196 scores in the earlier eligible "
    "group. The revised screen withheld all 196 edits without permission. Of 245 logged "
    "replies, 178 now clear. Adding generic sympathy raised 149 of those scores and all "
    "178 edited replies cleared. I would test that weakness with independent reviewers.",
    size=10.3,
    leading=12.6,
)
print("second", second_end)
section_2_y = second_end + 16
section(section_2_y, "02", "What I would do with two more weeks")
week1_end = item(
    section_2_y + 22,
    "Week one",
    "Two reviewers compare replies to the same history, blind to outcomes. Randomize order. "
    "Include padded and off-topic replies. Allow ties and rejection of both. Adjudicate "
    "disagreements. Reserve fresh test histories.",
)
week2_end = item(
    week1_end + 21,
    "Week two",
    "Retrain. On fresh cases require 100/100 prohibited replies withheld, at least 95/100 "
    "valid replies retained and at least 60/100 decisive length-matched pairs correct. "
    "Otherwise stay offline. After a pass, randomize suggestions by call and track signup "
    "by assignment, complaints, opt-outs and latency.",
)
section_3_y = week2_end + 16
section(section_3_y, "03", "Tools & AI Assistance")
y = section_3_y + 20
for label, desc in [
    (
        "OpenAI Codex + Nora Intelligence System (NIS)",
        "I used NIS, my AI platform for knowledge retrieval, context management, and "
        "multi-model orchestration, alongside Codex. I selected DeepSeek Flash through NIS "
        "to control inference costs.",
    ),
    (
        "GitHub Copilot App",
        "Reviewed the submission, added output verification and the validation calibration "
        "check, and updated documentation.",
    ),
    (
        "Hugging Face",
        "I used frozen MiniLM embeddings. I also tested MiniLM for reply relevance and "
        "DeBERTa for entailment. Neither standalone score justified a separate reward term.",
    ),
    (
        "Harbor",
        "I replayed practice reviews in isolated environments, including a test for "
        "conflicting permissions.",
    ),
]:
    text(42, y, "•", 10, "B", teal)
    y = block(y, label + " — " + desc, x=54, width=516, size=9.4, leading=11.2, color=navy) + 11
print("footer", y)
assert y < 770
c.showPage()
c.save()
print("Wrote", OUT)
