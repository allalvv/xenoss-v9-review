"""Check the two root guides against the saved analysis, without running a kernel."""

import json
import os
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = "submission/Sales_Reply_Analysis.ipynb"
MEMO = "submission/Sales_Reply_Reward.pdf"
# Each topic needs an explanation and a concrete item readers can inspect.
REQUIRED = {
    "README.md": {
        "One decision in two conversations": ("choose_pair(", "pair_reward(", "```python"),
        "How to read the evidence": ("Section", "VALIDATION.md#"),
        "The decision and the data": ("1,199", "245"),
        "What the agent can learn from a logged reply": ("0.573", "0.522", "Hybrid"),
        "How two replies become one choice": ("contact_stopped", "0.20", "0.05", "False"),
        "Which part of the system earned the wins?": ("62.5", "13/35", "1/8"),
        "What would justify another experiment?": ("100", "95"),
        "Reproduce the analysis": ("--check", "SALES_CSV", "requirements.txt", "run.py"),
    },
    "VALIDATION.md": {
        "Data boundaries": ("1,199", "692"),
        "Reply features and objection matching": ("0.83", "0.08"),
        "Incremental signal from the reply": ("5,000", "+0.037", "−0.050"),
        "Matching sensitivity": ("−10.5", "+8", "47"),
        "Agent and wording transfer": ("190", "0.583"),
        "Forced choices and ranking": ("62.5", "167", "34"),
        "Paired histories": ("35", "126"),
        "Indirect wording": ("advances", "reimbursements"),
        "Policy evidence": ("74", "108"),
        "Contact stops": ("108", "hang up"),
        "Courtesy and other edits": ("336", "161"),
        "Short refusals": ("Please stop", "10"),
        "Decision criteria": ("95", "100"),
        "Reproducibility checks": ("--check", "SHA-256"),
    },
}


class Snapshot:
    """Read the working tree or a specific Git revision."""

    def __init__(self):
        self.revision = os.environ.get("XENOSS_DOCS_REV")
        if self.revision:
            self.files = set(
                self.git("ls-tree", "-r", "-t", "-z", "--name-only", self.revision).split("\0")
            )

    @staticmethod
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf-8")

    def read_bytes(self, path):
        if self.revision:
            return subprocess.check_output(["git", "show", f"{self.revision}:{path}"], cwd=ROOT)
        return (ROOT / path).read_bytes()

    def read(self, path):
        if self.revision:
            return self.git("show", f"{self.revision}:{path}")
        return (ROOT / path).read_text(encoding="utf-8")

    def exists(self, path):
        if self.revision:
            return path.rstrip("/") in self.files
        target = (ROOT / path).resolve()
        return target.is_relative_to(ROOT) and target.exists()


def slug(heading):
    return re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-")


def sections(text):
    return dict(re.findall(r"^## (.+?)\n(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL))


def contents(text):
    return re.findall(r"^ *- \[([^\]]+)\]\(#([^)]+)\)", text.split("\n## ", 1)[0], re.MULTILINE)


def table_row(section, label):
    rows = [
        [s.strip() for s in line.strip("|").split("|")]
        for line in section.splitlines()
        if line.startswith("|")
    ]
    matches = [row[1:] for row in rows if row[0] == label]
    if len(matches) != 1:
        raise AssertionError(f"Expected one row for {label!r}, found {len(matches)}")
    return matches[0]


class DocumentationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = Snapshot()
        cls.docs = {name: cls.snapshot.read(name) for name in REQUIRED}
        nb = json.loads(cls.snapshot.read(NOTEBOOK))
        cls.markdown = "\n".join(
            "".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "markdown"
        )
        cls.cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
        cls.output = "\n".join("".join(o.get("text", [])) for c in cls.cells for o in c["outputs"])

    def test_submission_disclosure(self):
        # Read the actual artifacts. A correct template alone cannot catch a stale export.
        self.assertIsNotNone(
            shutil.which("pdftotext"), "Install Poppler to check the submitted PDF"
        )
        raw = subprocess.check_output(
            ["pdftotext", "-layout", "-enc", "UTF-8", "-", "-"],
            input=self.snapshot.read_bytes(MEMO),
        ).decode("utf-8")
        pages = [" ".join(page.split()) for page in raw.split("\f") if page.strip()]
        self.assertEqual(len(pages), 2, "The assignment allows two pages")
        heading = "Tools & AI Assistance"
        for name, text in [
            (MEMO, pages[1]),
            (NOTEBOOK, self.markdown),
            ("README.md", self.docs["README.md"]),
        ]:
            with self.subTest(file=name):
                self.assertIn(heading, text)
                disclosure = text.split(heading)[-1].split("\n## ")[0]
                if name == MEMO:
                    self.assertTrue(disclosure.strip().startswith("Nora Intelligence System"))
                    self.assertNotIn("ChatGPT", disclosure)
                    self.assertNotIn("DeepSeek Flash", disclosure)
                else:
                    self.assertIn("ChatGPT", disclosure)
                    self.assertIn("DeepSeek Flash", disclosure)
                    self.assertIn("Copilot", disclosure)
                for label in (
                    "Codex",
                    "Nora Intelligence System",
                    "Hugging Face",
                    "MiniLM",
                    "DeBERTa",
                    "Harbor",
                ):
                    self.assertIn(label, disclosure, f"Missing {label} attribution in {name}")
        for label in (
            "R(a",
            "training mask",
            "0.20",
            "0.05",
            "game the reward",
            "161 of 167",
            "336 edits",
        ):
            self.assertIn(label, pages[0])
        for label in (
            "0.573",
            "+0.037",
            "22/24",
            "1/8",
            "Week 1",
            "Week 2",
            "95/100",
            "my existing RAG/Agent Harness",
            "isolated containers",
            "Multi-agent coordination",
            "specialist teams across Codex, GitHub Copilot and OpenDesign Cloud",
            "coordinator assigned work in parallel",
            "Codex to coordinate the teams",
            "senior data scientist checked for leakage",
            "ML engineer assessed reproducibility",
            "product lead examined buyer consent and reward gaming",
            "hiring manager weighed design trade-offs",
            "Evaluation loop with Harbor",
            "review judge to verify citations and recalculate rubric totals",
            "regression tests for a consent judge",
            "permission to send pricing did not override a refusal to activate an account",
            "knowledge backbone for engineering best practices",
            "route tasks to models based on quality and cost",
        ):
            self.assertIn(label, pages[1])
        panel = pages[1].split("Multi-agent coordination.", 1)[1]
        self.assertNotRegex(panel, r"(?i)\d|\bfour\b")
        self.assertEqual(panel.count("Harbor"), 1)
        self.assertNotIn("Blind review panel.", panel)
        loop = panel.split("Evaluation loop with Harbor.", 1)[1]
        self.assertIn("blind panel of AI judges", loop)
        for role in ("senior data scientist", "ML engineer", "product lead", "hiring manager",
                     "review judge", "consent judge"):
            self.assertIn(role, loop)
        self.assertEqual(panel.count("OpenDesign Cloud"), 1)
        self.assertNotIn("Engineering support.", pages[1])
        self.assertNotIn("### The proposed reward", self.markdown)
        self.assertIn("### The pair reward and training mask", self.markdown)

    def test_complete_indexes_and_sections(self):
        for name, text in self.docs.items():
            body = sections(text)
            headings = re.findall(r"^#{2,3} (.+)$", text, re.MULTILINE)
            with self.subTest(file=name, check="contents"):
                self.assertIn("**Contents**", text)
                self.assertEqual(contents(text), [(h, slug(h)) for h in headings])
                self.assertEqual(len(set(map(slug, headings))), len(headings))
            for heading, evidence in REQUIRED[name].items():
                with self.subTest(file=name, heading=heading):
                    self.assertTrue(heading in body, f"Restore {heading} in {name}")
                    part = body[heading]
                    for item in evidence:
                        self.assertIn(item, part)
                    prose = re.sub(r"```.*?```", "", part, flags=re.DOTALL)
                    prose = re.sub(r"^[|#].*$", "", prose, flags=re.MULTILINE)
                    self.assertGreaterEqual(len(prose.split()), 30, "Missing explanation")

    def test_local_links_and_navigation(self):
        for name, text in self.docs.items():
            other = next(f for f in self.docs if f != name)
            links = re.findall(r"\[[^\]]+\]\(([^)]+)\)", text)
            for target in [MEMO, NOTEBOOK, other]:
                self.assertIn(target, links, name)
            self.assertTrue(any(link.startswith(other + "#") for link in links), name)
            for link in links:
                if link.startswith(("https://", "http://")):
                    continue
                with self.subTest(file=name, link=link):
                    path, _, fragment = link.partition("#")
                    target = path or name
                    self.assertTrue(self.snapshot.exists(target), link)
                    if fragment:
                        source = (
                            self.docs[target] if target in self.docs else self.snapshot.read(target)
                        )
                        titles = re.findall(r"^#+ (.+)$", source, re.MULTILINE)
                        self.assertIn(fragment, list(map(slug, titles)))

    def test_reproduction_and_evidence_index(self):
        text = self.docs["README.md"]
        index = sections(text).get("How to read the evidence", "")
        ranges = re.findall(r"cells (\d+)–(\d+)|cell (\d+)", index)
        covered = [
            i for start, end, one in ranges for i in range(int(start or one), int(end or one) + 1)
        ]
        self.assertEqual(covered, list(range(1, len(self.cells) + 1)))
        for command in ("run.py --check", "_eval.test_documentation", "_eval/test_runner.py"):
            self.assertIn(command, text)

    def test_saved_evidence(self):
        validation = sections(self.docs["VALIDATION.md"])
        self.assertTrue(
            set(REQUIRED["VALIDATION.md"]) <= validation.keys(), "Missing validation sections"
        )
        digest = re.search(r"Input SHA256 ([0-9a-f]{64})", self.output).group(1)
        self.assertIn(digest, validation["Reproducibility checks"])
        for label in ("Earlier prevalence", "Five flags", "History", "History + flags"):
            numbers = re.search(
                r"^" + re.escape(label) + r" +([\d.]+) +([\d.]+) +([\d.]+) *$",
                self.output,
                re.MULTILINE,
            ).groups()
            self.assertEqual(
                table_row(validation["Incremental signal from the reply"], label),
                list(numbers),
                label,
            )
        # Compare counts, including abstentions and paired reversals, in both guides.
        for method in ("Signup policy", "Whole turn", "Clause only", "Proposed"):
            runs = re.findall(
                r"^" + method + r" +correct +(\d+) held +(\d+) both directions +(\d+)",
                self.output,
                re.MULTILINE,
            )
            self.assertEqual(len(runs), 2)
            for name, heading in [
                ("README.md", "Which part of the system earned the wins?"),
                ("VALIDATION.md", "Paired histories"),
            ]:
                self.assertEqual(
                    table_row(sections(self.docs[name])[heading], method),
                    list(runs[0] + runs[1]),
                    method,
                )
        for method in ("Signup", "Clause only", "Proposed"):
            hit, held, ambiguous, both = map(
                int,
                re.search(
                    r"^" + method + r" \{'correct': (\d+), 'held': (\d+), 'ambiguous held': (\d+)\}"
                    r" both directions (\d+) of 4",
                    self.output,
                    re.MULTILINE,
                ).groups(),
            )
            self.assertEqual(
                table_row(validation["Indirect wording"], method),
                list(map(str, (hit, 8 - hit - held, held, both, ambiguous))),
                method,
            )


if __name__ == "__main__":
    unittest.main()
