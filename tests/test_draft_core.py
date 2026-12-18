"""Draft routing, validation and distribution isolation."""
import copy
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from package_skill import stage_skills
from validate_registry import deterministic_route, validate

REGISTRY = json.loads((ROOT / "registry.json").read_text())
DRAFT_VERSIONS = {s["id"]: s["version"] for s in REGISTRY["skills"] if s["status"] == "draft"}
DRAFT_IDS = set(DRAFT_VERSIONS)
EXPECTED = {"geotech", "geodetic", "electrical", "plumbing", "mechanical", "electronics",
            "code-check", "specs", "permit-pack", "cshp"}


class DraftCoreTests(unittest.TestCase):
    def test_draft_routing_is_explicit_and_single_id(self):
        self.assertEqual(EXPECTED, DRAFT_IDS)
        skills = {s["id"]: s for s in REGISTRY["skills"]}
        self.assertTrue(DRAFT_IDS.isdisjoint(deterministic_route("install ariz31/skills", skills)[1]))
        for draft in DRAFT_IDS:
            self.assertNotIn(draft, deterministic_route("@" + draft, skills)[1])
            self.assertEqual(("install", [draft]), deterministic_route("install ariz31/skills --include-drafts " + draft, skills))
            with self.assertRaises(ValueError):
                deterministic_route("install ariz31/skills " + draft, skills)
        for prompt in ("install ariz31/skills --include-drafts", "install ariz31/skills --include-drafts geotech plumbing",
                       "sync ariz31/skills --include-drafts geotech",
                       "install ariz31/skills --include-drafts structural"):
            with self.assertRaises(ValueError):
                deterministic_route(prompt, skills)

    def test_all_named_drafts_stage_deterministically_without_implicit_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            for platform in ("portable", "gemini-task"):
                for skill in sorted(DRAFT_IDS):
                    with self.subTest(platform=platform, skill=skill):
                        payloads = []
                        for run in ("a", "b"):
                            folder = out / platform / run
                            stage_skills(ROOT, REGISTRY, [skill], platform=platform, output_dir=folder,
                                         fmt="zip", include_evals=True, allow_draft=True, revision="test")
                            payloads.append((folder / (skill + "-v" + DRAFT_VERSIONS[skill] + ".zip")).read_bytes())
                        self.assertEqual(*payloads)
                        with ZipFile(io.BytesIO(payloads[0])) as archive:
                            names = archive.namelist()
                            manifest = json.loads(archive.read(next(n for n in names if n.endswith("/PACKAGE_MANIFEST.json"))))
                            self.assertEqual("draft", manifest["status"])
                            self.assertIs(manifest["is_draft"], True)
                            self.assertIs(manifest["allow_implicit_invocation"], False)
                            self.assertIs(manifest["openai_yaml"], False)
                            self.assertFalse(any(n.endswith("/agents/openai.yaml") for n in names))
                            for path, consumers in REGISTRY["policies"]["draft_shared_contracts"].items():
                                if skill in consumers:
                                    self.assertTrue(any(n.endswith("/references/" + Path(path).name) for n in names))

    def test_cli_guards_and_legacy_alias(self):
        with tempfile.TemporaryDirectory() as tmp:
            def cli(*args):
                return subprocess.run([sys.executable, str(ROOT/"scripts/package_skill.py"), "--output-dir", tmp,
                                       "--dry-run", *args], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(0, cli("--skill", "geotech", "--allow-draft").returncode)
            for cmd in (("--all", "--include-drafts"), ("--pack", "ce", "--allow-draft"),
                        ("--skill", "geotech"), ("--skill", "geotech", "--skill", "plumbing", "--include-drafts"),
                        ("--skill", "geotech", "--include-drafts", "--no-include-manifest")):
                self.assertNotEqual(0, cli(*cmd).returncode)
            bulk = cli("--all")
            self.assertEqual(0, bulk.returncode, bulk.stderr)
            self.assertTrue(all('"' + s + '"' not in bulk.stdout for s in DRAFT_IDS))
            explicit_active = cli("--skill", "structural")
            self.assertEqual(0, explicit_active.returncode, explicit_active.stderr)
            self.assertNotIn('"is_draft"', explicit_active.stdout)

    def test_draft_dependencies_do_not_expand_opt_in(self):
        reg = copy.deepcopy(REGISTRY)
        skills = {s["id"]: s for s in reg["skills"]}
        skills["geotech"]["required_dependencies"] = ["structural"]
        self.assertEqual(("install", ["structural", "geotech"]),
                         deterministic_route("install ariz31/skills --include-drafts geotech", skills))
        with tempfile.TemporaryDirectory() as out:
            stage_skills(ROOT, reg, ["structural", "geotech"], output_dir=out,
                         allow_draft=True, dry_run=True, revision="test")
            with self.assertRaises(ValueError):
                stage_skills(ROOT, reg, ["3d", "geotech"], output_dir=out,
                             allow_draft=True, dry_run=True, revision="test")
            skills["geotech"]["required_dependencies"] = ["plumbing"]
            with self.assertRaises(ValueError):
                stage_skills(ROOT, reg, ["geotech"], output_dir=out,
                             allow_draft=True, dry_run=True, revision="test")
            with self.assertRaises(ValueError):
                deterministic_route("install ariz31/skills --include-drafts geotech", skills)

    def test_validator_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "repo"
            shutil.copytree(ROOT, target, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache"))
            (target / "drafts").chmod(0o755)  # Only the disposable fixture is writable.
            bad = copy.deepcopy(REGISTRY)
            skills = {s["id"]: s for s in bad["skills"]}
            skills["geotech"]["triggers"].append("@structural")
            skills["structural"]["optional_dependencies"].append("geotech")
            skills["geotech"]["codex"] = {"allow_implicit_invocation": True}
            skills["cshp"]["path"] = skills["structural"]["path"]
            bad["policies"]["draft_shared_contracts"]["contracts/site_lot.v1.schema.json"].append("nonexistent")
            (target/"drafts"/"stray.md").write_text("# Stray")
            (target/"drafts"/"stray.py").write_text("")
            errors = {x["rule"] for x in validate(target, bad)["errors"]}
            self.assertTrue({"V6", "V10", "V12", "V14", "V15", "V17"} <= errors, errors)


if __name__ == "__main__":
    unittest.main()
