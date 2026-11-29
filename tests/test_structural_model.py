import copy
import json
from pathlib import Path
import sys
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "examples")]
from validate_structural_model import validate_model
from beam_benchmark import build_model

class StructuralContractTests(unittest.TestCase):
    def test_benchmark(self):
        m = build_model()
        self.assertEqual(validate_model(m), [])
        result = m["analysis_results"]["members"][0]
        self.assertAlmostEqual(max(result["M"]), 45.0)
        self.assertAlmostEqual(min(result["delta"]), -0.0028125)
        self.assertEqual(m["project_meta"]["analysis_status"], "incomplete")
        self.assertEqual(m["quantity_takeoff"], [])
        json.dumps(m, allow_nan=False)

    def test_invalid_station_and_reference(self):
        m = build_model()
        m["analysis_results"]["members"][0]["M"].pop()
        m["geometry"]["members"][0]["end_node"] = "unknown"
        self.assertIn("station array mismatch", validate_model(m))
        self.assertIn("invalid member connectivity", validate_model(m))
