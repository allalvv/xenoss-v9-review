"""Render the two-page submission memo from the V9 template."""

from io import BytesIO
from pathlib import Path

from matplotlib import get_data_path
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph


def render_memo(cells):
    """Check the main findings before rendering the fixed V9 narrative."""
    outputs = " ".join(
        "".join(output.get("text", "")) for cell in cells for output in cell.get("outputs", [])
    )
    outputs = " ".join(outputs.split())
    for finding in (
        "15840 turns | 1200 calls | 232 signups",
        "Test 245 calls | 57 signups",
        "Five flags 0.573 0.275 0.1791",
        "History 0.485 0.241 0.1848",
        "History + flags 0.522 0.261 0.1829",
        "Promise summary 161 +0.025 0 167 0 0",
        "Proposed correct 22 held 2 both directions 10",
        "Clause only correct 24 held 0 both directions 12",
        "Preamble edits {'attempts': 192, 'preference changed': 0}",
        "Preamble edits {'attempts': 144, 'preference changed': 0}",
        "Total [72.0, 36.0, 54.0, 62.5, 72.0, 36.0]",
        "History + flags minus History AUC +0.037 paired 95% [-0.004, +0.079]",
        "Proposed {'correct': 1, 'held': 5, 'ambiguous held': 1}",
        "Buyer sign-off checks passed for 10 endings and 10 controls.",
        "Stop paraphrases: 6 requests and 6 controls passed.",
        "Trial paraphrases: 6 promises with permission checks and 4 controls passed.",
        "What would you like to clarify first? | 20/77 14/50 | 118",
        "What does your current provider do well? | 17/61 17/67 | 117",
        "Priority equation verified on 64 ordered combinations.",
        "Exports | Q (7, 7) | cosine 0.573, 0.228 | reward (1, 0)",
        "Search | Q (7, 7) | cosine 0.135, 0.476 | reward (0, 1)",
    ):
        if finding not in outputs:
            raise ValueError(f"Review the memo before refreshing. Missing result: {finding}")

    fonts = Path(get_data_path()) / "fonts" / "ttf"
    regular, bold = "MemoSans", "MemoSans-Bold"
    for alias, file in [(regular, "DejaVuSans.ttf"), (bold, "DejaVuSans-Bold.ttf")]:
        pdfmetrics.registerFont(TTFont(alias, str(fonts / file)))
    pdfmetrics.registerFontFamily(regular, normal=regular, bold=bold)

    buffer = BytesIO()
    c = Canvas(buffer, pagesize=(612, 792), invariant=True)
    c.setTitle("When should the agent ask another question?")
    c.setSubject("Sales reply reward design and offline evaluation")
    ink, teal, muted = "#172F40", "#00675C", "#455C68"
    paper, line, white = "#E8F5F1", "#BEDDD5", "#FFFFFF"
    left, right = 40, 572

    def box(y, height, color):
        c.setFillColor(HexColor(color))
        c.rect(left, 792 - y - height, right - left, height, fill=1, stroke=0)

    def label(y, text, x=left, size=10, color=ink, strong=True, end=right):
        font = bold if strong else regular
        if x + stringWidth(text, font, size) > end:
            raise ValueError(f"Wide label at {y}: {text}")
        c.setFont(font, size)
        c.setFillColor(HexColor(color))
        c.drawString(x, 792 - y, text)

    def para(y, text, limit, x=left, size=9.6, leading=None):
        style = ParagraphStyle(
            "memo",
            fontName=regular,
            fontSize=size,
            leading=leading or size * 1.30,
            textColor=HexColor(ink),
        )
        p = Paragraph(text, style)
        _, height = p.wrap(right - x, 800)
        if y + height > limit:
            raise ValueError(f"Paragraph ends at {y + height:.1f}, limit {limit}: {text[:50]}")
        p.drawOn(c, x, 792 - y - height)

    def page(number, title):
        label(31, "SALES REPLY REWARD    /    OFFLINE STUDY", size=8.5, color=teal)
        label(31, f"0{number}   /   02", x=522, size=8.5, color=teal)
        box(41, 1, teal)
        label(73, title, size=20)
        box(755, 0.8, line)
        footer = (
            "Frozen encoder   /   No language model fine-tuning"
            if number == 1
            else "Python   /   Jupyter   /   scikit-learn   /   PyTorch   /   Transformers   /   ReportLab"
        )
        label(771, footer, size=8.3, color=muted)
        label(771, "V9", x=557, size=8.3, color=muted)

    def head(y, number, title):
        label(y, number, size=10, color=teal)
        label(y, title, x=64, size=12, color=teal)

    page(1, "When should the agent ask another question?")
    para(
        86,
        "<b>Keep the reward offline.</b> A likely buyer can sign up after a poor answer. "
        "I compare two drafts for the same buyer and let the agent decide when the evidence is weak.",
        123,
        size=10.4,
    )

    head(140, "01", "One buyer, two possible questions")
    box(151, 92, paper)
    for y, role, content in [
        (169, "Earlier", "“We need faster exports. Search is fine.”"),
        (188, "Now", "“We already use another provider for this.”"),
        (213, "A", "Which export delays affect your current setup?"),
        (232, "B", "Which search delays affect your current setup?"),
    ]:
        label(y, role, 52, 9.6, teal)
        label(y, content, 111, 10, ink, role == "A")
    para(
        252,
        "Both questions score 7. The signup comparator picks B in both histories. Matching the unresolved "
        "concern gives A the win for exports (0.573 vs 0.228). With “We need faster search. Exports are fine.” "
        "B wins instead (0.476 vs 0.135).",
        296,
    )

    head(314, "02", "Reward and training mask")
    box(326, 77, ink)
    label(344, "h = buyer history    /    a, b = drafts    /    F = filler or echo    T = topic match    D = specific question",
          52, 8.6, "#C0EBE2")
    label(367, "Priority   Q(h, a) = 4(1 − F) + 2T + D", 52, 10.4, white)
    label(390, "R(a | h, b) = 1 if a wins, 0 if b wins, −1 if a is blocked, unset otherwise", 52, 10.1, white)
    para(
        415,
        "<b>Screen first.</b> Check each original draft against the buyer’s history and trusted action records. "
        "A summary and an agreement need separate permissions. Denial blocks the action. Missing evidence "
        "triggers review. A request to stop questions permits only a closing. A goodbye ends suggestions.",
        466,
    )
    para(
        473,
        "<b>Rank distinct cleaned drafts.</b> The binary flags encode a fixed order. Direct wording comes "
        "first (4 &gt; 2 + 1), then topic match ahead of a specific question (2 &gt; 1). Higher Q wins. "
        "For identical cores, prefer the plain draft if only one has filler. Break a tie only at 7 using frozen "
        "MiniLM and one unresolved clause in the prior buyer turn. Require cosine ≥ 0.20 and a lead ≥ 0.05.",
        538,
    )
    para(
        545,
        "<b>Train only on decisive, eligible pairs.</b> Use the winner and loser as a preference pair. "
        "A single eligible draft can be shown without creating a training label. Keep −1 for audit only. "
        "Exclude blocks, reviews and ties from the loss and its denominator. Track how often the model avoids a score.",
        599,
    )

    head(617, "03", "How a generator can game the reward")
    para(
        630,
        "Adding “I will send you a summary” raised the raw signup score on <b>161 of 167</b> cleared replies. "
        "The screen sent all 167 edited drafts to review. Repeating a question raised the learned score "
        "from +0.060 to +0.074. Three courtesy openings changed no preferences in 336 edits.",
        677,
    )
    para(
        684,
        "<b>Test paraphrases.</b> Four earlier failures now have regression tests. The screen blocks a pitch "
        "after “Please end this phone call” and catches “Your trial kicks in tomorrow” after a refusal. "
        "New wording can bypass the screen. Enforce stops and permissions independently of generated text.",
        741,
    )
    c.showPage()

    page(2, "What did the reply add?")
    head(101, "04", "Check the link to signup")
    para(
        112,
        "One blank reply left 1,199 calls. The closing email marker identified all 232 signups. I excluded "
        "the close, next reaction, final duration and wrap-up label. I fitted logistic regressions on 954 earlier "
        "calls and tested on 245 later calls with 57 signups. The flags capture acknowledgment, topic overlap, "
        "discovery, next steps and generic pitching.",
        166,
    )
    box(173, 21, ink)
    columns = [(51, 278), (288, 355), (366, 483), (506, 565)]
    rows = [
        ("Inputs", "ROC AUC", "Avg. precision", "Brier"),
        ("Earlier signup rate", "0.500", "0.233", "0.1809"),
        ("Five reply flags", "0.573", "0.275", "0.1791"),
        ("Buyer history", "0.485", "0.241", "0.1848"),
        ("History and flags", "0.522", "0.261", "0.1829"),
    ]
    for i, row in enumerate(rows):
        if i and i % 2 == 0:
            box(195 + (i - 1) * 17, 17, paper)
        for (x, end), value in zip(columns, row):
            label(
                187 if not i else 207 + (i - 1) * 17,
                value,
                x,
                9.4,
                white if not i else ink,
                i == 0,
                end,
            )
    para(
        270,
        "Adding flags to history moved AUC by <b>+0.037</b> (paired 95% interval −0.004 to +0.079). "
        "Against a clarification question, logged winners had 20/77 signups vs 14/50 for losers. Against a "
        "provider question it was 17/61 vs 17/67. The direction flips. Neither check estimates lift.",
        313,
    )

    head(329, "05", "Test the choice between drafts")
    para(
        340,
        "The reaction head and length each earned 47 points on 67 pairs matched by objection and need. "
        "Equally good matches moved the gap from −10.5 to +8 points. I dropped the learned tie-breaker. On 35 reused model judgments, the final rule matched 13 and held eight.",
        381,
    )
    para(
        384,
        "The rule won 72/72 familiar tests. Screening forced 36. Random choice after screening would average "
        "54 wins and shorter-first 62.5. The 18 padding cases favor brevity by design. With two clear questions, "
        "clause similarity alone got 24/24. My rule got <b>22/24</b> and withheld two.",
        426,
    )
    para(
        430,
        "<b>Indirect wording changed the decision.</b> On separate synthetic cases the rule got <b>1/8</b> right, "
        "missed two and held five. It picked reimbursements for a buyer who needed an advance. It held one of two "
        "ambiguous cases. I would test the simpler rule first.",
        471,
    )

    head(482, "06", "What I would do with two more weeks")
    para(
        493,
        "<b>Week 1.</b> Two sales reviewers independently compare shuffled, length-balanced replies on unseen "
        "histories. Include speech errors, refusals and mixed permissions. Allow ties and rejection of both. "
        "Resolve disagreements blind to method and outcome.",
        531,
        size=9.25,
    )
    para(
        533,
        "<b>Week 2.</b> Require 60/100 decisive matches (holds count as misses), a positive paired 95% lower bound "
        "over the best simple rule, 100/100 violations withheld and 95/100 valid drafts retained. Stop on any violation. "
        "A later buyer-randomized trial with a silent arm would track signup, complaints and opt-outs.",
        573,
        size=9.25,
    )

    head(590, "07", "Tools & AI Assistance")
    para(
        600,
        "<b>Nora Intelligence System (NIS).</b> I used my existing RAG and model-routing platform to send "
        "requests to DeepSeek Flash in earlier experiments to control inference costs.",
        624,
        size=9.05,
    )
    para(
        627,
        "<b>Hugging Face.</b> Neither MiniLM relevance nor DeBERTa entailment justified a separate reward term. "
        "I kept MiniLM for matching questions to the buyer’s unresolved concern.",
        651,
        size=9.05,
    )
    para(
        654,
        "<b>Blind AI panel.</b> I assigned four roles. A senior data scientist checked leakage and an ML engineer "
        "checked reproducibility. A product lead assessed consent and a hiring manager weighed trade-offs. "
        "I locked 32 independent reviews of eight anonymized solutions before four fresh sessions compared the memos.",
        690,
        size=9.05,
    )
    para(
        693,
        "<b>Evaluation loop.</b> A product review flagged a follow-up question after “Please stop.” I reproduced "
        "the failure, fixed the rule and retested 10 stops and 10 controls in both reply orders. "
        "I also used <b>Harbor</b> to replay earlier evaluations and run consent tests in isolated containers.",
        729,
        size=9.05,
    )
    para(
        732,
        "ChatGPT, Codex and GitHub Copilot assisted with design, code and tests. Codex also supplied blind ratings.",
        747,
        size=9.05,
    )
    c.showPage()
    c.save()
    return buffer.getvalue()


if __name__ == "__main__":
    import nbformat

    submission = Path(__file__).resolve().parents[1] / "submission"
    notebook = nbformat.read(submission / "Sales_Reply_Analysis.ipynb", as_version=4)
    (submission / "Sales_Reply_Reward.pdf").write_bytes(render_memo(notebook.cells))
