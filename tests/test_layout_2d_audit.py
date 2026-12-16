import importlib.util
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[1] / "skills/visualization/2d-illustration/2d/scripts/layout_2d_audit.py"
SPEC = importlib.util.spec_from_file_location("layout_2d_audit", PATH)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)

class LayoutAuditTests(unittest.TestCase):
    def test_self_test(self):
        MOD.self_test()
    def test_overlap(self):
        data = MOD.sample()
        data["labels"].append({"id": "B", "x": 15, "y": 15, "width": 20, "height": 20})
        self.assertTrue(any("collision" in e for e in MOD.audit(data)))
    def test_touching(self):
        data = MOD.sample()
        data["labels"].append({"id": "B", "x": 50, "y": 10, "width": 20, "height": 20})
        self.assertEqual(MOD.audit(data), [])
    def test_nonfinite(self):
        data = MOD.sample()
        data["world_to_screen_scale"] = float("nan")
        self.assertTrue(MOD.audit(data))
    def test_missing(self):
        self.assertTrue(MOD.audit({}))
