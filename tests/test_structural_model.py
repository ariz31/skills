import copy
import json
import importlib.util
from pathlib import Path
import sys
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "examples")]
from validate_structural_model import validate_model
from beam_benchmark import build_model
from rc_beam_column_benchmark import build_model as build_rc_model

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

    def test_rc_benchmark(self):
        m=build_rc_model()
        self.assertEqual(validate_model(m), [])
        self.assertEqual(m['project_meta']['analysis_status'], 'incomplete')
        self.assertEqual(len(m['member_designs']), 2)
        self.assertEqual(len(m['quantity_takeoff']), 2)
        self.assertAlmostEqual(max(m['analysis_results']['members'][0]['M']), 91.44)
        self.assertAlmostEqual(m['analysis_results']['members'][1]['P'][0], -493.824)
        self.assertTrue(all(0<d['dcr']<1 for d in m['member_designs']))
        self.assertLessEqual(m['analysis_results']['equilibrium_residual']['force_kN'], .001)
        self.assertLessEqual(m['analysis_results']['equilibrium_residual']['moment_kNm'], .001)
        self.assertAlmostEqual(m['quantity_takeoff'][0]['concrete_m3'], .9)
        json.dumps(m,allow_nan=False)

    def test_cross_field_negative_fixtures(self):
        model = build_model()
        model["schema_version"] = True
        self.assertTrue(validate_model(model))
        model = build_model()
        model["project_meta"]["analysis_status"] = "verified"
        self.assertTrue(validate_model(model))
        model = build_rc_model()
        model["member_designs"][0]["dcr"] = -0.5
        self.assertTrue(validate_model(model))
        model = build_model()
        model["geometry"]["supports"].append(copy.deepcopy(model["geometry"]["supports"][0]))
        self.assertTrue(validate_model(model))
        model = build_model()
        model["load_cases"]["LL"].append({"id":"P1","value":10,"unit":"kN",
            "target_id":model["geometry"]["members"][0]["id"],"kind":"member_point",
            "direction":"global_z","station_m":999.0})
        self.assertTrue(validate_model(model))
        model = build_rc_model()
        model["project_meta"]["analysis_status"] = "verified"
        model["quantity_takeoff"][0]["concrete_m3"] = 999999.0
        self.assertTrue(validate_model(model))

    @unittest.skipUnless(importlib.util.find_spec("jsonschema"), "jsonschema not installed")
    def test_draft_2020_12_schema_validation(self):
        from jsonschema import Draft202012Validator
        schema = json.loads((ROOT / "contracts/structural_model.v1.schema.json").read_text())
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        for model in (build_model(), build_rc_model()):
            self.assertEqual(list(validator.iter_errors(model)), [])
        model = build_model()
        model["schema_version"] = True
        self.assertTrue(list(validator.iter_errors(model)))
        model = build_model()
        model["geometry"]["supports"][0]["restrained_dofs"] = ["ux", "ux"]
        self.assertTrue(list(validator.iter_errors(model)))
        model = build_model()
        model["load_cases"]["LL"].append({"id":"P1","value":5,"unit":"kN",
            "target_id":model["geometry"]["members"][0]["id"],"kind":"member_point",
            "direction":"global_z"})
        self.assertTrue(list(validator.iter_errors(model)))
        model = build_rc_model()
        model["member_designs"][0]["rho"] = 1.5
        self.assertTrue(list(validator.iter_errors(model)))

    def test_verified_model_cannot_omit_members_or_endpoints(self):
        model = build_rc_model()
        model["project_meta"]["analysis_status"] = "verified"
        # A complete fixture may pass contract checks, not engineering certification.
        self.assertEqual(validate_model(model), [])
        missing = copy.deepcopy(model)
        missing["analysis_results"]["members"].pop()
        self.assertIn("verified model missing member/combination results", validate_model(missing))
        missing = copy.deepcopy(model)
        missing["member_designs"].pop()
        missing["quantity_takeoff"].pop()
        self.assertIn("verified takeoff/design member mismatch", validate_model(missing))
        missing = copy.deepcopy(model)
        result = missing["analysis_results"]["members"][0]
        for field in ("x", "V", "M", "P", "delta"):
            result[field].pop()
        self.assertIn("verified model missing member endpoint stations", validate_model(missing))
        self.assertIn("invalid equilibrium tolerance", validate_model(model, max_force_residual=float("nan")))
