"""Regression tests for actual CLI evidence, strict failure and malformed input."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/visualization/3d-modeling/3d/scripts/zfighting_audit.py"


def triangle(name, z, **kwargs):
    return {"id": name, "triangles": [[[0,0,z],[1,0,z],[0,1,z]]], **kwargs}


class ZFightingTests(unittest.TestCase):
    def test_self_test(self):
        result = subprocess.run([sys.executable, str(SCRIPT), "--self-test"], capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("4 synthetic audit cases passed", result.stdout)

    def test_strict_cli_and_malformed_evidence(self):
        cases = [
            ("coplanar", [triangle("a",0),triangle("b",0)], 0.2,400,1),
            ("near", [triangle("a",0),triangle("b",0.0005)], 0.2,400,1),
            ("revealed", [triangle("a",0),triangle("b",0.025)], 0.2,400,0),
            ("shared object id", [triangle("a",0,object_id="same"),triangle("b",0,object_id="same")],0.2,400,1),
            ("invalid flag", [triangle("a",0,transparent="yes")],0.2,400,1),
            ("invalid camera", [triangle("a",0)],float("nan"),400,1),
            ("ratio overflow", [triangle("a",0)],1e-320,1e308,1),
            ("missing log depth", [triangle("a",0)],0.001,400,1),
            ("empty", [],0.2,400,1),
        ]
        with tempfile.TemporaryDirectory() as temp:
            html, report = Path(temp)/"fixture.html", Path(temp)/"audit.json"
            for name, meshes, near, far, expected in cases:
                with self.subTest(name=name):
                    data = {"complete": True, "camera": {"near": near, "far": far}, "meshes": meshes}
                    html.write_text('<script id="zfight-audit" type="application/json">'+json.dumps(data)+'</script>')
                    run = subprocess.run([sys.executable,str(SCRIPT),"--html",str(html),"--strict","--json-out",str(report)],capture_output=True,text=True,timeout=20)
                    self.assertEqual(run.returncode,expected,run.stdout+run.stderr)
                    result=json.loads(report.read_text())
                    self.assertEqual(result["verdict"],"FAIL" if expected else "PASS")
                    self.assertFalse(result["runtime_visual_verified"])
            html.write_text("<html><body>No evidence</body></html>")
            run=subprocess.run([sys.executable,str(SCRIPT),"--html",str(html),"--strict"],capture_output=True,text=True,timeout=20)
            self.assertEqual(run.returncode,1)
            self.assertEqual(json.loads(run.stdout)["verdict"],"FAIL")
