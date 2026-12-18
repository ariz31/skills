"""Executable BIM rebar v1.3 audit fixtures; no renderer dependencies."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT=Path(__file__).resolve().parents[1]/"skills/visualization/3d-modeling/bim/scripts/bim_rebar_audit.py"
SPEC=importlib.util.spec_from_file_location("bim_rebar_audit",SCRIPT)
AUDIT=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


def box(key,kind,center,half,**extra):
    return {"id":key,"kind":kind,"center":center,"half_extents":half,**extra}


def segment(a,b,batch="normal"):
    return {"start":a,"end":b,"batch_id":batch}


def fixture():
    # Beam/Column OBBs meet exactly; the nominal interface is not an exposed
    # concrete face, so a valid spanning bar must pass common-axis union cover.
    return {
        "schema_version":1,"units":"m",
        "batches":[{"id":"normal","mesh_type":"InstancedMesh","normal_pass":True}],
        "hosts":[
            box("beam","beam",[2,0,0],[1.5,.3,.3]),
            box("left","column",[0,0,0],[.5,1,.5]),
            box("right","column",[4,0,0],[.5,1,.5]),
            box("pedestal","pedestal",[10,0,0],[.5,.5,.5]),
            box("short_column","secondary_column",[10,1.5,0],[.3,1,.3]),
        ],
        "bars":[
            {"id":"beam_bar","kind":"primary_beam","diameter":.02,
             "host_ids":["beam","left","right"],
             "segments":[segment([.1,.1,0],[2,.1,0]),segment([2,.1,0],[3.9,.1,0])]},
            {"id":"column_bar","kind":"secondary_column","diameter":.02,
             "host_ids":["pedestal","short_column"],
             "segments":[segment([10,.1,0],[10,2,0])]},
        ],
        "continuity":[
            {"kind":"primary_beam_column","bar_id":"beam_bar","endpoint":"start",
             "target_host_id":"left","target":[.1,.1,0]},
            {"kind":"primary_beam_column","bar_id":"beam_bar","endpoint":"end",
             "target_host_id":"right","target":[3.9,.1,0]},
            {"kind":"secondary_column_pedestal","bar_id":"column_bar","endpoint":"start",
             "target_host_id":"pedestal","target":[10,.1,0]},
        ],
        "voids":[box("remote_opening","slab_opening",[20,0,0],[.5,.5,.5])],
    }


class RebarAuditTests(unittest.TestCase):
    def check(self,raw,key,status="FAIL",**options):
        report=AUDIT.audit(raw,**options)
        check=next(c for c in report["checks"] if c["id"]==key)
        self.assertEqual(check["status"],status,report)
        if status=="FAIL":
            self.assertEqual(report["status"],"FAIL")
            self.assertGreater(check["violation_count"],0)
        return check

    def test_all_six_and_flush_host_union(self):
        report=AUDIT.audit(fixture())
        self.assertEqual(report["status"],"PASS",report)
        self.assertEqual(len(report["checks"]),6)
        self.assertEqual([c["checked"] for c in report["checks"][:3]],[4,2,1])
        self.assertEqual(report["segment_count"],3)
        self.assertEqual(report["normal_pass_batches"],1)

    def test_degenerate_disconnected_and_batch_limit(self):
        raw=fixture()
        raw["bars"][0]["segments"][1]["start"]=[2.2,.1,0]
        raw["bars"][1]["segments"]=[segment([10,.1,0],[10,.1,0])]
        raw["batches"].append({"id":"extra","mesh_type":"Mesh","normal_pass":True})
        check=self.check(raw,"degeneracy_and_batches",max_batches=1)
        messages=[v["message"] for v in check["violations"]]
        self.assertTrue(any("disconnected" in m for m in messages))
        self.assertTrue(any("degenerate" in m for m in messages))
        self.assertTrue(any("batch count" in m for m in messages))
        self.assertTrue(any("not InstancedMesh" in m for m in messages))

    def test_bent_bar_doubles_back(self):
        raw=fixture()
        raw["bars"][0]["segments"]=[segment([.1,.1,0],[2,.1,0]),
                                     segment([2,.1,0],[.1,.1,0]),
                                     segment([.1,.1,0],[3.9,.1,0])]
        self.check(raw,"degeneracy_and_batches")

    def test_missing_anchor_and_anchor_drift(self):
        raw=fixture()
        del raw["continuity"][1]
        raw["continuity"][0]["target"]=[.15,.1,0]
        fail=self.check(raw,"primary_beam_column_continuity")
        self.assertEqual(fail["violation_count"],2)
        raw["continuity"][1]["target"]=[10,.3,0]
        self.check(raw,"secondary_column_pedestal_continuity")

    def test_scoped_anchor_reason_and_bad_target_kind(self):
        raw=fixture()
        raw["bars"][0]["required_anchors"]=["start"]
        del raw["continuity"][1]
        self.assertEqual(AUDIT.audit(raw)["status"],"FAIL")
        raw["bars"][0]["anchor_scope_reason"]="Verified cantilever free end"
        self.assertEqual(AUDIT.audit(raw)["status"],"PASS")
        raw["continuity"][0]["target_host_id"]="beam"
        report=AUDIT.audit(raw)
        self.assertIn("target host",report["error"])

    def test_joint_crossing_and_positive_clearance(self):
        raw=fixture()
        raw["bars"].append({"id":"cross","kind":"other","diameter":.02,
                            "host_ids":["beam"],
                            "segments":[segment([2,.1,-.2],[2,.1,.2])]})
        self.check(raw,"joint_crown_collision")
        raw["bars"][-1]["segments"]=[segment([2,.13,-.2],[2,.13,.2])]
        self.check(raw,"joint_crown_collision",status="PASS")
        self.check(raw,"joint_crown_collision",min_bar_clearance=.015)

    def test_parallel_and_endpoint_segment_distance(self):
        self.assertAlmostEqual(AUDIT.segment_distance((0,0,0),(1,0,0),(0,.2,0),(1,.2,0)),.2)
        self.assertAlmostEqual(AUDIT.segment_distance((0,0,0),(1,0,0),(2,0,0),(3,0,0)),1)
        self.assertAlmostEqual(AUDIT.segment_distance((0,0,0),(1,1,0),(1,0,0),(0,1,0)),0)
        self.assertAlmostEqual(AUDIT.segment_distance((0,0,0),(1,1,0),(1,0,.2),(0,1,.2)),.2)

    def test_rotated_void_exclusion_and_reference_distance(self):
        raw=fixture()
        v=2**-.5
        raw["voids"].append(box("cutout","lintel",[2,.1,0],[.02,.1,.1],
                                axes=[[v,0,v],[0,1,0],[-v,0,v]]))
        self.check(raw,"slab_opening_and_lintel_exclusion")
        obb=AUDIT.read_obb(box("test","lintel",[0,0,0],[1,1,1]),"void")
        self.assertAlmostEqual(AUDIT.segment_box_distance((2,2,0),(3,3,0),obb),2**.5)

    def test_cover_between_disjoint_hosts_and_surface(self):
        raw=fixture()
        raw["hosts"][0]["half_extents"][0]=1.4 # leaves physical void at interfaces
        self.check(raw,"concrete_envelope_and_cover")
        raw=fixture()
        raw["bars"][0]["segments"][0]["end"]=[2,.29,0]
        raw["bars"][0]["segments"][1]["start"]=[2,.29,0]
        self.check(raw,"concrete_envelope_and_cover")

    def test_cover_override_and_rotation(self):
        raw=fixture()
        raw["hosts"].append(box("rotated","misc",[20,0,0],[.6,.2,.2],
                                axes=[[0,0,1],[0,1,0],[-1,0,0]],cover=.04))
        raw["bars"].append({"id":"angled","kind":"other","diameter":.02,"host_ids":["rotated"],
                            "segments":[segment([20,0,-.4],[20,0,.4])]})
        self.check(raw,"concrete_envelope_and_cover",status="PASS")
        raw["bars"][-1]["segments"]=[segment([20,.17,-.4],[20,.17,.4])]
        self.check(raw,"concrete_envelope_and_cover")

    def test_invalid_inputs_fail_closed(self):
        mutations=[
            lambda r:r.update(units="mm"),
            lambda r:r["bars"][0].update(diameter=True),
            lambda r:r["hosts"][0].update(half_extents=[1,0,1]),
            lambda r:r["hosts"][0].update(axes=[[1,0,0],[1,0,0],[0,0,1]]),
            lambda r:r["bars"][0].update(host_ids=["unknown"]),
            lambda r:r["bars"].append(copy.deepcopy(r["bars"][0])),
            lambda r:r["bars"][0]["segments"][0].update(start=[float("inf"),0,0]),
            lambda r:r.update(continuity=None),
        ]
        for mutate in mutations:
            raw=fixture()
            mutate(raw)
            with self.subTest(raw=raw):
                report=AUDIT.audit(raw)
                self.assertEqual(report["status"],"FAIL")
                self.assertIn("error",report)
                self.assertTrue(all(c["status"]=="INVALID" for c in report["checks"]))

    def test_cli_strict_pass_fail_and_nonstrict(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"rebar.json"
            cmd=[sys.executable,str(SCRIPT),"--rebar-json",str(p),"--json"]
            p.write_text(json.dumps(fixture()))
            result=subprocess.run(cmd+["--strict"],capture_output=True,text=True,check=False)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(json.loads(result.stdout)["status"],"PASS")
            raw=fixture()
            del raw["continuity"][0]
            p.write_text(json.dumps(raw))
            for strict in (True,False):
                result=subprocess.run(cmd+(["--strict"] if strict else []),capture_output=True,text=True)
                self.assertEqual(result.returncode,int(strict),result.stderr)
                self.assertEqual(json.loads(result.stdout)["status"],"FAIL")
            for invalid in ('{"x": 1, "x": 2}', '{"x": NaN}', '{"x":'):
                p.write_text(invalid)
                result=subprocess.run(cmd+["--strict"],capture_output=True,text=True)
                self.assertEqual(result.returncode,1,result.stderr)
                self.assertIn("error",json.loads(result.stdout))


if __name__=="__main__":
    unittest.main()
