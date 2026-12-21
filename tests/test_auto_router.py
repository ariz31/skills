"""Exercise Auto's real read-only CLI entry points."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
AUTO = ROOT / "skills/orchestration/auto"


class AutoRouterTests(unittest.TestCase):
    def invoke(self, script, *args, package=AUTO, code=0):
        result = subprocess.run([sys.executable, str(package / "scripts" / script), *args, "--json"],
                                text=True, capture_output=True, check=False)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return json.loads(result.stdout)

    def recommend(self, prompt, *args, **kwargs):
        return self.invoke("recommend_stack.py", "--prompt", prompt, *args, **kwargs)

    def test_rush_precedes_flagship(self):
        r = self.recommend("Quick flagship zero-defect 3D prototype ASAP")
        self.assertEqual(r["mode"], "fast")
        self.assertEqual(r["stack"], ["ask", "fast", "3d"])

    def test_minima_excludes_fast_and_optional_audits(self):
        self.assertEqual(self.recommend("Quick 3D with no subagents")["stack"], ["ask", "minima", "3d"])

    def test_flagship_android(self):
        r = self.recommend("Build a flagship zero-defect Android game APK")
        self.assertEqual(r["stack"], ["interview", "ultra-max", "android", "infinite"])
        self.assertEqual(r["selection"], "flagship")

    def test_highest_flagship(self):
        self.assertIn("super-ultra-mega-max", self.recommend("Maximum rigor flagship 3D viewer")["stack"])

    def test_explicit_pin_beats_rush(self):
        r = self.recommend("Quick @max 3D prototype")
        self.assertIn("max", r["stack"])
        self.assertNotIn("fast", r["stack"])
        self.assertNotIn("infinite", r["stack"])

    def test_standard_deterministic(self):
        p = "Design an interactive 3D model"
        self.assertEqual(self.recommend(p), self.recommend(p))
        self.assertIn("live-browser-qa", self.recommend(p)["stack"])

    def test_incompatible_pins_fail_closed(self):
        for p in ("@minima @fast 3D", "@promote @infinite update a skill",
                  "@promote @android prepare a release", "@promote @update sync", "@missing 3D"):
            with self.subTest(p=p):
                self.assertFalse(self.recommend(p, code=2)["valid"])

    def test_validation_bounds_role_order_and_modifier_cap(self):
        for stack in ("fast,3d", "3d,fast,ask", "ask,ultra,3d,review,live-browser-qa,infinite",
                      "ask,ultra,3d,fast", "ask,fast,3d,missing"):
            with self.subTest(stack=stack):
                self.assertFalse(self.invoke("validate_stack.py", "--stack", stack, code=2)["valid"])
        self.assertTrue(self.invoke("validate_stack.py", "--stack", "ask,fast,3d", "--mode", "fast")["valid"])

    def test_readonly_portable_package(self):
        with tempfile.TemporaryDirectory() as d:
            package = Path(d) / "auto"
            shutil.copytree(AUTO, package)
            paths = (package, *package.rglob("*"))
            previous = {p: p.stat().st_mode for p in paths}
            try:
                for p in paths:
                    p.chmod(previous[p] & ~0o222)
                self.assertEqual(self.recommend("Quick 3D prototype ASAP", package=package)["catalog"],
                                 "portable-baseline")
                self.assertIn("infinite", self.recommend("Flagship Android APK", package=package)["stack"])
                self.assertEqual(set(package.rglob("*")), set(previous) - {package})
            finally:
                for p, mode in previous.items():
                    p.chmod(mode)

    def test_platform_catalog_fail_closed(self):
        result = self.recommend("Quick 3D", "--platform", "unavailable-platform", code=2)
        self.assertFalse(result["valid"])

    def test_more_than_six_explicit_pins_preserved(self):
        pins = "ask,ultra,3d,bim,structural,review,live-browser-qa"
        result = self.recommend("Build as specified", "--pin", pins)
        self.assertEqual(result["stack"], pins.split(","))
        self.assertEqual(result["selection"], "pinned")
