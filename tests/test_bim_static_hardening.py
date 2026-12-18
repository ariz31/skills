"""Finite-cylinder and OBB clash/positive-clearance regressions (stdlib only)."""
import importlib.util
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = (Path(__file__).resolve().parents[1] / "skills" / "visualization" /
          "3d-modeling" / "bim" / "scripts" / "bim_static_audit.py")
SPEC = importlib.util.spec_from_file_location("bim_static_hardening", SCRIPT)
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)
AXES = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
CLEAN = ("<!doctype html><canvas></canvas><select id='rebar-subfilter'></select>"
         + "".join(f"<input type='radio' name='layer' data-bim-layer='{x}'>" for x in sorted(audit.LAYERS))
         + "".join(f"<button data-bim-xray='{i}'></button>" for i in range(1, 8))
         + "<script>const mesh = new THREE.InstancedMesh(g,m,n); "
           "window.addEventListener('keydown', e => { if (e.altKey && e.key) switchMode(e.key); });</script>")


def box(id_, center, half=(1,1,1), axes=AXES):
    return {"id":id_, "center":list(center), "axes":[list(a) for a in axes], "half_extents":list(half)}


def cylinder(id_, start=(0,0,0), end=(0,0,2), radius=1):
    return {"id":id_, "start":list(start), "end":list(end), "radius":radius}


def O(id_, center, half=(1,1,1), axes=AXES):
    return dict(box(id_,center,half,axes), type="obb")


def C(id_, start=(0,0,0), end=(0,0,2), radius=1):
    return dict(cylinder(id_,start,end,radius), type="cylinder")


class BIMStaticHardening(unittest.TestCase):
    def run_cli(self, clash=None, clearance=None, strict=True):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            viewer = root/"viewer.html"
            viewer.write_text(CLEAN)
            args = [sys.executable, str(SCRIPT), "--html", str(viewer), "--json"]
            if strict:
                args.append("--strict")
            for name, payload in (("clash",clash),("clearance",clearance)):
                if payload is not None:
                    path = root/(name+".json")
                    path.write_text(payload if isinstance(payload,str) else json.dumps(payload))
                    args += ["--"+name+"-json",str(path)]
            result = subprocess.run(args, check=False, capture_output=True, text=True)
            return result.returncode, json.loads(result.stdout)

    def test_mixed_clash_pairs_and_legacy_shape(self):
        beam = box("beam",(0,0,0))
        clear = box("clear",(3,0,0))
        mep = box("duct",(2,0,0))  # face contact counts as clash
        cy = cylinder("pipe",start=(0,0,-2),end=(0,0,2),radius=.2)
        code, report = self.run_cli(clash={"cylinders":[cy],"boxes":[beam,clear],
                                             "mep_boxes":[mep]})
        self.assertEqual(code, 1)
        self.assertEqual(report["clash"]["pairs_checked"],4)
        self.assertEqual(report["clash"]["clashes"],
                         [{"cylinder":"pipe","box":"beam"},
                          {"mep_box":"duct","struct_box":"beam","type":"obb_obb"},
                          {"mep_box":"duct","struct_box":"clear","type":"obb_obb"}])
        code, report = self.run_cli(clash={"cylinders":[cy],"boxes":[beam]})
        self.assertEqual(report["clash"], {"pairs_checked":1,"clashes":[{"cylinder":"pipe","box":"beam"}]})

    def test_obb_only_and_explicit_structure(self):
        code, report = self.run_cli(clash={"mep_boxes":[box("duct",(4,0,0))],
                                          "struct_boxes":[box("beam",(0,0,0))]})
        self.assertEqual(code,0,report)
        self.assertEqual(report["clash"], {"pairs_checked":1,"clashes":[]})

    def test_sat_cross_axis_required(self):
        # Constructed fixture: all six face axes overlap; only an edge cross
        # axis separates the OBBs. A six-axis test would incorrectly clash.
        a = audit.parse_box(box("a",(0,0,0),(1,.3,.4)))
        aa,bb = .30637718056223967,4.323007546300522
        axes = [[math.cos(aa),math.sin(aa),0],
                [-math.sin(aa)*math.cos(bb),math.cos(aa)*math.cos(bb),math.sin(bb)],
                [math.sin(aa)*math.sin(bb),-math.cos(aa)*math.sin(bb),math.cos(bb)]]
        b = audit.parse_box(box("b",(1.539989145564487,.8536100551574672,-.6956196126087537),(1.1,.35,.3),axes))
        ac,ax,ah=a
        bc,bx,bh=b
        for n in (*ax,*bx):
            self.assertLessEqual(abs(audit.dot(audit.sub(bc,ac),n)),
                sum(h*abs(audit.dot(u,n)) for u,h in zip(ax,ah))+
                sum(h*abs(audit.dot(u,n)) for u,h in zip(bx,bh)))
        self.assertFalse(audit.obb_overlaps(a,b))
        self.assertAlmostEqual(audit.obb_to_obb_distance(a,b),.026376445582884656,places=10)
        self.assertAlmostEqual(audit.obb_to_obb_distance(b,a),.026376445582884656,places=10)

    def test_obb_feature_distances_and_contact(self):
        a = audit.parse_box(box("a",(0,0,0)))
        for displacement, expected in (((3,0,0),1),((3,3,0),math.sqrt(2)),((3,3,3),math.sqrt(3)),((2,0,0),0),((1,1,1),0)):
            b = audit.parse_box(box("b",displacement))
            self.assertAlmostEqual(audit.obb_to_obb_distance(a,b),expected,places=12)

    def test_flat_cylinder_not_capsule_and_combined_gap(self):
        cy = audit.parse_cylinder(cylinder("pipe"))
        for center, expected in (((0,0,4),1),((3,0,1),1),((3,0,4),math.sqrt(2)),((2,0,1),0),((0,0,3),0)):
            b = audit.parse_box(box("beam",center))
            self.assertAlmostEqual(audit.cylinder_to_obb_clearance(cy,b),expected,places=12)
        # Near cap beyond a cylinder is clear, regardless of capsule radius.
        b = audit.parse_box(box("beam",(0,0,2.5),(.1,.1,.1)))
        self.assertFalse(audit.overlaps(cy,b))
        self.assertAlmostEqual(audit.cylinder_to_obb_clearance(cy,b),.4,places=12)

    def test_oblique_cylinder_distance_certificate(self):
        # Rotate the box 45 degrees about Y: box center along X, oblique
        # cylinder axis. Closest point has z=1 inside cylinder axial span.
        t=math.sqrt(.5)
        axes=[[t,0,-t],[0,1,0],[t,0,t]]
        cy=audit.parse_cylinder(cylinder("pipe"))
        b=audit.parse_box(box("beam",(4,0,1),(.5,.5,.5),axes))
        lower,upper=audit._cylinder_box_distance_bounds(cy,b)
        expected=3-math.sqrt(.5)
        self.assertAlmostEqual(lower, expected, places=10)
        self.assertAlmostEqual(upper, expected, places=10)
        self.assertLessEqual(lower,upper)
        self.assertLessEqual(upper-lower,8e-12)

    def test_clearance_cli_gate_and_report(self):
        checks = [
            {"id":"exact-obb","min_clearance":1,"a":O("a",(0,0,0)),"b":O("b",(3,0,0))},
            {"id":"exact-cylinder","min_clearance":1,"a":C("c"),"b":O("b",(0,0,4))},
            {"id":"reversed","min_clearance":.2,"a":O("b",(3,0,1)),"b":C("c")},
            {"id":"reported","min_clearance":.1,"measured_clearance":.1},
        ]
        code, result=self.run_cli(clearance={"checks":checks})
        self.assertEqual(code,0,result)
        self.assertEqual(result["clearance"]["pairs_checked"],4)
        self.assertEqual(result["clearance"]["failures"],[])
        self.assertEqual(result["clearance"]["checks"][3]["method"],"reported_measurement")
        checks[1]["min_clearance"]=1.01
        code,result=self.run_cli(clearance={"checks":checks},strict=False)
        self.assertEqual(code,1)
        self.assertEqual([v["id"] for v in result["clearance"]["failures"]],["exact-cylinder"])

    def test_invalid_clearance_fail_closed(self):
        good={"id":"check","min_clearance":.1,"measured_clearance":.2}
        cases=[{"checks":[]},{"checks":[good,good]},
               {"checks":[dict(good,min_clearance=0)]},
               {"checks":[dict(good,min_clearance=True)]},
               {"checks":[dict(good,measured_clearance="0.2")]},
               {"checks":[dict(good,a=O("a",(0,0,0)),b=O("b",(3,0,0)))]},
               {"checks":[{"id":"c","min_clearance":.1,"a":C("a"),"b":C("b")}]},
               {"checks":[{"id":"c","min_clearance":.1,"a":dict(O("a",(0,0,0)),axes=[[1,0,0]]*3),"b":O("b",(3,0,0))}]},
               '{"checks":[{"id":"x","min_clearance":0.1,"measured_clearance":NaN}]}',
               '{"checks":[{"id":"x","min_clearance":0.1,"measured_clearance":0,"measured_clearance":2}]}']
        for case in cases:
            with self.subTest(case=case):
                code, result=self.run_cli(clearance=case,strict=False)
                self.assertEqual(code,1,result)
                self.assertIsNone(result["clearance"])
                self.assertTrue(result["errors"])

    def test_invalid_clash_fail_closed(self):
        a=box("a",(0,0,0))
        b=box("b",(3,0,0))
        cases=[{"mep_boxes":[a],"struct_boxes":[]},
               {"mep_boxes":[a],"struct_boxes":[dict(b,id="a")]},
               {"cylinders":[],"boxes":[a]},
               {"mep_boxes":[dict(a,half_extents=[1,0,1])],"struct_boxes":[b]},
               {"mep_boxes":[a],"struct_boxes":[b],"boxes":[box("unused",(8,0,0))]}]
        for case in cases:
            with self.subTest(case=case):
                code, result=self.run_cli(clash=case)
                self.assertEqual(code,1,result)
                self.assertIsNone(result["clash"])


if __name__ == "__main__":
    unittest.main()
