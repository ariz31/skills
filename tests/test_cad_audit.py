"""Pytest suite for cad_audit.py.

Generates real synthetic DXF files in tmp_path via ezdxf and exercises both
direct CLI execution and JSON report schema verification.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import ezdxf
from ezdxf import const
import pytest

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "skills" / "visualization" / "cad" / "cad" / "scripts" / "cad_audit.py"


def build_clean_doc() -> Any:
    """Create a clean 1:1 mm engineering DXF that passes --strict with zero defects."""
    doc = ezdxf.new("R2010", setup=True)
    doc.header["$INSUNITS"] = 4  # mm
    doc.header["$MEASUREMENT"] = 1  # Metric
    doc.header["$LUNITS"] = 2  # Decimal

    # Semantic layers
    doc.layers.add("S-BEAM", color=7, linetype="Continuous")
    doc.layers.add("S-HATC", color=8, linetype="Continuous")
    doc.layers.add("A-ANNO-DIMS", color=2, linetype="Continuous")
    doc.layers.add("G-ANNO-TTLB", color=7, linetype="Continuous")
    vprt_layer = doc.layers.add("G-ANNO-VPRT", color=5, linetype="Continuous")
    vprt_layer.dxf.plot = 0  # Non-plotting viewport layer

    msp = doc.modelspace()
    # Closed beam section rectangle (300 x 600 mm)
    msp.add_lwpolyline(
        [(0, 0), (300, 0), (300, 600), (0, 600)],
        close=True,
        dxfattribs={"layer": "S-BEAM"},
    )
    # Closed hatch with explicit ByLayer color=256
    hatch = msp.add_hatch(color=256, dxfattribs={"layer": "S-HATC"})
    hatch.paths.add_polyline_path(
        [(0, 0), (300, 0), (300, 600), (0, 600)],
        is_closed=True,
    )
    # Rendered linear dimension
    dim = msp.add_linear_dim(
        base=(0, -100),
        p1=(0, 0),
        p2=(300, 0),
        override={"dimtxt": 25.0, "dimasz": 15.0},
        dxfattribs={"layer": "A-ANNO-DIMS"},
    )
    dim.render()

    # Paper Space layout with locked viewport on non-plot G-ANNO-VPRT and clean title block
    psp = doc.paperspace()
    vp = psp.add_viewport(
        center=(140, 120),
        size=(200, 140),
        view_center_point=(150, 300),
        view_height=1000,
        dxfattribs={"layer": "G-ANNO-VPRT"},
    )
    vp.dxf.flags |= const.VSF_LOCK_ZOOM  # bit 16384

    # Clean title block with ATTRIB, TEXT, and MTEXT
    tb_block = doc.blocks.new("TITLE_BLOCK")
    tb_block.add_lwpolyline(
        [(0, 0), (260, 0), (260, 30), (0, 30)],
        close=True,
        dxfattribs={"layer": "G-ANNO-TTLB"},
    )
    tb_block.add_attdef("PROJECT", insert=(10, 18), dxfattribs={"height": 4.0, "layer": "G-ANNO-TTLB"})
    tb_block.add_attdef("DWG_NO", insert=(180, 18), dxfattribs={"height": 4.0, "layer": "G-ANNO-TTLB"})

    tb_ref = psp.add_blockref("TITLE_BLOCK", insert=(15, 10), dxfattribs={"layer": "G-ANNO-TTLB"})
    tb_ref.add_attrib(
        "PROJECT",
        "RC BEAM SECTION S-101",
        insert=(25, 28),
        dxfattribs={"height": 4.0, "layer": "G-ANNO-TTLB"},
    )
    tb_ref.add_attrib(
        "DWG_NO",
        "S-101-REV1",
        insert=(195, 28),
        dxfattribs={"height": 4.0, "layer": "G-ANNO-TTLB"},
    )
    psp.add_text(
        "SCALE 1:10 (MM)",
        dxfattribs={"insert": (25, 15), "height": 3.0, "layer": "G-ANNO-TTLB"},
    )
    psp.add_mtext(
        "CHECKED BY: R. VALDEZ",
        dxfattribs={"insert": (140, 18), "char_height": 3.0, "layer": "G-ANNO-TTLB"},
    )

    return doc


def run_cli(
    dxf_path: Path,
    json_path: Path,
    extra_args: Optional[List[str]] = None,
) -> Tuple[subprocess.CompletedProcess[str], Dict[str, Any]]:
    cmd = [
        sys.executable,
        str(SCRIPT_PATH),
        str(dxf_path),
        "--json-out",
        str(json_path),
    ]
    if extra_args:
        cmd.extend(extra_args)
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    assert json_path.is_file(), f"JSON report missing. stderr={proc.stderr}"
    report = json.loads(json_path.read_text(encoding="utf-8"))
    return proc, report


# ---------------------------------------------------------------------------
# 1. Clean Passing DXF & Zero-Matplotlib Tests
# ---------------------------------------------------------------------------


def test_clean_dxf_passes_strict(tmp_path: Path) -> None:
    dxf_path = tmp_path / "clean.dxf"
    json_path = tmp_path / "clean.json"
    build_clean_doc().saveas(dxf_path)

    proc, report = run_cli(dxf_path, json_path, ["--expected-units", "mm", "--strict"])

    assert proc.returncode == 0, f"Expected PASS, got stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
    assert report["verdict"] == "PASS"
    assert report["exit_code"] == 0
    assert report["strict_mode"] is True
    assert report["expected_units"] == "mm"
    assert report["summary"]["critical_defect_count"] == 0
    assert report["summary"]["minor_defect_count"] == 0
    assert report["summary"]["warning_count"] == 0
    assert report["checks"]["dimensions"]["total_dimensions"] == 1
    assert report["checks"]["dimensions"]["unrendered_count"] == 0
    assert report["checks"]["hatches"]["total_hatches"] == 1
    assert report["checks"]["hatches"]["invalid_hatch_count"] == 0
    ps = report["checks"]["paperspace"]
    assert ps["total_model_viewports"] == 1
    assert ps["unlocked_viewport_count"] == 0
    assert ps["plotting_viewport_layer_count"] == 0
    assert ps["placeholder_text_count"] == 0


def test_viewport_on_defpoints_passes_strict(tmp_path: Path) -> None:
    dxf_path = tmp_path / "defpoints_vp.dxf"
    json_path = tmp_path / "defpoints_vp.json"
    doc = build_clean_doc()
    if "Defpoints" not in doc.layers:
        doc.layers.add("Defpoints")
    for vp in doc.paperspace().query("VIEWPORT"):
        if getattr(vp.dxf, "id", 0) != 1:
            vp.dxf.layer = "Defpoints"
    doc.saveas(dxf_path)

    proc, report = run_cli(dxf_path, json_path, ["--expected-units", "mm", "--strict"])

    assert proc.returncode == 0
    assert report["checks"]["paperspace"]["plotting_viewport_layer_count"] == 0


def test_no_matplotlib_imported_without_render_flags(tmp_path: Path) -> None:
    dxf_path = tmp_path / "clean_nompl.dxf"
    json_path = tmp_path / "clean_nompl.json"
    build_clean_doc().saveas(dxf_path)

    # Block matplotlib import via sys.meta_path to prove pure audit runs without it
    harness = (
        "import sys\n"
        "class _BlockMpl:\n"
        "    def find_spec(self, name, *a, **kw):\n"
        "        if name == 'matplotlib' or name.startswith('matplotlib.'):\n"
        "            raise ImportError('matplotlib blocked by test')\n"
        "sys.meta_path.insert(0, _BlockMpl())\n"
        f"sys.path.insert(0, {str(SCRIPT_PATH.parent)!r})\n"
        "import cad_audit\n"
        f"rc = cad_audit.main([{str(dxf_path)!r}, '--json-out', {str(json_path)!r}, '--strict'])\n"
        "assert 'matplotlib' not in sys.modules\n"
        "sys.exit(rc)\n"
    )
    proc = subprocess.run([sys.executable, "-c", harness], capture_output=True, text=True, check=False)
    assert proc.returncode == 0, f"stderr:\n{proc.stderr}\nstdout:\n{proc.stdout}"
    assert json.loads(json_path.read_text(encoding="utf-8"))["verdict"] == "PASS"


# ---------------------------------------------------------------------------
# 2. Critical Failures (must exit 1 even without --strict)
# ---------------------------------------------------------------------------


def test_critical_layer0_loose_entity(tmp_path: Path) -> None:
    dxf_path = tmp_path / "layer0.dxf"
    json_path = tmp_path / "layer0.json"
    doc = build_clean_doc()
    doc.modelspace().add_line((0, 700), (300, 700), dxfattribs={"layer": "0"})
    doc.saveas(dxf_path)

    proc, report = run_cli(dxf_path, json_path, ["--expected-units", "mm"])

    assert proc.returncode == 1
    assert report["verdict"] == "FAIL"
    assert report["checks"]["layer_hygiene"]["layer0_count"] == 1
    assert any("Layer '0'" in d for d in report["critical_defects"])


def test_critical_wrong_insunits(tmp_path: Path) -> None:
    dxf_path = tmp_path / "wrong_units.dxf"
    json_path = tmp_path / "wrong_units.json"
    doc = build_clean_doc()
    doc.header["$INSUNITS"] = 1  # inches instead of mm
    doc.saveas(dxf_path)

    proc, report = run_cli(dxf_path, json_path, ["--expected-units", "mm"])

    assert proc.returncode == 1
    assert report["verdict"] == "FAIL"
    assert any("$INSUNITS mismatch" in d for d in report["critical_defects"])


def test_critical_unrendered_dimension_caught_before_doc_audit(tmp_path: Path) -> None:
    dxf_path = tmp_path / "unrendered_dim.dxf"
    json_path = tmp_path / "unrendered_dim.json"
    doc = build_clean_doc()
    # Add a second DIMENSION without calling .render()
    doc.modelspace().add_linear_dim(
        base=(400, 0),
        p1=(300, 0),
        p2=(300, 600),
        angle=90,
        dxfattribs={"layer": "A-ANNO-DIMS"},
    )
    doc.saveas(dxf_path)

    proc, report = run_cli(dxf_path, json_path, ["--expected-units", "mm"])

    assert proc.returncode == 1
    assert report["verdict"] == "FAIL"
    assert report["checks"]["dimensions"]["unrendered_count"] == 1
    assert any("DIMENSION" in d for d in report["critical_defects"])


def test_critical_unclosed_hatch(tmp_path: Path) -> None:
    dxf_path = tmp_path / "unclosed_hatch.dxf"
    json_path = tmp_path / "unclosed_hatch.json"
    doc = build_clean_doc()
    bad_hatch = doc.modelspace().add_hatch(color=256, dxfattribs={"layer": "S-HATC"})
    bad_hatch.paths.add_polyline_path(
        [(500, 0), (800, 0), (800, 300)],
        is_closed=False,
    )
    doc.saveas(dxf_path)

    proc, report = run_cli(dxf_path, json_path, ["--expected-units", "mm"])

    assert proc.returncode == 1
    assert report["verdict"] == "FAIL"
    assert report["checks"]["hatches"]["invalid_hatch_count"] == 1
    assert any("HATCH" in d for d in report["critical_defects"])


def test_critical_nan_coordinate(tmp_path: Path) -> None:
    dxf_path = tmp_path / "nan_coord.dxf"
    json_path = tmp_path / "nan_coord.json"
    doc = build_clean_doc()
    doc.modelspace().add_line((float("nan"), 0.0), (300.0, 0.0), dxfattribs={"layer": "S-BEAM"})
    doc.saveas(dxf_path)

    proc, report = run_cli(dxf_path, json_path, ["--expected-units", "mm"])

    assert proc.returncode == 1
    assert report["verdict"] == "FAIL"
    assert report["checks"]["finite_coordinates"]["non_finite_count"] >= 1
    assert any("non-finite" in d for d in report["critical_defects"])


# ---------------------------------------------------------------------------
# 3. Minor / --strict Failures (PASS without --strict, FAIL with --strict)
# ---------------------------------------------------------------------------


def test_minor_unlocked_viewport(tmp_path: Path) -> None:
    dxf_path = tmp_path / "unlocked_vp.dxf"
    json_path_norm = tmp_path / "unlocked_vp_norm.json"
    json_path_strict = tmp_path / "unlocked_vp_strict.json"
    doc = build_clean_doc()
    for vp in doc.paperspace().query("VIEWPORT"):
        if getattr(vp.dxf, "id", 0) != 1:
            vp.dxf.flags &= ~const.VSF_LOCK_ZOOM
    doc.saveas(dxf_path)

    proc_norm, rep_norm = run_cli(dxf_path, json_path_norm, ["--expected-units", "mm"])
    proc_strict, rep_strict = run_cli(dxf_path, json_path_strict, ["--expected-units", "mm", "--strict"])

    assert proc_norm.returncode == 0
    assert rep_norm["verdict"] == "PASS"
    assert rep_norm["checks"]["paperspace"]["unlocked_viewport_count"] == 1
    assert any("zoom-locked" in d for d in rep_norm["minor_defects"])

    assert proc_strict.returncode == 1
    assert rep_strict["verdict"] == "FAIL"


def test_minor_plotting_viewport_layer(tmp_path: Path) -> None:
    dxf_path = tmp_path / "plotting_vp.dxf"
    json_path_norm = tmp_path / "plotting_vp_norm.json"
    json_path_strict = tmp_path / "plotting_vp_strict.json"
    doc = build_clean_doc()
    for vp in doc.paperspace().query("VIEWPORT"):
        if getattr(vp.dxf, "id", 0) != 1:
            vp.dxf.layer = "S-BEAM"  # plotting layer (plot=1)
    doc.saveas(dxf_path)

    proc_norm, rep_norm = run_cli(dxf_path, json_path_norm, ["--expected-units", "mm"])
    proc_strict, rep_strict = run_cli(dxf_path, json_path_strict, ["--expected-units", "mm", "--strict"])

    assert proc_norm.returncode == 0
    assert rep_norm["verdict"] == "PASS"
    assert rep_norm["checks"]["paperspace"]["plotting_viewport_layer_count"] == 1
    assert any("plotting layer" in d for d in rep_norm["minor_defects"])

    assert proc_strict.returncode == 1
    assert rep_strict["verdict"] == "FAIL"


@pytest.mark.parametrize(
    "kind,placeholder_text",
    [
        ("attrib", "TBD"),
        ("text", "DWG NO: XXX"),
        ("mtext", "{\\fArial;INSERT TITLE HERE}"),
        ("text", "DATE: [TBD]"),
        ("text", "TODO: verify rebar"),
        ("attrib", "PLACEHOLDER"),
    ],
)
def test_minor_title_block_placeholders(tmp_path: Path, kind: str, placeholder_text: str) -> None:
    dxf_path = tmp_path / f"placeholder_{kind}.dxf"
    json_path_norm = tmp_path / f"placeholder_{kind}_norm.json"
    json_path_strict = tmp_path / f"placeholder_{kind}_strict.json"
    doc = build_clean_doc()
    psp = doc.paperspace()

    if kind == "attrib":
        for ins in psp.query("INSERT"):
            for attrib in ins.attribs:
                if attrib.dxf.tag == "PROJECT":
                    attrib.dxf.text = placeholder_text
    elif kind == "text":
        psp.add_text(
            placeholder_text,
            dxfattribs={"insert": (50, 20), "height": 3.0, "layer": "G-ANNO-TTLB"},
        )
    elif kind == "mtext":
        psp.add_mtext(
            placeholder_text,
            dxfattribs={"insert": (50, 20), "char_height": 3.0, "layer": "G-ANNO-TTLB"},
        )
    doc.saveas(dxf_path)

    proc_norm, rep_norm = run_cli(dxf_path, json_path_norm, ["--expected-units", "mm"])
    proc_strict, rep_strict = run_cli(dxf_path, json_path_strict, ["--expected-units", "mm", "--strict"])

    assert proc_norm.returncode == 0
    assert rep_norm["verdict"] == "PASS"
    assert rep_norm["checks"]["paperspace"]["placeholder_text_count"] >= 1
    assert any("placeholder" in d for d in rep_norm["minor_defects"])

    assert proc_strict.returncode == 1
    assert rep_strict["verdict"] == "FAIL"


def test_minor_duplicate_line(tmp_path: Path) -> None:
    dxf_path = tmp_path / "dup_line.dxf"
    json_path_norm = tmp_path / "dup_line_norm.json"
    json_path_strict = tmp_path / "dup_line_strict.json"
    doc = build_clean_doc()
    msp = doc.modelspace()
    msp.add_line((0, 800), (300, 800), dxfattribs={"layer": "S-BEAM"})
    msp.add_line((300, 800), (0, 800), dxfattribs={"layer": "S-BEAM"})  # reversed duplicate
    doc.saveas(dxf_path)

    proc_norm, rep_norm = run_cli(dxf_path, json_path_norm, ["--expected-units", "mm"])
    proc_strict, rep_strict = run_cli(dxf_path, json_path_strict, ["--expected-units", "mm", "--strict"])

    assert proc_norm.returncode == 0
    assert rep_norm["verdict"] == "PASS"
    assert rep_norm["checks"]["duplicates"]["duplicate_count"] == 1
    assert any("duplicate" in d.lower() for d in rep_norm["minor_defects"])

    assert proc_strict.returncode == 1
    assert rep_strict["verdict"] == "FAIL"


def test_minor_hatch_non_bylayer_color(tmp_path: Path) -> None:
    dxf_path = tmp_path / "hatch_color7.dxf"
    json_path_norm = tmp_path / "hatch_color7_norm.json"
    json_path_strict = tmp_path / "hatch_color7_strict.json"
    doc = build_clean_doc()
    msp = doc.modelspace()
    # Default ezdxf hatch color is 7 (non-ByLayer) instead of 256
    hatch = msp.add_hatch(color=7, dxfattribs={"layer": "S-HATC"})
    hatch.paths.add_polyline_path(
        [(400, 0), (500, 0), (500, 100), (400, 100)],
        is_closed=True,
    )
    doc.saveas(dxf_path)

    proc_norm, rep_norm = run_cli(dxf_path, json_path_norm, ["--expected-units", "mm"])
    proc_strict, rep_strict = run_cli(dxf_path, json_path_strict, ["--expected-units", "mm", "--strict"])

    assert proc_norm.returncode == 0
    assert rep_norm["verdict"] == "PASS"
    assert rep_norm["checks"]["layer_hygiene"]["hatch_non_bylayer_color_count"] >= 1
    assert any("HATCH" in d and "color=256" in d for d in rep_norm["minor_defects"])

    assert proc_strict.returncode == 1
    assert rep_strict["verdict"] == "FAIL"
