"""Exact-copy schema, portable CLI and semantic plan geometry regressions."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SKILLS = Path(__file__).resolve().parents[1] / "skills/visualization/3d-modeling"
SCHEMA = "references/plan_manifest.v1.schema.json"
AUDIT = SKILLS / "bim/scripts/bim_static_audit.py"


def manifest():
    return {
        "schema_version": "1.0.0",
        "project": {"id": "school", "name": "School"},
        "datum": {"units": "m", "up": "Y", "northDeg": 0},
        "levels": [
            {"id": "L1", "ffl": 0.45, "ssl": 0.4, "ceiling": 3.4, "soffit": 3.45},
            {"id": "L2", "ffl": 3.45},
        ],
        "grids": {"x": [{"label": "1", "coord": 0}], "z": [{"label": "A", "coord": 0}]},
        "columns": [{"id": "C1", "level": "L1", "x": 0, "z": 0, "section": "C-400x400mm"}],
        "walls": [
            {"id": "W1", "level": "L1", "topLevel": "L2", "start": [0, 0], "end": [9, 0],
             "thickness": 0.15, "height": 3},
        ],
        "rooms": [
            {"id": "R1", "level": "L1", "polygon": [[0, 0], [0, 7], [9, 7], [9, 0], [0, 0]]},
        ],
        "openings": [
            {"id": "D1", "hostWall": "W1", "type": "door", "offset": 1.2, "width": 0.9, "height": 2.1},
            {"id": "T1", "hostWall": "W1", "type": "window", "offset": 1.2, "width": 0.9,
             "height": 0.6, "sillHeight": 2.1},
        ],
        "extensions": {"bim": {"mepfEnabled": True}, "future-discipline": ["free", 1]},
    }


class PlanManifestTests(unittest.TestCase):
    def check_cli(self, value, *, strict=True, raw=False):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "plan manifest.json"
            path.write_text(value if raw else json.dumps(value), encoding="utf-8")
            cmd = [sys.executable, "-S", str(AUDIT), "--manifest-json", str(path), "--json"]
            if strict:
                cmd.append("--strict")
            process = subprocess.run(cmd, capture_output=True, text=True, timeout=20,
                                     env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        self.assertTrue(process.stdout, process.stderr)
        result = json.loads(process.stdout)["manifest"]
        return process.returncode, result

    def test_three_identical_draft_2020_12_schemas(self):
        source = (SKILLS / "bim" / SCHEMA).read_bytes()
        for skill in ("architecture-interior", "architecture-walkthrough"):
            self.assertEqual((SKILLS / skill / SCHEMA).read_bytes(), source)
        try:
            from jsonschema import Draft202012Validator
        except ImportError:
            self.skipTest("jsonschema unavailable for Draft 2020-12 schema parity")
        schema = json.loads(source)
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        value = manifest()
        self.assertTrue(validator.is_valid(value))
        value["walls"][0]["start"].append(0)
        self.assertFalse(validator.is_valid(value))

    def test_valid_stacked_transoms_partial_height_closed_room_and_stub(self):
        value = manifest()
        value["walls"][0]["height"] = 2.7
        code, report = self.check_cli(value)
        self.assertEqual(code, 0, report)
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["counts"]["openings"], 2)
        for key in ("grids", "columns", "rooms", "extensions"):
            value.pop(key)
        value.update(walls=[], openings=[])
        code, report = self.check_cli(value)
        self.assertEqual(code, 0, report)
        self.assertEqual(report["counts"]["walls"], 0)

    def test_valid_mm_diagonal_ascending_level_and_tolerance(self):
        value = manifest()
        value["datum"]["units"] = "mm"
        value["datum"]["northDeg"] = 359.9999
        value["levels"] = [
            {"id": "L2", "ffl": 3000},
            {"id": "L1", "ffl": 0, "ssl": 0.000001, "ceiling": 2700, "soffit": 2699.999999},
        ]
        wall = value["walls"][0]
        wall.update(start=[1_000_000_000_000, 1_000_000_000_000],
                    end=[1_000_000_003_000, 1_000_000_004_000], height=3000.000001)
        value["rooms"][0]["polygon"] = [[10**15,10**15], [10**15 + 2,10**15],
                                         [10**15 + 2,10**15 + 2]]
        value["openings"][0].update(offset=4000, width=1000.000001, height=3000.000002)
        value["openings"][1].update(offset=3000, width=1000.000001, height=1300, sillHeight=900)
        code, report = self.check_cli(value)
        self.assertEqual(code, 0, report)
        self.assertEqual(report["status"], "PASS")

    def test_schema_rejections(self):
        bad = [
            ("root", lambda m: m.__setitem__("unexpected", True), "unexpected property"),
            ("level", lambda m: m["levels"][0].__setitem__("extra", True), "unexpected property"),
            ("version", lambda m: m.__setitem__("schema_version", "2.0.0"), "expected constant"),
            ("units", lambda m: m["datum"].__setitem__("units", "cm"), "expected one of"),
            ("up", lambda m: m["datum"].__setitem__("up", "Z"), "expected constant"),
            ("north", lambda m: m["datum"].__setitem__("northDeg", 360), "exclusiveMaximum"),
            ("required walls", lambda m: m.pop("walls"), "missing required property"),
            ("required openings", lambda m: m.pop("openings"), "missing required property"),
            ("levels required", lambda m: m.__setitem__("levels", []), "at least 1 items"),
            ("nonempty name", lambda m: m["project"].__setitem__("name", ""), "at least 1 characters"),
            ("grid coordinate", lambda m: m["grids"]["x"][0].__setitem__("coord", "0"), "expected number"),
            ("grid shape", lambda m: m["grids"]["x"][0].pop("label"), "missing required property"),
            ("tuple length", lambda m: m["walls"][0].__setitem__("start", [0, 0, 1]), "at most 2 items"),
            ("tuple item", lambda m: m["walls"][0].__setitem__("start", [False, 0]), "expected number"),
            ("nonzero thickness", lambda m: m["walls"][0].__setitem__("thickness", 0), "exclusiveMinimum"),
            ("nonnegative sill", lambda m: m["openings"][0].__setitem__("sillHeight", -1), "minimum"),
            ("opening kind", lambda m: m["openings"][0].__setitem__("type", "roof"), "expected one of"),
        ]
        for label, edit, message in bad:
            with self.subTest(label=label):
                value = manifest()
                edit(value)
                code, report = self.check_cli(value)
                self.assertEqual(code, 1, report)
                self.assertEqual(report["status"], "FAIL")
                self.assertIn(message, report["violations"][0])

    def test_semantic_rejections(self):
        bad = [
            ("column level", "columns", {"level": "X"}, "unknown level"),
            ("wall level", "walls", {"level": "X"}, "unknown level"),
            ("room level", "rooms", {"level": "X"}, "unknown level"),
            ("wall top", "walls", {"topLevel": "X"}, "unknown topLevel"),
            ("wall same top", "walls", {"topLevel": "L1"}, "topLevel must be above"),
            ("wall bottom above top", "levels", {"ffl": 4, "ceiling": 5, "soffit": 5}, "topLevel must be above"),
            ("excess wall height", "walls", {"height": 3.0000011}, "height exceeds topLevel"),
            ("wall zero length", "walls", {"end": [0, 0]}, "zero-length wall"),
            ("unknown host", "openings", {"hostWall": "X"}, "unknown hostWall"),
            ("horizontal fit", "openings", {"width": 8}, "horizontal wall extent"),
            ("vertical fit", "openings", {"height": 2.1, "sillHeight": 0.9000011}, "vertical wall extent"),
            ("overlap", "openings", {"height": 2.1000011}, "overlap on wall"),
            ("ssl", "levels", {"ssl": 0.4500011}, "ssl exceeds ffl"),
            ("ceiling", "levels", {"ceiling": 0.45}, "ceiling must exceed"),
            ("soffit", "levels", {"soffit": 0.45}, "soffit must exceed"),
            ("soffit vs ceiling", "levels", {"soffit": 3.3999989}, "soffit is below ceiling"),
            ("room degeneracy", "rooms", {"polygon": [[0, 0], [1, 0], [0, 0]]}, "distinct vertices"),
            ("room area", "rooms", {"polygon": [[0, 0], [1, 0], [2, 0]]}, "polygon area"),
        ]
        for label, group, updates, message in bad:
            with self.subTest(label=label):
                value = manifest()
                value[group][0].update(updates)
                code, report = self.check_cli(value)
                self.assertEqual(code, 1, report)
                self.assertIn(message, report["violations"][0])
        for group in ("levels", "walls", "openings", "columns", "rooms"):
            with self.subTest(duplicate_id=group):
                value = manifest()
                value[group].append(dict(value[group][0]))
                code, report = self.check_cli(value)
                self.assertEqual(code, 1, report)
                self.assertIn("duplicate id", report["violations"][0])

    def test_bad_json_fails_cleanly_and_nonstrict_reports(self):
        cases = [
            ('{"a": 1, "a": 2}', "duplicate JSON key"),
            ('{"extensions":{"a": NaN}}', "nonfinite JSON number"),
            ('{"extensions":{"a": 1e309}}', "finite precision or range"),
            ("[" * 73 + "0" + "]" * 73, "nesting exceeds"),
            ("/" * (2 * 1024 * 1024 + 1), "exceeds"),
            ('{"a":}', "Expecting value"),
        ]
        for raw, message in cases:
            with self.subTest(problem=message):
                code, report = self.check_cli(raw, raw=True)
                self.assertEqual(code, 1, report)
                self.assertIn(message, report["violations"][0])
        code, report = self.check_cli({}, strict=False)
        self.assertEqual(code, 0, report)
        self.assertEqual(report["status"], "FAIL")
        self.assertIn("missing required", report["violations"][0])

    def test_portable_package_resolves_local_schema_without_site_packages(self):
        # Replicate the relevant extracted package layout, with no repository root.
        with tempfile.TemporaryDirectory() as td:
            directory = Path(td)
            script = directory / "scripts/bim_static_audit.py"
            schema = directory / SCHEMA
            script.parent.mkdir()
            schema.parent.mkdir()
            script.write_bytes(AUDIT.read_bytes())
            schema.write_bytes((SKILLS / "bim" / SCHEMA).read_bytes())
            value = directory / "plan.json"
            value.write_text(json.dumps(manifest()), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-S", str(script), "--manifest-json", str(value), "--strict", "--json"],
                capture_output=True, text=True, timeout=20, cwd=directory,
                env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
            )
            self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
            self.assertEqual(json.loads(result.stdout)["manifest"]["status"], "PASS")
