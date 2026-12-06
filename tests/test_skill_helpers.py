"""Executable behavior checks for new portable helper scripts."""
import importlib.util
import json
from pathlib import Path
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
