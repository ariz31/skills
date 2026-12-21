"""Interview schema, security, rendering, and packaged CLI acceptance."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/core/discovery/interview/scripts/render_interview_html.py"
spec = importlib.util.spec_from_file_location("interview_renderer", SCRIPT)
renderer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(renderer)


def fixture(round_number=1):
    return {
        "project_title": "Classroom planner",
        "vision_summary": "An offline scheduling tool",
        "round_number": round_number,
        "mode_default": "refinement",
        "locked_decisions": [{"id":"old", "section":"Scope", "question":"Offline?", "answer":"Yes"}] if round_number > 1 else [],
        "contradictions_to_resolve": [{"id":"c1", "summary":"Privacy vs sync", "option_a":"Local", "option_b":"Cloud"}] if round_number > 1 else [],
        "sections": [{"id":"ux","title":"UX","description":"Interaction", "questions":[
            {"id":"mobile","prompt":"Mobile?","why_it_matters":"Layout","type":"boolean","required":True},
            {"id":"layout","prompt":"Layout?","why_it_matters":"Navigation","type":"single","required":True,"options":["Cards","List"],"allow_delegate":True,"depends_on":{"question_id":"mobile","equals":True}},
            {"id":"extras","prompt":"Extras?","why_it_matters":"Scope","type":"multi","required":False,"options":["Sync","Export"],"depends_on":{"question_id":"layout","equals":"Cards"}},
            {"id":"budget","prompt":"Budget?","why_it_matters":"Cost","type":"number","required":True,"min":0,"max":100},
            {"id":"notes","prompt":"Notes?","why_it_matters":"Constraints","type":"textarea","required":False},
            {"id":"rating","prompt":"Rating?","why_it_matters":"Priority","type":"range","required":False,"min":0,"max":10,"step":1},
            {"id":"name","prompt":"Name?","why_it_matters":"Identity","type":"text","required":False}
        ]}],
        "conflict_rules":[{"when":[{"q":"extras","value":"Sync"},{"q":"budget","value":0}],"message":"Sync requires a budget"}]
    }


class InterviewTests(unittest.TestCase):
    def test_two_rounds_and_determinism(self):
        one = renderer.render(fixture())
        two = renderer.render(fixture(2))
        self.assertEqual(one, renderer.render(fixture()))
        self.assertNotIn('<details id="locked-drawer">', one)
        self.assertNotIn('<section id="contradictions"', one)
        self.assertIn('<details id="locked-drawer">', two)
        self.assertIn('<section id="contradictions"', two)
        self.assertIn("navigator.clipboard.writeText", two)
        self.assertIn('execCommand("copy")', two)
        self.assertIn("Download .md", two)
        self.assertIn("Project Requirements Brief", two)
        self.assertIn("Let AI Decide", two)
        self.assertIn("contra:", two)
        self.assertIn("Final Acceptance Specification & Master Execution Prompt", two)

    def test_security(self):
        data = fixture()
        hostile = '</ScRiPt><script>alert("XSS")</script>&'
        data["project_title"] = hostile
        data["sections"][0]["questions"][0]["prompt"] = hostile
        page = renderer.render(data)
        self.assertNotIn(hostile, page)
        self.assertNotRegex(page, r"(?i)<(?:script|link)\b[^>]*(?:src|href)\s*=")
        self.assertNotIn(".innerHTML", page)
        blob = re.search(r'<script type="application/json" id="interview-data">(.*?)</script>', page, re.S).group(1)
        self.assertEqual(json.loads(blob), data)
        self.assertNotIn("<", blob)
        self.assertNotIn(">", blob)
        self.assertNotIn("&", blob)

    def test_invalid_rounds(self):
        mutations = [
            lambda d:d.pop("project_title"),
            lambda d:d.update(vision_summary=" "),
            lambda d:d.update(round_number=True),
            lambda d:d.update(mode_default="execute"),
            lambda d:d["sections"][0]["questions"][0].update(type="invalid"),
            lambda d:d["sections"][0]["questions"][1].update(id="mobile"),
            lambda d:d["sections"][0]["questions"][1].update(depends_on={"question_id":"absent","equals":True}),
            lambda d:d["sections"][0]["questions"][0].update(depends_on={"question_id":"layout","equals":"Cards"}),
            lambda d:d["sections"][0]["questions"][1].update(depends_on={"question_id":"mobile","equals":"true"}),
            lambda d:d["sections"][0]["questions"][1].update(options=["Cards","Cards"]),
            lambda d:d["sections"][0]["questions"][3].update(min=101),
            lambda d:d["sections"][0]["questions"][3].update(min=float("inf")),
            lambda d:d["sections"][0]["questions"][3].update(required=1),
            lambda d:d["conflict_rules"][0]["when"][0].update(q="absent"),
            lambda d:d["conflict_rules"][0]["when"][1].update(q="extras",value="Sync"),
        ]
        for mutate in mutations:
            with self.subTest(mutation=mutate):
                d = fixture()
                mutate(d)
                with self.assertRaises(ValueError):
                    renderer.render(d)

    def test_cli_and_source_protection(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            source = root / "round.json"
            for number in (1, 2):
                data = fixture(number)
                source.write_text(json.dumps(data), encoding="utf-8")
                subprocess.run([sys.executable, str(SCRIPT), str(source)], check=True, capture_output=True)
                self.assertEqual((root / f"interview-round-{number}.html").read_text(), renderer.render(data))
            source.write_text("{}", encoding="utf-8")
            out = root / "invalid.html"
            bad = subprocess.run([sys.executable,str(SCRIPT),str(source),"-o",str(out)],capture_output=True)
            self.assertNotEqual(bad.returncode, 0)
            self.assertFalse(out.exists())
            source.write_text(json.dumps(fixture()), encoding="utf-8")
            before = source.read_bytes()
            alias = root / "linked.html"
            alias.hardlink_to(source)
            bad = subprocess.run([sys.executable,str(SCRIPT),str(source),"-o",str(alias)],capture_output=True)
            self.assertNotEqual(bad.returncode, 0)
            self.assertEqual(source.read_bytes(),before)

    def test_standalone_packages(self):
        with tempfile.TemporaryDirectory() as td:
            for platform in ("gemini-task","codex","antigravity","portable"):
                out=Path(td)/platform
                subprocess.run([sys.executable,str(ROOT/"scripts/package_skill.py"),"--skill","interview","--platform",platform,"--bundle-invariants","--output-dir",str(out)],check=True,capture_output=True)
                package=out/"interview"
                m=json.loads((package/"PACKAGE_MANIFEST.json").read_text())
                self.assertEqual(m["version"],"1.1.0")
                self.assertTrue((package/"references/invariants.md").is_file())
                for name,digest in m["files"].items():
                    self.assertEqual(digest,"sha256:"+hashlib.sha256((package/name).read_bytes()).hexdigest())
                self.assertEqual((package/"scripts/render_interview_html.py").read_bytes(),SCRIPT.read_bytes())

    def test_final_audit_invalid_predicates_and_duplicate_keys(self):
        for value in ("", " "):
            data = fixture()
            data["sections"][0]["questions"][2]["depends_on"]["equals"] = value
            with self.assertRaises(ValueError):
                renderer.render(data)
        data = fixture()
        data["sections"][0]["questions"][3]["step"] = 3
        data["conflict_rules"][0]["when"][1]["value"] = 2
        with self.assertRaises(ValueError):
            renderer.render(data)
        data = fixture()
        data["sections"][0]["questions"][3]["max"] = 2**53
        with self.assertRaises(ValueError):
            renderer.render(data)
        with tempfile.TemporaryDirectory() as td:
            source = Path(td) / "round.json"
            source.write_text('{"project_title":"first",'+json.dumps(fixture())[1:], encoding="utf-8")
            result = subprocess.run([sys.executable, str(SCRIPT), str(source)], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("duplicate JSON key", result.stderr)
            self.assertFalse((Path(td) / "interview-round-1.html").exists())
