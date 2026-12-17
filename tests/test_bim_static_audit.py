"""Read-only-safe checks for BIM static audit and finite-cylinder clash geometry."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
LAYERS = "site envelope interiors openings foundations frame slabs rebar mechanical electrical plumbing fire"
CLEAN = ("<!doctype html><canvas></canvas><select id='rebar-subfilter'></select>"
         + "".join(f"<input type='radio' name='layer' data-bim-layer='{x}'>" for x in LAYERS.split())
         + "".join(f"<button data-bim-xray='{i}'></button>" for i in range(1, 8))
         + """<script>
const rebar = new THREE.InstancedMesh(geometry, material, count);
const modes = ['1', '2', '3', '4', '5', '6', '7'];
window.addEventListener('keydown', e => {
  if (!e.altKey || e.ctrlKey || e.metaKey || e.repeat) return;
  if (e.target.closest('input,textarea,select,[contenteditable]')) return;
  if (modes.includes(e.key)) switchMode(Number(e.key));
});
</script>""")
CYLINDER = {"id": "pipe", "start": [0, 0, 0], "end": [0, 0, 2], "radius": 0.1}
BOX = {"id": "beam", "center": [0, 0, 1], "axes": [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
       "half_extents": [0.04, 0.04, 0.04]}


class BIMStaticAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        entries = json.loads((ROOT / "registry.json").read_text())["skills"]
        cls.script = ROOT / next(entry["scripts"][0] for entry in entries if entry["id"] == "bim")

    def audit(self, source=CLEAN, *, no_node=False, readonly=False, boxes=None):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            viewer = root / "viewer.html"
            if source is not None:
                viewer.write_text(source)
            args = [sys.executable, str(self.script), "--html", str(viewer), "--json", "--strict"]
            if boxes is not None:
                clash_file = root / "clash.json"
                clash_file.write_text(json.dumps({"cylinders": [CYLINDER], "boxes": boxes}))
                args.extend(["--clash-json", str(clash_file)])
            if readonly:
                root.chmod(0o555)
            try:
                p = subprocess.run(args, env={"PATH": tmp} if no_node else None,
                                   capture_output=True, text=True, check=False)
                self.assertEqual(sorted(f.name for f in root.iterdir()),
                                 sorted((["viewer.html"] if source is not None else []) +
                                        (["clash.json"] if boxes is not None else [])))
            finally:
                if readonly:
                    root.chmod(0o755)
        self.assertNotEqual(p.stdout, "", p.stderr)
        return p.returncode, json.loads(p.stdout)

    def test_cli_help_and_missing_file(self):
        p = subprocess.run([sys.executable, str(self.script), "--help"], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0)
        self.assertIn("usage", p.stdout)
        self.assertEqual(self.audit(None)[0], 1)

    def test_clean_html_and_readonly_parent(self):
        code, result = self.audit(readonly=True)
        self.assertEqual(code, 0, result)
        self.assertEqual(result["status"], "STATIC-CHECKED (RUNTIME UNVERIFIED)")

    def test_missing_subfilter_or_keyboard_hook(self):
        for old in ("rebar-subfilter", "altKey"):
            with self.subTest(old=old):
                self.assertEqual(self.audit(CLEAN.replace(old, "absent"))[0], 1)

    def test_unpinned_and_forbidden_script(self):
        for src in ("https://cdn.jsdelivr.net/npm/three@latest/build/three.js",
                    "https://example.org/three@0.160.1/build/three.js"):
            self.assertEqual(self.audit(CLEAN + f'<script src="{src}"></script>')[0], 1)

    @unittest.skipUnless(shutil.which("node"), "optional Node syntax checker")
    def test_invalid_javascript(self):
        code, report = self.audit(CLEAN + "<script>const = ;</script>")
        self.assertEqual(code, 1, report)
        self.assertTrue(any("syntax" in message for message in report["errors"]))

    def test_missing_node_disclosed(self):
        code, report = self.audit(no_node=True)
        self.assertEqual(code, 0)
        self.assertIn("Node unavailable; JavaScript syntax not checked", report["warnings"])

    def test_rotated_obb_contact_and_axial_cap(self):
        # A rotated OBB intersects near a cap; a capsule would falsely hit beyond it.
        angle_axis = 2 ** -0.5
        rotated = dict(BOX, id="rotated", center=[0.09, 0, 1.95],
                       axes=[[angle_axis, angle_axis, 0], [-angle_axis, angle_axis, 0], [0, 0, 1]])
        beyond = dict(BOX, id="beyond", center=[0, 0, 2.06])
        side_gap = dict(BOX, id="side-gap", center=[0.13, 0, 1], half_extents=[0.02, 0.02, 0.02])
        code, result = self.audit(boxes=[rotated, beyond, side_gap])
        self.assertEqual(code, 1)
        self.assertEqual(result["clash"], {"pairs_checked": 3,
                                          "clashes": [{"cylinder": "pipe", "box": "rotated"}]})
        self.assertEqual(self.audit(boxes=[beyond, side_gap])[0], 0)

    def test_flat_cap_boundary_contact(self):
        touches_cap = dict(BOX, center=[0, 0, 2.125], half_extents=[0.125, 0.125, 0.125])
        code, report = self.audit(boxes=[touches_cap])
        self.assertEqual(code, 1)
        self.assertEqual(report["clash"]["clashes"], [{"cylinder": "pipe", "box": "beam"}])

    def test_reject_missing_and_invalid_geometry(self):
        for boxes in ([], [dict(BOX, axes=[[1, 0, 0], [1, 0, 0], [0, 0, 1]])]):
            code, report = self.audit(boxes=boxes)
            self.assertEqual(code, 1)
            self.assertIsNone(report["clash"])
