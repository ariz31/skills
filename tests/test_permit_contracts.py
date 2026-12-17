"""Draft engineering handoffs: structural checks, not regulatory certification."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1] / "contracts"
NAMES = ("site_lot", "geotech", "mepf_loads", "permit_manifest")
PROJECT = dict(project_id="test-site", revision="r1", units="SI",
               code_standard="educational fixture only", assumptions=[])
PIN = dict(path="handoffs/site.json", revision="r1", sha256="a" * 64,
           verification_status="verified")
SOURCE = dict(source="fixture", locator="page 1")


def base():
    return dict(schema_version=1, units="SI", project_meta=PROJECT,
                verification_status="incomplete")


FIXTURES = {
    "site_lot": dict(base(), title_ref=SOURCE, closure_ratio=10000, lot_area_m2=150,
                     rrow_m=4, easements=[], traverse_legs=[
                         dict(leg_id=str(i), quadrant=q, bearing_deg=45, distance_m=10)
                         for i, q in enumerate(("NE", "SE", "NW"))],
                     grid_origin_transform=dict(crs="test grid", easting_m=0, northing_m=0,
                                                elevation_m=0, rotation_deg=0)),
    "geotech": dict(base(), site_lot_ref=PIN, boreholes=[
        dict(id="BH1", easting_m=0, northing_m=0, depth_m=5, gwt_m=None,
             strata=[dict(top_m=0, bottom_m=5, uscs="CL", spt_n60=None, evidence=SOURCE)])],
        soil_profile=None, seismic_zone=None, allowable_bearing_kPa=None,
        subgrade_modulus_kN_m3=None, liquefaction_flag=None,
        earth_pressure=dict(Ka=None, K0=None, Kp=None)),
    "mepf_loads": dict(base(),
        electrical=dict(in_scope=True, service_kVA=7, demand_kW=5, feeder_A=None, emergency_kVA=None),
        plumbing=dict(in_scope=False, water_wsfu=None, drainage_dfu=None, water_demand_Lps=None,
                      cistern_m3=None, septic_m3=None, storm_Lps=None),
        mechanical=dict(in_scope=False, hvac_kW=None, outdoor_air_Lps=None,
                        air_changes_per_h=None, fire_pump_kW=None, sprinkler_Lps=None),
        electronics=dict(in_scope=False, fdas_battery_Ah=None, standby_A=None, alarm_A=None),
        structural_load_transfers=[dict(id="L1", load_kN=2, source="equipment",
                                        target_member_id="beam-01")],
        penetrations=[], quantity_takeoff=[]),
    "permit_manifest": dict(base(),
        occupancy=dict(pd1096_group=None, storeys=2, tgfa_m2=140, soil_boring_required=None),
        contract_refs=dict(site_lot=PIN, geotech=None, structural_model=None, mepf_loads=None),
        ancillary_permits=[], signatory_matrix=[dict(role="CE", scope="structure", status="pending")],
        sheet_index=[], compliance_gates={k: dict(status="incomplete", evidence=[]) for k in
        ("building", "fire", "accessibility", "structural", "mepf", "safety")}, cost_estimate_ref=None),
}


class PermitContracts(unittest.TestCase):
    def validator(self, name):
        return Draft202012Validator(json.loads((ROOT / f"{name}.v1.schema.json").read_text()))

    def test_schema_and_handoff_examples(self):
        for name in (*NAMES, "structural_model"):
            with self.subTest(name=name):
                v = self.validator(name)
                v.check_schema(v.schema)
                if name in FIXTURES:
                    v.validate(FIXTURES[name])

    def test_version_units_revision_status_and_extra_fields_fail(self):
        for name in NAMES:
            for k, value in (("schema_version", 2), ("units", "US"), ("verification_status", "approved"),
                             ("project_meta", {**PROJECT, "revision": ""}), ("unknown", "value")):
                with self.subTest(name=name, field=k):
                    self.assertFalse(self.validator(name).is_valid(dict(FIXTURES[name], **{k: value})))

    def test_artifact_pins_and_structural_target_are_constrained(self):
        f = deepcopy(FIXTURES["permit_manifest"])
        f["contract_refs"]["site_lot"]["path"] = "../other"
        self.assertFalse(self.validator("permit_manifest").is_valid(f))
        f["contract_refs"]["site_lot"].update(path="handoffs/site.json", sha256="unknown")
        self.assertFalse(self.validator("permit_manifest").is_valid(f))
        f = deepcopy(FIXTURES["mepf_loads"])
        f["structural_load_transfers"][0]["target_node_id"] = "node"
        self.assertFalse(self.validator("mepf_loads").is_valid(f))
        f = deepcopy(FIXTURES["mepf_loads"])
        f["plumbing"]["cistern_m3"] = 1
        self.assertFalse(self.validator("mepf_loads").is_valid(f))
