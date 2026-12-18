"""Regression tests for actual CLI evidence, strict failure and malformed input."""
import importlib.util
import json
import math
import random
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/visualization/3d-modeling/3d/scripts/zfighting_audit.py"
SPEC = importlib.util.spec_from_file_location("zfighting_audit", SCRIPT)
AUDITOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDITOR)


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


    @staticmethod
    def scene(meshes):
        return {"complete": True, "camera": {"near": 0.2, "far": 400,
                "logarithmic_depth_buffer": True}, "meshes": meshes}

    def test_dense_static_cli_auto_chunks_and_detects_overlap(self):
        # 24,318 triangles across distinct groups; the old 20k cap rejected
        # the entire scene. Spread along both X/Z, crossing median boundaries.
        groups = [{"id": "ground-a", "triangles": []}, {"id": "ground-b", "triangles": []}]
        for i in range(24316):
            x, z = 2 * (i % 160), 2 * (i // 160)
            groups[i % 2]["triangles"].append([[x, 0, z], [x+1, 0, z], [x, 0, z+1]])
        # Wide triangles straddle several chunk bounds; neither overlaps ground.
        # The second is near-coplanar in the failing case, then physically revealed.
        a = {"id": "wide-a", "triangles": [[[0, 2, 0], [300, 2, 0], [0, 2, 300]]]}
        b = {"id": "wide-b", "triangles": [[[150, 2.025, 0], [151, 2.025, 0], [150, 2.025, 1]]]}
        with tempfile.TemporaryDirectory() as temp:
            html = Path(temp) / "dense.html"
            for height, verdict in ((2.025, "PASS"), (2.0005, "FAIL")):
                for v in b["triangles"][0]:
                    v[1] = height
                data = self.scene(groups + [a, b])
                html.write_text('<script id="zfight-audit" type="application/json">'+json.dumps(data)+'</script>')
                run = subprocess.run([sys.executable, str(SCRIPT), "--html", str(html), "--strict"],
                                     capture_output=True, text=True, timeout=30)
                result = json.loads(run.stdout)
                self.assertEqual(result["verdict"], verdict, result)
                self.assertEqual(run.returncode, int(verdict == "FAIL"))
                self.assertEqual(result["triangles_checked"], 24318)
                self.assertFalse(result["runtime_visual_verified"])
                if verdict == "FAIL":
                    self.assertEqual(len(result["coplanar_pairs"]), 1)
                    pair = result["coplanar_pairs"][0]
                    self.assertEqual((pair["mesh_a"], pair["mesh_b"]), ("wide-a", "wide-b"))
                    self.assertAlmostEqual(pair["overlap_area_m2"], 0.5)
                    self.assertAlmostEqual(pair["delta_m"], 0.0005)
                    self.assertEqual(pair["severity"], "CRITICAL")

    def test_chunk_boundaries_preserve_exact_area_and_legacy_verdict(self):
        # Force one triangle per leaf so a coplanar pair can only be found by
        # traversing distinct leaves; eps expands bounds in the normal axis.
        # Also ensure tiny nonzero and exact overlap semantics are unchanged.
        for z, expected in ((0, "FAIL"), (0.001, "FAIL"), (0.00101, "PASS"), (0.025, "PASS")):
            a = triangle("a", 0)
            b = {"id": "b", "triangles": [[[0.5,0,z],[1.5,0,z],[0.5,1,z]]]}
            data = self.scene([a, b])
            sweep = AUDITOR.audit(data, 0.001, 0.0001)
            chunk = AUDITOR.audit(data, 0.001, 0.0001, chunk_size=1)
            self.assertEqual(sweep["verdict"], expected)
            self.assertEqual(chunk["verdict"], expected)
            self.assertEqual(chunk["coplanar_pairs"], sweep["coplanar_pairs"])
            if expected == "FAIL":
                self.assertAlmostEqual(chunk["coplanar_pairs"][0]["overlap_area_m2"], 0.125)

    def test_chunked_pair_parity_with_legacy_sweep(self):
        rng = random.Random(1200)
        meshes = []
        for i in range(8):
            tris = []
            for _ in range(10):
                x, y = rng.randrange(8) / 2, rng.randrange(8) / 2
                z = rng.choice((0, 0.0005, 0.025))
                tris.append([[x,y,z], [x+1,y,z], [x,y+1,z]])
            meshes.append({"id": str(i), "triangles": tris})
        data = self.scene(meshes)
        baseline = AUDITOR.audit(data, 0.001, 0.0001)
        def rows(result):
            return {(p["mesh_a"], p["mesh_b"]): p for p in result["coplanar_pairs"]}
        expected = rows(baseline)
        for size in (1, 3, 32, 100):
            actual = AUDITOR.audit(data, 0.001, 0.0001, chunk_size=size)
            self.assertEqual(actual["verdict"], baseline["verdict"])
            self.assertEqual(rows(actual).keys(), expected.keys())
            for key, p in rows(actual).items():
                self.assertAlmostEqual(p["overlap_area_m2"], expected[key]["overlap_area_m2"])
                self.assertAlmostEqual(p["delta_m"], expected[key]["delta_m"])
                self.assertEqual(p["severity"], expected[key]["severity"])

    def test_same_mesh_pairs_excluded_from_comparison_budget(self):
        repeated = triangle("dense", 0)
        repeated["triangles"] *= 1200
        separated = triangle("separated", 0.025)
        data = self.scene([repeated, separated])
        with patch.object(AUDITOR, "MAX_COMPARISONS", 200):
            # Default BVH plus forced legacy sweep both avoid charging disjoint
            # AABBs and same-mesh pairs against the narrow-phase budget.
            result = AUDITOR.audit(data, 0.001, 0.0001)
            self.assertEqual(result["verdict"], "PASS")
            self.assertEqual(result["triangles_checked"], 1201)
            with patch.object(AUDITOR, "AUTO_SPATIAL_THRESHOLD", 2000):
                result = AUDITOR.audit(data, 0.001, 0.0001)
                self.assertEqual(result["verdict"], "PASS")
            # An actual overlapping cross-mesh pair still consumes the budget.
            with patch.object(AUDITOR, "MAX_COMPARISONS", 0):
                with self.assertRaisesRegex(ValueError, "coverage incomplete"):
                    AUDITOR.audit(self.scene([triangle("a", 0), triangle("b", 0)]),
                                  0.001, 0.0001)

    def test_curved_mechanical_30k_scene_audits_cleanly(self):
        # Three coaxial 100-segment cylinders, each 50 bands and two
        # triangles per quad, separated radially by 3 mm.
        def cylinder(name, radius):
            ring = [(radius * math.cos(2 * math.pi * i / 100),
                     radius * math.sin(2 * math.pi * i / 100))
                    for i in range(100)]
            tris = []
            for j in range(50):
                for i in range(100):
                    x, y = ring[i]
                    u, v = ring[(i + 1) % 100]
                    a, b = [x, y, j / 50], [u, v, j / 50]
                    c, d = [x, y, (j + 1) / 50], [u, v, (j + 1) / 50]
                    tris.extend([[a, b, c], [b, d, c]])
            return {"id": name, "triangles": tris}
        groups = [cylinder(str(i), 1 + i * 0.003) for i in range(3)]
        result = AUDITOR.audit(self.scene(groups), 0.001, 0.0001)
        self.assertEqual(result["verdict"], "PASS", result)
        self.assertEqual(result["triangles_checked"], 30000)
        # Inject a true near-coplanar flange overlap away from the cylinders.
        result = AUDITOR.audit(self.scene(groups + [triangle("flange-a", 2),
                                                   triangle("flange-b", 2.0004)]),
                               0.001, 0.0001)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertEqual(result["triangles_checked"], 30002)
        self.assertEqual(len(result["coplanar_pairs"]), 1)
        self.assertEqual(result["coplanar_pairs"][0]["severity"], "CRITICAL")

    def test_dense_limits_fail_closed_and_cli_rejects_bad_chunk_size(self):
        data = self.scene([triangle("a",0), triangle("b",0)])
        with patch.object(AUDITOR, "MAX_TOTAL_TRIANGLES", 1):
            with self.assertRaisesRegex(ValueError, "coverage incomplete"):
                AUDITOR.audit(data, 0.001, 0.0001, chunk_size=1)
        with patch.object(AUDITOR, "MAX_COMPARISONS", 0):
            with self.assertRaisesRegex(ValueError, "coverage incomplete"):
                AUDITOR.audit(data, 0.001, 0.0001, chunk_size=1)
        with patch.object(AUDITOR, "MAX_BROAD_PHASE_CHECKS", 0):
            with self.assertRaisesRegex(ValueError, "coverage incomplete"):
                AUDITOR.audit(data, 0.001, 0.0001, chunk_size=1)
        for size in (0, -1, 20001):
            with self.assertRaises(ValueError):
                AUDITOR.audit(data, 0.001, 0.0001, chunk_size=size)
        self.assertIn(str(AUDITOR.MAX_TOTAL_TRIANGLES), AUDITOR.PROBE)
        self.assertNotIn("++count>20000)", AUDITOR.PROBE)


    def test_runtime_probe_dense_buffer_extraction(self):
        # JavaScript extraction test, not GPU/browser certification.
        # Exercise actual PROBE path with 24,318 buffer triangles, two material
        # groups and transformed world coordinates, then audit its JSON result.
        js = """
const total = 24318;
const material = {visible:true,depthTest:true,transparent:false,depthWrite:true};
const position = {count:total*3};
const vector = { clone() {
  let value;
  return {
    fromBufferAttribute(attr,index) {
      const i=Math.floor(index/3), corner=index%3;
      value=[2*(i%160)+(corner===1?1:0),0,2*Math.floor(i/160)+(corner===2?1:0)];
      return this;
    },
    applyMatrix4(m) {value[0]+=m.tx; return this;},
    toArray(){return value;}
  };
}};
const obj={isMesh:true,layers:{test:()=>true},position:vector,
  matrixWorld:{clone:()=>({tx:2})},uuid:"dense",name:"dense",userData:{},
  material:[material,material],
  geometry:{isBufferGeometry:true,attributes:{position},index:null,
    groups:[{start:0,count:12159*3,materialIndex:0},{start:12159*3,count:12159*3,materialIndex:1}],
    drawRange:{start:0,count:Infinity}}};
global.window={__zfightAuditContext:{scene:{updateMatrixWorld(){},traverseVisible(cb){cb(obj)}},
 camera:{near:.2,far:400,isPerspectiveCamera:true,layers:{}},
 renderer:{capabilities:{logarithmicDepthBuffer:true}}}};
console.log(JSON.stringify((PROBE)()));
""".replace("PROBE", AUDITOR.PROBE)
        run = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=20, check=True)
        data = json.loads(run.stdout)
        self.assertEqual(len(data["meshes"]), 2)
        self.assertEqual(data["meshes"][0]["triangles"][0][0], [2,0,0])
        result = AUDITOR.audit(data, 0.001, 0.0001)
        self.assertEqual(result["triangles_checked"], 24318)
        self.assertEqual(result["verdict"], "PASS", result)
