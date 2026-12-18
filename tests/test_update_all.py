"""Static skill-contract and package regressions; actual native mutation requires a supported host."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_registry import deterministic_route, is_chatgpt_only


class UpdateAllContractTests(unittest.TestCase):
    def setUp(self):
        self.registry = json.loads((ROOT / "registry.json").read_text())
        self.skills = {s["id"]: s for s in self.registry["skills"]}
        self.entry = self.skills["update-all"]
        self.root = (ROOT / self.entry["path"]).parent

    def test_registration_routes_and_catalog(self):
        self.assertEqual(self.entry["version"], "1.0.0")
        self.assertEqual(self.entry["status"], "active")
        self.assertFalse(self.entry["codex"]["allow_implicit_invocation"])
        self.assertFalse(is_chatgpt_only(self.entry))
        self.assertIn("update-all", self.registry["packs"]["core"]["skills"])
        self.assertIn("update-all", self.registry["policies"]["explicit_only"])
        for key in ("ultra", "ultra-max", "super-ultra-mega-max"):
            self.assertIn("update-all", self.skills[key]["optional_dependencies"])
            self.assertIn("update-all", self.registry["policies"]["contextual_composition"][key])
        for prefix in "@/$":
            self.assertEqual(deterministic_route(prefix + "update-all --dry-run", self.skills), ("execute", ["update-all"]))
            self.assertEqual(deterministic_route(prefix + "update", self.skills), ("execute", ["update"]))
        self.assertEqual(deterministic_route("What does @update-all do?", self.skills), ("ordinary_assistance", []))
        self.assertLessEqual(sum(len(s["id"]) + len(s["description"]) for s in self.skills.values()
                                 if s["status"] == "active" and "codex" in s["platforms"]), 6400)

    def test_safety_contract_and_adapter_parity(self):
        body = (self.root / "SKILL.md").read_text()
        ref = (self.root / "references/sync-safety.md").read_text()
        self.assertLessEqual(len(body.split()), 750)
        self.assertNotIn("\u2013", body)
        self.assertNotIn("\u2014", body)
        for mark in ("Add", "Update (Clean)", "Update (Locally Edited)", "Unchanged", "Excluded", "Local-only",
                     "system:*", "chatgpt-*", "is_draft: true", "--dry-run", "PACKAGE_MANIFEST.json",
                     "without a confirmation pause", "explicit alignment", "both update and update-all last",
                     "read back", "disabled state", "local-only"):
            self.assertIn(mark.lower(), body.lower())
        for mark in ("expected set is exactly files keys plus PACKAGE_MANIFEST.json", "extra/missing files",
                     "unverifiable provenance", "never blindly retry already_exists", "before each write",
                     "freeze", "blocked dependents", "explicitly authorized rollback"):
            self.assertIn(mark.lower(), ref.lower())
        for adapter in self.entry["adapters"].values():
            text = (ROOT / adapter).read_text().lower()
            for token in ("system:*", "manifest", "dry-run", "alignment", "readback", "disabled"):
                self.assertIn(token, text)
        router = (ROOT / "ROUTER.md").read_text()
        self.assertIn("pre-authorizes clean missing installs and unmodified upstream updates only", router)
        self.assertIn("ordinary update", router.lower())
        self.assertIn("no implicit authorization", (ROOT / self.skills["update"]["path"]).read_text())

    def test_host_package_manifest_exact_file_hashes(self):
        for platform in ("gemini-task", "chatgpt-work", "antigravity", "codex", "portable"):
            with self.subTest(platform=platform), tempfile.TemporaryDirectory() as td:
                subprocess.run([sys.executable, str(ROOT / "scripts/package_skill.py"), "--skill", "update-all",
                                "--platform", platform, "--format", "dir", "--output-dir", td],
                               check=True, capture_output=True)
                package = Path(td) / "update-all"
                manifest = json.loads((package / "PACKAGE_MANIFEST.json").read_text())
                self.assertEqual(manifest["id"], "update-all")
                self.assertFalse(manifest.get("is_draft", False))
                self.assertEqual(manifest["source_repo"], "ariz31/skills")
                if platform in ("codex", "portable"):
                    self.assertFalse(manifest["allow_implicit_invocation"])
                self.assertEqual({f.relative_to(package).as_posix() for f in package.rglob("*") if f.is_file()},
                                 set(manifest["files"]) | {"PACKAGE_MANIFEST.json"})
                for name, sha in manifest["files"].items():
                    self.assertEqual("sha256:" + hashlib.sha256((package / name).read_bytes()).hexdigest(), sha)
                self.assertIn("references/sync-safety.md", manifest["files"])
