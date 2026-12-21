"""Promote a disposable registered draft without writing to the test checkout."""
import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/promote_draft.py"
sys.path.insert(0, str(SCRIPT.parent))
import promote_draft as promotion
from validate_registry import frontmatter


class DraftPromotionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temp.name)
        for name in ("skills", "drafts", "platforms", "evaluations", "tests", "docs", "contracts", "scripts"):
            source = ROOT / name
            shutil.copytree(source, cls.root / name, copy_function=shutil.copyfile,
                            ignore=shutil.ignore_patterns("__pycache__"))
        for directory in cls.root.rglob("*"):
            if directory.is_dir():
                directory.chmod(0o755)  # copytree preserves source directory modes.
        for name in ("registry.json", "ROUTER.md", "README.md", "CHANGELOG.md"):
            shutil.copyfile(ROOT / name, cls.root / name)
        # A made-up promotion needs headroom in this disposable fixture even
        # when the real registry is near the production cap. Keep the real
        # validator and cap; shorten only a fixture skill's discovery copy.
        registry = cls.root / "registry.json"
        data = json.loads(registry.read_bytes())
        fixture = next(entry for entry in data["skills"] if entry["id"] == "concise")
        skill = cls.root / fixture["path"]
        original_description = fixture["description"]
        fixture["description"] = "Brief chat."
        body = skill.read_text(encoding="utf-8")
        original_line = f"description: {original_description}\n"
        assert original_line in body
        skill.write_text(body.replace(original_line, "description: Brief chat.\n", 1), encoding="utf-8")
        registry.write_text(json.dumps(data), encoding="utf-8")
        cls.fixture_registry = registry.read_bytes()


    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def setUp(self):
        self.registry = self.root / "registry.json"
        self.base_registry = self.fixture_registry
        self.matrix = self.root / promotion.MATRIX
        self.base_matrix = (ROOT / promotion.MATRIX).read_bytes()
        self.registry.write_bytes(self.base_registry)
        self.matrix.write_bytes(self.base_matrix)
        self.source = self.root / "drafts/civil-engineering/zz-probe"
        self.target = self.root / "skills/civil-engineering/geotechnical/zz-probe"
        self.source.mkdir(parents=True)
        (self.source / "SKILL.md").write_text("---\nname: zz-probe\ndescription: Prepare a small sample.\n---\n\n# Probe\n\nEvidence only.\n", encoding="utf-8")
        mod = json.loads(self.base_registry)
        mod["skills"].append(dict(id="zz-probe", name="Probe", version="0.1.0", status="draft",
                                  category="civil-engineering", subcategory="geotechnical",
                                  path="drafts/civil-engineering/zz-probe/SKILL.md",
                                  description="Prepare a small sample.", triggers=["@zz-probe", "/zz-probe", "$zz-probe"],
                                  tags=["test"], outputs=["markdown"], required_dependencies=[],
                                  optional_dependencies=[], capabilities={"preferred": [], "fallback": "Report missing evidence."},
                                  platforms=["gemini-task", "codex"], references=[], adapters={}))
        self.projected_catalog = sum(len(e["id"]) + len(frontmatter((self.root / e["path"]).read_text(encoding="utf-8"))["description"].strip())
                                     for e in mod["skills"]
                                     if "codex" in e["platforms"] and (e["status"] == "active" or e["id"] == "zz-probe"))
        self.assertLessEqual(self.projected_catalog, promotion.CAP)
        self.registry.write_text(json.dumps(mod), encoding="utf-8")
        self.before = self.registry.read_bytes()

    def tearDown(self):
        for path in (self.source, self.target):
            if path.exists():
                shutil.rmtree(path)

    def args(self, *extra):
        return ["--id", "zz-probe", "--pack", "ce", "--root", str(self.root), *extra]

    def run_cli(self, *extra):
        return subprocess.run([sys.executable, str(SCRIPT), *self.args(*extra)], capture_output=True, text=True)

    def test_help_and_read_only_dry_run(self):
        self.assertIn("usage", subprocess.check_output([sys.executable, str(SCRIPT), "--help"], text=True))
        self.assertEqual(SCRIPT.stat().st_mode & 0o555, 0o555)
        self.assertEqual(SCRIPT.stat().st_mode & 0o022, 0)
        for p in (self.root, self.source, self.registry):
            p.chmod(p.stat().st_mode & ~0o222)
        try:
            result = self.run_cli("--dry-run", "--format", "json")
        finally:
            for p in (self.root, self.source, self.registry):
                p.chmod(p.stat().st_mode | 0o200)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(json.loads(result.stdout)["dry_run"])
        self.assertEqual(self.registry.read_bytes(), self.before)
        self.assertFalse(self.target.exists())

    def test_activation_metadata_and_package(self):
        result = self.run_cli("--version", "1.0.0")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.source.exists())
        self.assertTrue((self.target / "evaluations/SCENARIOS.md").is_file())
        self.assertTrue((self.target / "agents/openai.yaml").is_file())
        self.assertIn("| `zz-probe` |", self.matrix.read_text())
        entry = next(s for s in json.loads(self.registry.read_bytes())["skills"] if s["id"] == "zz-probe")
        self.assertEqual((entry["status"], entry["version"]), ("active", "1.0.0"))
        activated = (self.target / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("](evaluations/SCENARIOS.md)", activated)
        self.assertIn("](adapters/gemini-task.md)", activated)
        with tempfile.TemporaryDirectory() as out:
            pkg = subprocess.run([sys.executable, str(self.root / "scripts/package_skill.py"), "--skill", "zz-probe",
                                  "--registry", str(self.registry), "--platform", "portable", "--output-dir", out], capture_output=True, text=True)
            self.assertEqual(pkg.returncode, 0, pkg.stderr)

    def test_catalog_refusal(self):
        result = self.run_cli("--max-catalog-chars", str(self.projected_catalog - 1))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("1 chars over budget", result.stderr)
        self.assertEqual(self.registry.read_bytes(), self.before)
        self.assertTrue(self.source.is_dir())
        self.assertFalse(self.target.exists())

    def test_live_validation_failure_rolls_back(self):
        check = promotion.check
        def fail_live(root, data, cap):
            if root == self.root:
                raise ValueError("simulated live validation failure")
            return check(root, data, cap)
        with mock.patch.object(promotion, "check", side_effect=fail_live), contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(promotion.main(self.args()), 1)
        self.assertIn("simulated live validation failure", err.getvalue())
        self.assertEqual(self.registry.read_bytes(), self.before)
        self.assertEqual(self.matrix.read_bytes(), self.base_matrix)
        self.assertTrue((self.source / "SKILL.md").is_file())
        self.assertFalse(self.target.exists())
        self.assertFalse((self.root / ".draft-promotion-journal").exists())
