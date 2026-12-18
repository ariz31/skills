"""Packaging and fail-closed smoke checks for walkthrough Node verifier."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]

class WalkthroughVerifierTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node.js unavailable")
    def test_syntax_and_missing_contract(self):
        registry = json.loads((ROOT / "registry.json").read_text())
        skill = next(s for s in registry["skills"] if s["id"] == "architecture-walkthrough")
        script = ROOT / skill["scripts"][0]
        subprocess.run(["node", "--check", str(script)], check=True, capture_output=True, timeout=20)
        for flag in ("--help", "-h"):
            help_result = subprocess.run(["node", str(script), flag], capture_output=True, text=True, timeout=20)
            self.assertEqual(help_result.returncode, 0, help_result.stderr)
            self.assertIn("Usage:", help_result.stdout)
            self.assertIn("deterministic controller and performance", help_result.stdout)
        for args in ([], ["--unknown"], ["--help", "extra"]):
            invalid = subprocess.run(["node", str(script), *args], capture_output=True, text=True, timeout=20)
            self.assertEqual(invalid.returncode, 2, invalid.stderr)
        with tempfile.TemporaryDirectory() as temp:
            missing = subprocess.run(["node", str(script), str(Path(temp) / "absent.html")],
                                     capture_output=True, text=True, timeout=20)
            self.assertEqual(missing.returncode, 1)
            self.assertIn("Cannot read trusted viewer", missing.stderr)
            html = Path(temp) / "missing.html"
            html.write_text("<html><body>No controller</body></html>")
            result = subprocess.run(["node", str(script), str(html)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("Missing/ambiguous", result.stderr)
            fixture = (ROOT / "tests/fixtures/walkthrough_controller.js").read_text()
            ids = ("floating-overlay", "floating-title", "btn-walkthrough", "btn-sidebar",
                   "pane-3d", "canvas-3d-wrap", "walk-joystick", "walk-joy-knob",
                   "cam-presets-bar", "sidebar")
            html.write_text("".join(f'<div id="{i}"></div>' for i in ids)
                            + '<script id="walkthrough-controller">' + fixture + "\nconst = ;</script>")
            malformed = subprocess.run(["node", str(script), str(html)], capture_output=True, text=True, timeout=20)
            self.assertEqual(malformed.returncode, 1)
            self.assertIn("Invalid controller syntax", malformed.stderr)

    def test_registered_m14_contract(self):
        registry = json.loads((ROOT / "registry.json").read_text())
        skill = next(s for s in registry["skills"] if s["id"] == "architecture-walkthrough")
        source = (ROOT / skill["scripts"][0]).read_text()
        self.assertIn("M1.4 wheel anti-spike and walkthrough isolation", source)
        self.assertIn("walkableZones", source)
        self.assertNotIn("ctx.SPEC", source)
        self.assertEqual(skill["version"], "1.3.2")

    @unittest.skipUnless(shutil.which("node"), "Node.js unavailable")
    def test_full_controller_positive_and_negative(self):
        registry = json.loads((ROOT / "registry.json").read_text())
        skill = next(s for s in registry["skills"] if s["id"] == "architecture-walkthrough")
        script = ROOT / skill["scripts"][0]
        fixture = (ROOT / "tests/fixtures/walkthrough_controller.js").read_text()
        ids = ("floating-overlay", "floating-title", "btn-walkthrough", "btn-sidebar",
               "pane-3d", "canvas-3d-wrap", "walk-joystick", "walk-joy-knob",
               "cam-presets-bar", "sidebar")
        prefix = '<html data-walkthrough-multilevel="true"><body>' + "".join(f'<div id="{i}"></div>' for i in ids)
        with tempfile.TemporaryDirectory() as temp:
            html = Path(temp) / "fixture.html"
            for name, source, expected in (
                ("positive", fixture, 0),
                ("wheel ignored", fixture.replace("case 'wheel':{", "case 'wheel':{return;"), 1),
                ("ramp ignored", fixture.replace("xx,zz,camera.position.y-eyeHeight", "xx,zz"), 1),
                ("invalid tier", fixture.replace("meshCount >= 500", "meshCount > 500"), 1),
                ("missing controller", "globalThis.createWalkthroughController = null;", 1),
            ):
                with self.subTest(name=name):
                    html.write_text(prefix + '<script id="walkthrough-controller">' + source + "</script></body></html>")
                    run = subprocess.run(["node", str(script), str(html)], capture_output=True, text=True, timeout=30)
                    self.assertEqual(run.returncode, expected, run.stdout + run.stderr)
                    result = json.loads(run.stdout)
                    self.assertEqual(result["total"], 23)
                    self.assertFalse(result["visual_runtime_verified"])
                    if expected == 0:
                        self.assertEqual(result["passed"], 23, result)
                    else:
                        self.assertLess(result["passed"], 23)
                        if name == "wheel ignored":
                            self.assertFalse(next(x for x in result["tests"] if x["name"].startswith("M1.4"))["pass"])
