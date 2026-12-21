"""Executable behavior checks for new portable helper scripts."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
REG=json.loads((ROOT/"registry.json").read_text(encoding="utf-8"))
def load(skill):
    path=ROOT/next(s["scripts"][0] for s in REG["skills"] if s["id"]==skill)
    spec=importlib.util.spec_from_file_location(skill.replace("-","_"),path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
class HelperTests(unittest.TestCase):
    def test_quiz(self):
        m=load("zip-present")
        d={"items":[{"id":"Q1","stem":"Test","options":["one","two","three words here"],"answer_index":2}]}
        self.assertEqual(m.audit(d)["flags"][0]["reason"],"answer length outlier")
        d["items"][0]["answer_index"]=4
        with self.assertRaises(ValueError): m.audit(d)
    def test_quiz_html_scan_clean_and_manifest_cli(self):
        script = load("zip-present").__file__
        clean = """<!doctype html><main data-answer-format="choice" data-choice="A">
          <p>Answer the question.</p><!-- keyboard guidance -->
          <script>const keyboard = {keydown: true, keyup: true, keypress: false};
          const keyCode = 13; const correct_answer_style = {opacity: 1};</script>
        </main>"""
        with tempfile.TemporaryDirectory() as td:
            html = Path(td) / "student file.html"
            manifest = Path(td) / "private.json"
            html.write_text(clean, encoding="utf-8")
            manifest.write_text(json.dumps({"items": [
                {"id": "Q1", "stem": "Test", "options": ["one", "two"], "answer_index": 1}
            ]}), encoding="utf-8")
            scan = [sys.executable, script, "--check-html", str(html)]
            alone = subprocess.run(scan, capture_output=True, text=True)
            self.assertEqual(alone.returncode, 0, alone.stderr)
            self.assertIn("PASS: zero answer leakage detected", alone.stdout)
            combined = subprocess.run(scan + ["--manifest", str(manifest)], capture_output=True, text=True)
            self.assertEqual(combined.returncode, 0, combined.stderr)
            self.assertIn("Manifest audit: 1 items, 0 flags", combined.stdout)
            self.assertNotIn("answer_distribution", combined.stdout)
            legacy = subprocess.run([sys.executable, script, "--audit", str(manifest)],
                                    capture_output=True, text=True)
            self.assertEqual(legacy.returncode, 0, legacy.stderr)
            self.assertEqual(json.loads(legacy.stdout)["items"], 1)
            manifest.write_text("{}", encoding="utf-8")
            invalid = subprocess.run(scan + ["--manifest", str(manifest)], capture_output=True, text=True)
            self.assertEqual(invalid.returncode, 1)
            self.assertNotIn("PASS", invalid.stdout)

    def test_quiz_html_scan_rejects_signatures(self):
        m = load("zip-present")
        for marker, html in {
            "data-answer": '<div DATA-ANSWER = "SECRET"></div>',
            "data-correct": '<input data-correct/>',
            "data-solution": "<option data-solution='SECRET'>text</option>",
            "answer_index": '<script type="application/json">{"answer_index":2}</script>',
            "correct_index": "<script>const bank = {'correct_index' : 1};</script>",
            "correct_answer": "<script>const q = {correct_answer: 'SECRET'};</script>",
            "instructor_notes": '<main data-payload="{&quot;instructor_notes&quot;:&quot;SECRET&quot;}"></main>',
            "rationale": '<button onclick="show({rationale: 1})">Next</button>',
            "comment answer": '<!--\nANSWER = SECRET -->',
            "comment key:": '<!-- KEY: SECRET -->',
            "comment solution": '<!-- SOLUTION SECRET -->',
        }.items():
            with self.subTest(marker=marker):
                findings = m.check_html(html)
                self.assertEqual(len(findings), 1, findings)
                self.assertIn(marker, findings[0])
                self.assertNotIn("SECRET", findings[0])
        from html import escape

        leaked = '<div data-answer="SECRET"></div>'
        clean = '<p>Question only</p>'
        for _ in range(2):
            leaked = '<iframe srcdoc="' + escape(leaked, quote=True) + '"></iframe>'
            clean = '<iframe srcdoc="' + escape(clean, quote=True) + '"></iframe>'
        (finding,) = m.check_html(leaked)
        self.assertIn("srcdoc", finding)
        self.assertIn("data-answer", finding)
        self.assertNotIn("SECRET", finding)
        self.assertEqual(m.check_html(clean), [])
        for html in ("", "<script>const q = {correct_answer: 1}", "<script/>"):
            with self.subTest(malformed=html), self.assertRaises(ValueError):
                m.check_html(html)
        with tempfile.TemporaryDirectory() as td:
            html = Path(td) / "student.html"
            html.write_text("<div data-correct='SECRET'></div>", encoding="utf-8")
            result = subprocess.run([sys.executable, m.__file__, "--check-html", str(html)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("FAIL: answer leakage detected at line 1: attribute data-correct", result.stderr)
            self.assertNotIn("SECRET", result.stderr)

    def test_citations(self):
        m=load("lit-review")
        d={"counts":{"identified":3,"duplicates":1,"screened":2,"screen_excluded":1,"sought":1,"unavailable":0,"assessed":1,"fulltext_excluded":0,"included":1},
           "citations":[{"id":"R1","tier":"USER-SUPPLIED","source_location":"provided manuscript"}]}
        self.assertFalse(m.check(d)["doi_resolution_verified"])
        d["counts"]["included"]=2
        with self.assertRaises(ValueError): m.check(d)
    def test_manuscript(self):
        m=load("manuscript")
        results={"results":[{"id":"R1","value":"1.235","decimals":2,"unit":"kN","source":"fixture"}]}
        claims={"claims":[{"result_id":"R1","location":"Abstract","displayed":"1.24","unit":"kN"}]}
        self.assertEqual(m.reconcile(results,claims)["matched_occurrences"],1)
        claims["claims"][0]["displayed"]="1.23"
        with self.assertRaises(ValueError): m.reconcile(results,claims)
    def test_estimate(self):
        m=load("estimate")
        d={"vat_rate":"0.12","lines":[{"id":"A","kind":"material","quantity":"3","rate":"20","waste_fraction":"0.1","purchase_quantity":"5","purchase_basis":"pack","amount":"100","taxable":True}],
           "bom":[{"purchase_quantity":"5","rate":"20"}],"summary":{"direct":"100","materials":"100","indirects":"0","vat":"12","total":"112"}}
        self.assertEqual(m.reconcile(d)["totals"]["total"],"112.00")
        no_rate=dict(d); no_rate.pop("vat_rate")
        with self.assertRaises(ValueError): m.reconcile(no_rate)
        d["bom"][0]["amount"]="99"
        with self.assertRaises(ValueError): m.reconcile(d)
        d["bom"][0]["amount"]="100"
        d["lines"][0]["waste_fraction"]="1"
        with self.assertRaises(ValueError): m.reconcile(d)
        d["lines"][0]["waste_fraction"]="0.1"
        d["summary"]["total"]="111"
        with self.assertRaises(ValueError): m.reconcile(d)
    def test_profile(self):
        m=load("analyze")
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"sample.csv";p.write_text("x,y\n1,a\n1,a\n3,\n",encoding="utf-8")
            d=m.profile(p)
            self.assertEqual(d["row_count"],3)
            self.assertEqual(d["duplicate_rows"],1)
            self.assertEqual(d["columns"][1]["missing"],1)
            self.assertEqual(d,m.profile(p))
            p.write_text("x,y\n1\n",encoding="utf-8")
            with self.assertRaises(ValueError): m.profile(p)

    def test_helper_regressions(self):
        citation=load("lit-review")
        counts={"identified":1,"duplicates":0,"screened":1,"screen_excluded":0,"sought":1,"unavailable":0,"assessed":1,"fulltext_excluded":0,"included":1}
        row={"id":"R1","tier":"USER-SUPPLIED","doi":None,"source_location":"provided"}
        self.assertEqual(citation.check({"counts":counts,"citations":[row]})["included"],1)
        row["doi"]="http://dx.doi.org/10.1000/example"
        self.assertEqual(citation.check({"counts":counts,"citations":[row]})["included"],1)
        manuscript=load("manuscript")
        results={"results":[{"id":"R1","value":"1.20","decimals":2,"unit":"kN","source":"fixture"},{"id":"R2","value":"2.30","decimals":2,"unit":"kN","source":"fixture"}]}
        claims={"claims":[{"result_id":"R1","location":"Abstract","displayed":"1.20","unit":"kN"},{"result_id":"R2","location":"Abstract","displayed":"2.30","unit":"kN"}]}
        self.assertEqual(manuscript.reconcile(results,claims)["matched_occurrences"],2)
        claims["claims"][0]["displayed"]="1.2"
        with self.assertRaises(ValueError): manuscript.reconcile(results,claims)
        with self.assertRaises(ValueError): manuscript.reconcile({"results":[]},{"claims":[]})
        quiz=load("zip-present")
        item={"id":1,"stem":"Sample","options":["one","one"],"answer_index":0}
        with self.assertRaises(ValueError): quiz.shade({"items":[item]},Path("missing.png"),Path("output.png"))
        with self.assertRaises(ValueError): quiz.audit({"items":[item,dict(item,id="1")]})
        with self.assertRaises(ValueError): quiz.audit({"items":[dict(item,stem=None)]})
        profile=load("analyze")
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"sample.csv"
            p.write_text("x, x \\n1,2\\n".replace("\\n","\n"))
            with self.assertRaises(ValueError): profile.profile(p)
            p.write_text("x\n1\nNaN\n3\n")
            self.assertEqual(profile.profile(p)["columns"][0]["missing"],1)
            p.write_text("x\ntext\nInf\n")
            with self.assertRaises(ValueError): profile.profile(p)

    @unittest.skipUnless(importlib.util.find_spec("PIL"), "Pillow not installed")
    def test_overlay_full_frame_and_font(self):
        from PIL import Image
        m=load("count")
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            source=root/"source.png"
            output=root/"overlay.png"
            Image.new("RGB",(160,120),"white").save(source)
            manifest={"markers":[{"id":1,"x":80,"y":60,"box":[0,0,160,120]}]}
            result=m.render(source,manifest,output)
            self.assertEqual(result["total"],1)
            self.assertTrue(result["truetype_loaded"])
            self.assertTrue(output.is_file())
            with self.assertRaises(ValueError):
                m.render(source,manifest,output,root/"missing.ttf")

    @unittest.skipUnless(importlib.util.find_spec("cv2") and importlib.util.find_spec("numpy"), "OpenCV/NumPy not installed")
    def test_calibrated_shading(self):
        import contextlib
        import io
        import cv2
        import numpy as np
        m=load("zip-present")
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            source=root/"sheet.png"
            output=root/"key.png"
            self.assertTrue(cv2.imwrite(str(source),np.full((80,120),255,dtype=np.uint8)))
            data={"items":[{"id":"Q1","stem":"Select answer","options":["one","two"],"answer_index":1}],
                "bubbles":{"Q1":[{"x":30,"y":40,"r":6},{"x":90,"y":40,"r":6}]}}
            stdout=io.StringIO()
            with contextlib.redirect_stdout(stdout):
                self.assertEqual(m.shade(data,source,output),0)
            shaded=cv2.imread(str(output),cv2.IMREAD_GRAYSCALE)
            self.assertEqual(int(shaded[40,30]),255)
            self.assertEqual(int(shaded[40,90]),0)
            self.assertEqual(json.loads(stdout.getvalue())["audit_flags"],[])
            data["items"][0]["options"]=["one","one"]
            with self.assertRaises(ValueError): m.shade(data,source,output)
            stdout=io.StringIO()
            with contextlib.redirect_stdout(stdout):
                self.assertEqual(m.shade(data,source,output,allow_audit_flags=True),0)
            self.assertTrue(json.loads(stdout.getvalue())["audit_flags"])

    def test_fixed_fee_tax_reconciliation(self):
        m=load("estimate")
        data={"vat_rate":"0.12","lines":[{"id":"A","kind":"material","quantity":"3","rate":"20","waste_fraction":"0.1","purchase_quantity":"5","purchase_basis":"pack","amount":"100","taxable":True}],
              "bom":[{"purchase_quantity":"5","rate":"20","amount":"100"}],
              "permits":[{"id":"P1","basis_description":"Permit fee","amount":"50","taxable":False}],
              "pass_through":[{"id":"P2","description":"Separate documented fee","amount":"10","taxable":True}],
              "summary":{"direct":"100","materials":"100","indirects":"0","permits":"50","pass_through":"10","taxable":"110","exempt":"50","vat":"13.20","total":"173.20"}}
        result=m.reconcile(data)
        self.assertEqual(result["totals"]["total"],"173.20")
        self.assertEqual(result["totals"]["exempt"],"50.00")
        data["pass_through"][0]["id"]="P1"
        with self.assertRaises(ValueError): m.reconcile(data)
