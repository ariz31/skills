"""Regressions for the BIM/MEPF promotion and draft packaging lifecycle."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class BIMSuitePromotion(unittest.TestCase):
    def test_versions_and_active_catalog(self):
        registry = json.loads((ROOT / "registry.json").read_text())
        entries = {s["id"]: s for s in registry["skills"]}
        active = {s["id"] for s in entries.values() if s["status"] == "active"}
        self.assertEqual(len(active), 54)
        self.assertEqual(len(entries)-len(active), 10)
        self.assertLessEqual(sum(len(i)+len(entries[i]["description"]) for i in active if "codex" in entries[i]["platforms"]), 6400)
        versions = {"bim":"1.3.1","3d":"2.7.1","architecture-walkthrough":"1.3.2","architecture-interior":"1.2.2","render":"1.2.0","structural":"1.3.0"}
        for key, version in versions.items():
            e=entries[key]
            self.assertEqual(e["version"], version)
            self.assertTrue(e["codex"]["allow_implicit_invocation"])
            self.assertLessEqual(len((ROOT/e["path"]).read_text().split()),750)
        names = {Path(x).name for x in entries["bim"]["scripts"]}
        self.assertEqual(names, {"bim_static_audit.py","bim_rebar_audit.py","bim_runtime_qa_template.py"})
        self.assertTrue(entries["architecture-walkthrough"]["scripts"][0].endswith(".mjs"))

    def test_draft_schema_and_manifest(self):
        registry=json.loads((ROOT/"registry.json").read_text())
        entries={s["id"]:s for s in registry["skills"]}
        schema=ROOT/"contracts/mepf_loads.v1.schema.json"
        invariants=ROOT/"docs/INVARIANTS.md"
        self.assertEqual(hashlib.sha256(schema.read_bytes()).hexdigest(),"7464b7bbd216f0bff2a518516964ff564005a3e6bc449c169c78472ba3a07979")
        self.assertEqual(hashlib.sha256(invariants.read_bytes()).hexdigest(),"7e4168ae8568b7cc70fe9886523c11f5d241ba8c621b3e8cf16e96f6e3771d56")
        with tempfile.TemporaryDirectory() as tmp:
            for key in ("mechanical","electrical","plumbing","electronics"):
                self.assertEqual(entries[key]["status"],"draft")
                self.assertEqual(entries[key]["version"],"0.2.0")
                subprocess.run([sys.executable,str(ROOT/"scripts/package_skill.py"),"--skill",key,"--include-drafts","--platform","portable","--bundle-invariants","--format","dir","--output-dir",tmp],check=True,capture_output=True)
                package=Path(tmp)/key
                m=json.loads((package/"PACKAGE_MANIFEST.json").read_text())
                self.assertTrue(m["is_draft"])
                self.assertEqual(m["status"],"draft")
                self.assertEqual(m["version"],"0.2.0")
                self.assertFalse(m["allow_implicit_invocation"])
                self.assertFalse((package/"agents/openai.yaml").exists())
                self.assertEqual((package/"references/mepf_loads.v1.schema.json").read_bytes(),schema.read_bytes())
                self.assertEqual((package/"references/invariants.md").read_bytes(),invariants.read_bytes())
                for path,digest in m["files"].items():
                    self.assertEqual(digest,"sha256:"+hashlib.sha256((package/path).read_bytes()).hexdigest())
