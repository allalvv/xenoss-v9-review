"""Render the two-page submission memo from the V9 template."""

from io import BytesIO
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase.pdfmetrics import stringWidth


def render_memo(cells):
    """Check the main findings before rendering the fixed V9 narrative."""
    outputs = " ".join(
        "".join(output.get("text", "")) for cell in cells for output in cell.get("outputs", [])
    )
    for finding in (
        "Total [72.0, 36.0, 54.0, 62.5, 72.0, 36.0]",
        "History + flags minus History  AUC +0.037  paired 95% [-0.004, +0.079]",
        "Proposed {'correct': 1, 'held': 5, 'ambiguous held': 1}",
    ):
        if finding not in outputs:
            raise ValueError(f"Review the memo before refreshing. Missing result: {finding}")

    buffer = BytesIO()
    c = Canvas(buffer, pagesize=(612, 792), invariant=True)
    c.setTitle("When should the agent ask another question?")
    ink = "#152C39"
    muted = "#415866"
    teal = "#006759"
    paper = "#E7F4EE"

    def text(y, s, size=10, bold=False, x=46, color=ink, font=None):
        f = font or ("Helvetica-Bold" if bold else "Helvetica")
        assert x + stringWidth(s, f, size) <= 570, (y, s)
        c.setFont(f, size)
        c.setFillColor(HexColor(color))
        c.drawString(x, 792 - y, s)

    def box(y, h, color=paper):
        c.setFillColor(HexColor(color))
        c.rect(46, 792 - y - h, 520, h, fill=1, stroke=0)

    def para(y, s, bottom, x=46, width=518, size=10.4):
        p = Paragraph(
            s,
            ParagraphStyle(
                "copy",
                fontName="Helvetica",
                fontSize=size,
                leading=size * 1.35,
                textColor=HexColor(ink),
            ),
        )
        _, h = p.wrap(width, 900)
        assert y + h <= bottom, (y + h, bottom, s[:36])
        p.drawOn(c, x, 792 - y - h)

    def top(page, title, subtitle):
        text(41, "SALES REPLY REWARD    /    RESEARCH NOTE", 9, True, color=teal)
        text(41, "0%d   /   02" % page, 9, True, 518, teal)
        box(52, 1, teal)
        text(89, title, 23, True)
        para(106, subtitle, 159, size=11.2)
        box(744, 1, "#BCDFD2")
        text(
            760,
            "Offline study   /   Frozen encoder   /   No language model fine-tuning",
            9,
            False,
            color=muted,
        )
        text(760, "0%d" % page, 9, True, 550, teal)

    def head(y, s):
        text(y, s, 14, True, color=teal)

    top(
        1,
        "When should the agent ask another question?",
        "A buyer can be ready to sign up even when the agent asks the wrong question. I would test a reward that compares two drafts for the same buyer and leaves uncertain choices to the agent.",
    )
    head(175, "Same objection, different question")
    box(189, 102)
    text(210, "Earlier      “We need faster exports. Search is fine.”", 11, True, 59)
    text(230, "Now          “We already use another provider for this.”", 11, False, 59)
    text(255, "A     Which export delays affect your current setup?", 11, True, 59, teal)
    text(275, "B     Which search delays affect your current setup?", 11, False, 59)
    para(
        305,
        "Both drafts pass the same checks. The signup selector picks B. I use the unresolved part of the earlier turn to choose A. Swap the concern and the answer switches. The immediate objection and both drafts stay fixed.",
        360,
    )
    head(373, "A reward for two drafts and one observed history")
    box(386, 63, ink)
    text(
        407,
        "R(a | history, b) = 1 if a wins, 0 if b wins, -1 for a confirmed violation",
        11,
        True,
        59,
        "#FFFFFF",
    )
    text(
        430,
        "Only two eligible drafts with a clear winner contribute to preference learning.",
        10,
        False,
        59,
        "#FFFFFF",
    )
    para(
        462,
        "<b>1   Protect the buyer.</b> Check the original text against all observed buyer turns, approved wording and permission for each action. A stop blocks a continued pitch. Missing evidence for a detected promise sends it to review. A single eligible reply can still be selected. Keep blocks, reviews and ties out of the pair loss and its normalization. The negative value records a violation for audit.",
        534,
    )
    para(
        541,
        "<b>2   Rank eligible drafts.</b> For equivalent drafts prefer the one without stock filler. Compare cleaned drafts for filler, relevance and a specific question. If two questions tie at the top, compare their frozen MiniLM embeddings with the one unresolved clause of the preceding buyer turn. Require cosine of at least 0.20 and a lead of at least 0.05. These exploratory cutoffs trade coverage for fewer guesses.",
        616,
    )
    para(
        621,
        "<b>3   Leave the choice open.</b> Abstain on unresolved ties, missing context or weak similarity. A previous fallback asked about monthly fees when the concern was installation. A signup score cannot resolve that ambiguity. Clause extraction can also discard a useful negation or reward a draft that merely echoes the buyer.",
        690,
    )
    para(
        699,
        "<b>Decision</b>   Keep training and live suggestions on hold. Test the simpler rule alongside this one.",
        734,
    )
    c.showPage()
    top(
        2,
        "What did the reply add?",
        "Each call contains one observed answer. I can check whether its features add information beyond the buyer’s words. To compare alternatives I need the same history with different replies.",
    )
    head(172, "Logged calls   /   Predict signup")
    para(
        184,
        "I fitted logistic regressions on 954 earlier calls and evaluated 245 later calls with 57 signups. I excluded the next reaction, final duration and wrap-up label from the inputs. The buyer model uses word and phrase frequencies through the objection. The five reply flags capture acknowledgment, topic overlap, discovery, next steps and generic pitching.",
        245,
    )
    box(253, 24, ink)
    for x, t in [(57, "Inputs"), (286, "ROC AUC"), (374, "Avg. precision"), (498, "Brier")]:
        text(269, t, 10, True, x, "#FFFFFF")
    for i, row in enumerate(
        [
            ("Buyer history", "0.485", "0.241", "0.1848"),
            ("Five reply flags", "0.573", "0.275", "0.1791"),
            ("History and flags", "0.522", "0.261", "0.1829"),
        ]
    ):
        if i % 2 == 0:
            box(277 + i * 21, 21)
        for x, val in zip([57, 291, 394, 492], row):
            text(291 + i * 21, val, 10.4, i == 2, x)
    para(
        351,
        "Adding the flags to history moved AUC by +0.037. The paired 95% interval includes zero (-0.004 to +0.079, 5,000 call resamples). The split was inspected during development. Buyers may recur. This gives no causal estimate for changing a reply.",
        402,
    )
    head(417, "Fixed histories   /   Choose a question")
    para(
        430,
        "On 67 matched pairs the learned reaction score and length each earned 47 points. Equally good matches moved the gap from 10.5 points behind to 8 ahead. I dropped the learned tie-breaker.",
        472,
    )
    para(
        478,
        "On 72 familiar tests, screening alone forced 36 choices. Random selection after screening would get 54 right, choosing the shorter draft 62.5 and the rule 72. The 18 padding tests informed the rule and favor brevity. On 24 synthetic choices with two clear questions, simple clause similarity got 24 right. My rule got 22 and withheld two.",
        542,
    )
    para(
        546,
        "<b>The harder test changed my decision.</b> A separate Codex session wrote eight decisive cases with indirect wording. My rule got one right, missed two and withheld five. It abstained on one of two ambiguous cases. I would test the simpler baseline first. Three polite openings changed no preferences in 336 edits. “Please hang up” now blocks a pitch even after a later price objection.",
        607,
    )
    head(619, "Two weeks to decide whether to proceed")
    para(
        632,
        "<b>Week 1.</b> Two sales reviewers independently compare shuffled, length-balanced replies on unseen histories. Include refusals, noisy speech and mixed permissions. Allow ties and rejection of both. Adjudicate disagreements blind to outcome.",
        679,
        size=10,
    )
    para(
        680,
        "<b>Week 2.</b> Require 60/100 correct decisive pairs including holds as misses, a positive paired 95% lower bound over the best simple rule, 100/100 violations held and 95/100 valid drafts retained. Track review avoidance. Only a later buyer-randomized trial with a silent arm can test signup lift.",
        726,
        size=9.7,
    )
    para(
        728,
        "Python, Jupyter, scikit-learn, PyTorch, MiniLM and Codex. The notebook details AI use and prior tools.",
        743,
        size=8.5,
    )
    c.showPage()
    c.save()
    return buffer.getvalue()


if __name__ == "__main__":
    import nbformat

    submission = Path(__file__).resolve().parents[1] / "submission"
    notebook = nbformat.read(submission / "Sales_Reply_Analysis.ipynb", as_version=4)
    (submission / "Sales_Reply_Reward.pdf").write_bytes(render_memo(notebook.cells))
