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


@pytest.mark.parametrize("units,code,scale", [("mm",4,1), ("m",6,0.001), ("in",1,1/25.4), ("ft",2,1/304.8)])
def test_near_closed_unit_aware(tmp_path, units, code, scale):
    doc = build_clean_doc()
    doc.header["$INSUNITS"] = code
    doc.header["$MEASUREMENT"] = 1 if code in (4,6) else 0
    # Preserve fixture geometry and convert test outline only; other fixtures
    # are structurally valid in each unit because audit has no external scale.
    msp = doc.modelspace()
    x = 1000
    near = msp.add_lwpolyline([(x,0),(x+500*scale,0),(x+500*scale,500*scale),
                              (x,500*scale),(x,0.5*scale)], dxfattribs={"layer":"S-BEAM"})
    msp.add_lwpolyline([(x,1000),(x+500*scale,1000),(x,1000+10*scale)], dxfattribs={"layer":"S-BEAM"})
    msp.add_lwpolyline([(x,2000),(x+500*scale,2000),(x+500*scale,2000+500*scale),(x,2000+500*scale)],
                       close=True, dxfattribs={"layer":"S-BEAM"})
    # Deliberately open small tick with gap large relative to perimeter.
    msp.add_lwpolyline([(x,3000),(x+2*scale,3000),(x,3000+0.5*scale)], dxfattribs={"layer":"S-BEAM"})
    path = tmp_path/"loops.dxf"
    doc.saveas(path)
    proc, report = run_cli(path, tmp_path/"loops.json", ["--strict","--expected-units",units])
    check = report["checks"]["unclosed_loops"]
    assert proc.returncode == 1
    assert check["unclosed_count"] == 1
    defect = check["defects"][0]
    assert near.dxf.handle in defect["entity_ref"]
    assert defect["layer"] == "S-BEAM"
    assert defect["gap_distance"] == pytest.approx(0.5*scale)
    assert defect["vertex_count"] == 5


def test_near_closed_in_layout_and_block(tmp_path):
    doc = build_clean_doc()
    points = [(500,0),(900,0),(900,400),(500,0)]
    doc.paperspace().add_lwpolyline(points, dxfattribs={"layer":"G-ANNO-TTLB"})
    doc.blocks.new("OPEN_SHAPE").add_lwpolyline(points)
    path = tmp_path/"loops.dxf"
    doc.saveas(path)
    proc, report = run_cli(path, tmp_path/"loops.json", ["--strict"])
    assert proc.returncode == 1
    assert report["checks"]["unclosed_loops"]["unclosed_count"] == 2


def _plot_pdf(path):
    """Small valid one-page PDF with a classic cross-reference and page tree."""
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>",
               b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
               b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 842 595] /Resources << >> /Contents 4 0 R >>",
               b"<< /Length 0 >>\nstream\nendstream"]
    data = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, obj in enumerate(objects, 1):
        offsets.append(len(data))
        data.extend(f"{i} 0 obj\n".encode()+obj+b"\nendobj\n")
    xref = len(data)
    data.extend(b"xref\n0 5\n0000000000 65535 f \n")
    for offset in offsets:
        data.extend(f"{offset:010d} 00000 n \n".encode())
    data.extend(f"trailer\n<< /Root 1 0 R /Size 5 >>\nstartxref\n{xref}\n%%EOF\n".encode())
    path.write_bytes(data)
    return bytes(data)


def test_verify_pdf_valid_readonly_no_optional_imports(tmp_path):
    import hashlib
    dxf, pdf, out = [tmp_path/name for name in ("drawing.dxf","plot.pdf","audit.json")]
    build_clean_doc().saveas(dxf)
    original = _plot_pdf(pdf)
    stamp = pdf.stat().st_mtime_ns
    # Prove stdlib PDF verification on CI without both optional packages.
    harness = f"""
import sys
class Block:
    def find_spec(self, name, *a, **kw):
        if name.split('.')[0] in ('matplotlib', 'pypdf'):
            raise ImportError('blocked by test')
sys.meta_path.insert(0, Block())
sys.path.insert(0, {str(SCRIPT_PATH.parent)!r})
import cad_audit
rc = cad_audit.main([{str(dxf)!r}, '--strict','--verify-pdf',{str(pdf)!r},'--json-out',{str(out)!r}])
assert 'matplotlib' not in sys.modules and 'pypdf' not in sys.modules
sys.exit(rc)
"""
    proc = subprocess.run([sys.executable, "-c", harness], capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr + proc.stdout
    check = json.loads(out.read_text())["checks"]["pdf_verification"]
    assert check["verified"] is True and check["page_count"] == 1
    assert check["page_dimensions_pt"] == [[842,595]]
    assert check["sha256"] == hashlib.sha256(original).hexdigest()
    assert check["size_bytes"] == len(original)
    assert check["method"] == "stdlib_classic_xref"
    assert pdf.stat().st_mtime_ns == stamp and pdf.read_bytes() == original


@pytest.mark.parametrize("kind", ["missing", "empty", "fake", "truncated", "bad_xref", "zero_dimensions"])
def test_verify_pdf_invalid(tmp_path, kind):
    dxf = tmp_path/"drawing.dxf"
    pdf = tmp_path/"plot.pdf"
    build_clean_doc().saveas(dxf)
    if kind == "empty":
        pdf.write_bytes(b"")
    elif kind == "fake":
        pdf.write_bytes(b"%PDF-1.4\n/Type /Page\nstartxref\n10\n%%EOF")
    elif kind != "missing":
        data = _plot_pdf(pdf)
        if kind == "truncated":
            data = data[:-25]
        elif kind == "bad_xref":
            data = data.replace(b"0000000009 00000 n", b"0000000001 00000 n")
        elif kind == "zero_dimensions":
            data = data.replace(b"842 595", b"000 595")
        pdf.write_bytes(data)
    proc, report = run_cli(dxf, tmp_path/"audit.json", ["--verify-pdf",str(pdf)])
    assert proc.returncode == 1
    assert not report["checks"]["pdf_verification"]["verified"]


@pytest.mark.parametrize("flag,alias", [("--pdf-out","same"),("--json-out","symlink"),("--pdf-out","hardlink"),("--render-dir","png")])
def test_verify_pdf_rejects_output_alias(tmp_path, flag, alias):
    dxf = tmp_path/"drawing.dxf"
    pdf = tmp_path/"plot.pdf"
    build_clean_doc().saveas(dxf)
    original = _plot_pdf(pdf)
    stamp = pdf.stat().st_mtime_ns
    output = pdf if alias == "same" else tmp_path/"alias"
    if alias == "symlink":
        output.symlink_to(pdf)
    elif alias == "hardlink":
        output.hardlink_to(pdf)
    elif alias == "png":
        output.mkdir()
        (output/"modelspace.png").symlink_to(pdf)
    proc = subprocess.run([sys.executable, str(SCRIPT_PATH),str(dxf),"--verify-pdf",str(pdf),flag,str(output)],
                          capture_output=True, text=True)
    assert proc.returncode == 1 and "aliases --verify-pdf" in proc.stderr
    assert pdf.read_bytes() == original and pdf.stat().st_mtime_ns == stamp


def test_plot_pdf_then_verify_existing(tmp_path):
    dxf = tmp_path/"drawing.dxf"
    pdf = tmp_path/"plot.pdf"
    doc = build_clean_doc()
    doc.modelspace().add_lwpolyline([(900,0),(1200,0),(901,10)], close=True,
                                   dxfattribs={"layer":"S-BEAM"})
    doc.saveas(dxf)
    proc, report = run_cli(dxf, tmp_path/"plot.json", ["--pdf-out",str(pdf),"--strict"])
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert report["renders"]["pdf"] == str(pdf)
    original, stamp = pdf.read_bytes(), pdf.stat().st_mtime_ns
    proc, report = run_cli(dxf, tmp_path/"verify.json", ["--verify-pdf",str(pdf),"--strict"])
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert report["checks"]["pdf_verification"]["verified"]
    assert pdf.read_bytes() == original and pdf.stat().st_mtime_ns == stamp
