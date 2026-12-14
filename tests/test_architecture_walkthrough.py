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
        subprocess.run(["node", "--check", str(script)], check=True, capture_output=True)
        with tempfile.TemporaryDirectory() as temp:
            html = Path(temp) / "missing.html"
            html.write_text("<html><body>No controller</body></html>")
            result = subprocess.run(["node", str(script), str(html)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("Missing/ambiguous", result.stderr)

    def test_registered_m14_contract(self):
        registry = json.loads((ROOT / "registry.json").read_text())
        skill = next(s for s in registry["skills"] if s["id"] == "architecture-walkthrough")
        source = (ROOT / skill["scripts"][0]).read_text()
        self.assertIn("M1.4 wheel anti-spike and walkthrough isolation", source)
        self.assertIn("walkableZones", source)
        self.assertNotIn("ctx.SPEC", source)
        self.assertEqual(skill["version"], "1.1.0")
