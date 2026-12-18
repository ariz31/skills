#!/usr/bin/env python3
"""Deterministic CAD/DXF Audit and Visual QA Rendering CLI.

Usage:
    python3 cad_audit.py <input.dxf> [--render-dir <dir>] [--pdf-out <path.pdf>]
                         [--json-out <path.json>] [--expected-units mm|m|in|ft]
                         [--strict]

Exit codes:
    0 - PASS (zero critical defects; in --strict mode, zero promoted minor defects)
    1 - FAIL (critical defects found, or missing file / missing dependencies / read error)
"""

from __future__ import annotations

import argparse
import datetime
import json
import hashlib
import io
import math
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

# DXF $INSUNITS mapping (AutoCAD standard codes)
INSUNITS_MAP: Dict[int, str] = {
    0: "unitless",
    1: "in",
    2: "ft",
    3: "mi",
    4: "mm",
    5: "cm",
    6: "m",
    7: "km",
    8: "uin",
    9: "mil",
    10: "yd",
    11: "angstrom",
    12: "nm",
    13: "um",
    14: "dm",
    15: "dam",
    16: "hm",
    17: "gm",
    18: "au",
    19: "ly",
    20: "pc",
}

EXPECTED_UNIT_TO_CODE: Dict[str, int] = {
    "in": 1,
    "ft": 2,
    "mm": 4,
    "m": 6,
}

METRIC_UNIT_CODES = {4, 5, 6, 7, 11, 12, 13, 14, 15, 16, 17}
IMPERIAL_UNIT_CODES = {1, 2, 3, 8, 9, 10}

ACADVER_MAP: Dict[str, str] = {
    "AC1009": "R12",
    "AC1015": "R2000",
    "AC1018": "R2004",
    "AC1021": "R2007",
    "AC1024": "R2010",
    "AC1027": "R2013",
    "AC1032": "R2018",
}

LUNITS_MAP: Dict[int, str] = {
    1: "Scientific",
    2: "Decimal",
    3: "Engineering",
    4: "Architectural",
    5: "Fractional",
}

ZERO_LEN_TOL = 1e-6
DUPLICATE_TOL = 1e-4
ANGLE_TOL_DEG = 1e-3
HATCH_CLOSE_TOL = 1e-3
MAX_REPORTED_SAMPLES = 25

# DXF VIEWPORT status flag bit for Display Locked (ezdxf.const.VSF_LOCK_ZOOM)
VSF_LOCK_ZOOM = 16384

# Unresolved placeholder tokens in Paper Space title blocks / annotations
PLACEHOLDER_PATTERN = re.compile(
    r"(\[TBD\]|\bTBD\b|\bXXX+\b|\bTODO\b|\bPLACEHOLDER\b|\bINSERT\s+)",
    re.IGNORECASE,
)


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Deterministic DXF CAD audit and PNG/PDF visual QA renderer."
    )
    parser.add_argument("input_dxf", help="Path to the input .dxf file to audit.")
    parser.add_argument(
        "--render-dir",
        default=None,
        help="Directory to write high-DPI Model Space and Paper Space PNG previews.",
    )
    parser.add_argument(
        "--pdf-out",
        default=None,
        help="Output path for plotted PDF (Paper Space layouts or Model Space).",
    )
    parser.add_argument("--verify-pdf", help="Read-only structural verification of an existing plotted PDF.")
    parser.add_argument(
        "--json-out",
        default=None,
        help="Output path for structured JSON audit report.",
    )
    parser.add_argument(
        "--expected-units",
        choices=["mm", "m", "in", "ft"],
        default=None,
        help="Expected drawing units ($INSUNITS) to enforce.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Promote minor CAD hygiene defects to FAIL status.",
    )
    return parser.parse_args(argv)


def check_dependencies(need_render: bool) -> Tuple[Any, Optional[Any]]:
    """Import ezdxf (always) and matplotlib (only when rendering is requested)."""
    missing: List[str] = []
    ezdxf_mod = None
    mpl_mod = None

    try:
        import ezdxf as _ezdxf  # type: ignore

        ezdxf_mod = _ezdxf
    except ImportError:
        missing.append("ezdxf")

    if need_render:
        try:
            import matplotlib as _mpl  # type: ignore

            _mpl.use("Agg")
            mpl_mod = _mpl
        except ImportError:
            missing.append("matplotlib")

    if missing:
        pkgs = " ".join(missing)
        sys.stderr.write(
            f"[ERROR] Missing required Python package(s): {', '.join(missing)}.\n"
            f"Install them with:\n"
            f"    pip install {pkgs}\n"
        )
        sys.exit(1)

    return ezdxf_mod, mpl_mod


def is_finite_num(val: Any) -> bool:
    try:
        return math.isfinite(float(val))
    except (TypeError, ValueError):
        return False


def is_finite_point(pt: Any) -> bool:
    if pt is None:
        return True
    try:
        coords = list(pt)
    except TypeError:
        return is_finite_num(pt)
    return all(is_finite_num(c) for c in coords)


def dist_2d(p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])


def dist_3d(p1: Sequence[float], p2: Sequence[float]) -> float:
    x1, y1 = float(p1[0]), float(p1[1])
    z1 = float(p1[2]) if len(p1) > 2 else 0.0
    x2, y2 = float(p2[0]), float(p2[1])
    z2 = float(p2[2]) if len(p2) > 2 else 0.0
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2 + (z2 - z1) ** 2)


def quantize(val: float, tol: float) -> int:
    return int(round(val / tol))


def safe_filename(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", name.strip())
    return cleaned.strip("_") or "layout"


def entity_ref(entity: Any) -> str:
    handle = getattr(entity.dxf, "handle", "?")
    layer = getattr(entity.dxf, "layer", "?")
    return f"{entity.dxftype()}(handle={handle}, layer={layer})"


# ---------------------------------------------------------------------------
# Deterministic Checks (1 - 10)
# ---------------------------------------------------------------------------


def check_doc_audit(doc: Any) -> Dict[str, Any]:
    """Check 1: ezdxf doc.audit() error and fix counts."""
    auditor = doc.audit()
    errors = [
        f"{getattr(err, 'code', 'ERR')}: {getattr(err, 'message', str(err))}"
        for err in auditor.errors
    ]
    fixes = [
        f"{getattr(fix, 'code', 'FIX')}: {getattr(fix, 'message', str(fix))}"
        for fix in auditor.fixes
    ]
    return {
        "error_count": len(errors),
        "fix_count": len(fixes),
        "errors_sample": errors[:MAX_REPORTED_SAMPLES],
        "fixes_sample": fixes[:MAX_REPORTED_SAMPLES],
    }


def check_header(doc: Any, expected_units: Optional[str]) -> Dict[str, Any]:
    """Check 2: Header variables ($ACADVER, $INSUNITS, $MEASUREMENT, $LUNITS)."""
    header = doc.header
    acadver = header.get("$ACADVER", None)
    insunits = header.get("$INSUNITS", None)
    measurement = header.get("$MEASUREMENT", None)
    lunits = header.get("$LUNITS", None)

    insunits_name = INSUNITS_MAP.get(insunits, "invalid") if isinstance(insunits, int) else "missing"
    acadver_name = ACADVER_MAP.get(acadver, "unknown") if acadver else "missing"
    lunits_name = LUNITS_MAP.get(lunits, "unknown") if isinstance(lunits, int) else "missing"

    critical: List[str] = []
    minor: List[str] = []
    warnings: List[str] = []

    if insunits is None or not isinstance(insunits, int) or insunits not in INSUNITS_MAP or insunits == 0:
        critical.append(
            f"Missing or invalid $INSUNITS header value ({insunits!r} -> {insunits_name})."
        )
    elif expected_units is not None:
        expected_code = EXPECTED_UNIT_TO_CODE[expected_units]
        if insunits != expected_code:
            critical.append(
                f"$INSUNITS mismatch: found {insunits} ({insunits_name}), "
                f"expected {expected_code} ({expected_units})."
            )

    if isinstance(insunits, int) and insunits in METRIC_UNIT_CODES:
        if measurement is not None and measurement != 1:
            minor.append(
                f"$MEASUREMENT is {measurement} (Imperial) but $INSUNITS is {insunits} ({insunits_name}, Metric)."
            )
        if lunits in (3, 4):
            minor.append(
                f"$LUNITS is {lunits} ({lunits_name}) which conflicts with Metric $INSUNITS ({insunits_name})."
            )
    elif isinstance(insunits, int) and insunits in IMPERIAL_UNIT_CODES:
        if measurement is not None and measurement != 0:
            minor.append(
                f"$MEASUREMENT is {measurement} (Metric) but $INSUNITS is {insunits} ({insunits_name}, Imperial)."
            )

    if measurement is None:
        warnings.append("$MEASUREMENT header variable is not explicitly set.")
    if lunits is None:
        warnings.append("$LUNITS header variable is not explicitly set.")
    if acadver not in ACADVER_MAP:
        warnings.append(f"Unrecognized or missing $ACADVER ({acadver!r}).")

    return {
        "acadver": acadver,
        "acadver_release": acadver_name,
        "insunits": insunits,
        "insunits_name": insunits_name,
        "measurement": measurement,
        "lunits": lunits,
        "lunits_name": lunits_name,
        "expected_units": expected_units,
        "critical": critical,
        "minor": minor,
        "warnings": warnings,
    }


def check_inventory_and_extents(ezdxf_mod: Any, msp: Any) -> Dict[str, Any]:
    """Check 3: Model Space entity inventory by layer/type and bounding box."""
    by_type: Counter[str] = Counter()
    by_layer: Counter[str] = Counter()
    total = 0

    for entity in msp:
        total += 1
        by_type[entity.dxftype()] += 1
        by_layer[getattr(entity.dxf, "layer", "0")] += 1

    bbox_dict: Optional[Dict[str, float]] = None
    bbox_error: Optional[str] = None
    if total > 0:
        try:
            from ezdxf import bbox as ez_bbox  # type: ignore

            ext = ez_bbox.extents(msp, fast=False)
            if ext.has_data:
                extmin = ext.extmin
                extmax = ext.extmax
                if is_finite_point(extmin) and is_finite_point(extmax):
                    bbox_dict = {
                        "min_x": round(float(extmin.x), 6),
                        "min_y": round(float(extmin.y), 6),
                        "min_z": round(float(extmin.z), 6),
                        "max_x": round(float(extmax.x), 6),
                        "max_y": round(float(extmax.y), 6),
                        "max_z": round(float(extmax.z), 6),
                        "width": round(float(extmax.x - extmin.x), 6),
                        "height": round(float(extmax.y - extmin.y), 6),
                        "depth": round(float(extmax.z - extmin.z), 6),
                    }
        except Exception as exc:
            bbox_error = str(exc)

    return {
        "total_entities": total,
        "layer_count": len(by_layer),
        "by_type": dict(sorted(by_type.items())),
        "by_layer": dict(sorted(by_layer.items())),
        "bbox": bbox_dict,
        "bbox_error": bbox_error,
    }


def check_finite_coordinates(doc: Any) -> Dict[str, Any]:
    """Check 4: Detect NaN or Inf coordinates across Model Space and Paper Space."""
    non_finite: List[str] = []

    def inspect_layout(layout: Any, space_label: str) -> None:
        for entity in layout:
            dtype = entity.dxftype()
            bad = False
            try:
                if dtype == "LINE":
                    if not (is_finite_point(entity.dxf.start) and is_finite_point(entity.dxf.end)):
                        bad = True
                elif dtype == "LWPOLYLINE":
                    for pt in entity.get_points():
                        if not is_finite_point(pt):
                            bad = True
                            break
                elif dtype == "POLYLINE":
                    for v in entity.vertices:
                        if not is_finite_point(v.dxf.location):
                            bad = True
                            break
                elif dtype in ("CIRCLE", "ARC"):
                    if not (is_finite_point(entity.dxf.center) and is_finite_num(entity.dxf.radius)):
                        bad = True
                    if dtype == "ARC" and not (
                        is_finite_num(entity.dxf.start_angle) and is_finite_num(entity.dxf.end_angle)
                    ):
                        bad = True
                elif dtype == "ELLIPSE":
                    if not (
                        is_finite_point(entity.dxf.center)
                        and is_finite_point(entity.dxf.major_axis)
                        and is_finite_num(entity.dxf.ratio)
                    ):
                        bad = True
                elif dtype == "SPLINE":
                    for pt in entity.control_points:
                        if not is_finite_point(pt):
                            bad = True
                            break
                    if not bad:
                        for pt in entity.fit_points:
                            if not is_finite_point(pt):
                                bad = True
                                break
                elif dtype in ("TEXT", "MTEXT"):
                    if not is_finite_point(entity.dxf.insert):
                        bad = True
                    height_attr = "height" if dtype == "TEXT" else "char_height"
                    if entity.dxf.hasattr(height_attr) and not is_finite_num(
                        getattr(entity.dxf, height_attr)
                    ):
                        bad = True
                elif dtype == "INSERT":
                    if not is_finite_point(entity.dxf.insert):
                        bad = True
                    for attr in ("xscale", "yscale", "zscale", "rotation"):
                        if entity.dxf.hasattr(attr) and not is_finite_num(getattr(entity.dxf, attr)):
                            bad = True
                            break
                elif dtype == "HATCH":
                    for path in entity.paths:
                        ptype = path.__class__.__name__
                        if ptype == "PolylinePath":
                            for v in path.vertices:
                                if not is_finite_point(v):
                                    bad = True
                                    break
                        elif ptype == "EdgePath":
                            for edge in path.edges:
                                for attr in ("start", "end", "center", "radius", "major_axis", "ratio"):
                                    if hasattr(edge, attr):
                                        val = getattr(edge, attr)
                                        if not is_finite_point(val):
                                            bad = True
                                            break
                                if bad:
                                    break
                        if bad:
                            break
                elif dtype in ("3DFACE", "SOLID", "TRACE"):
                    for attr in ("vtx0", "vtx1", "vtx2", "vtx3"):
                        if entity.dxf.hasattr(attr) and not is_finite_point(getattr(entity.dxf, attr)):
                            bad = True
                            break
                elif dtype == "POINT":
                    if not is_finite_point(entity.dxf.location):
                        bad = True
                elif dtype == "LEADER":
                    for v in entity.vertices:
                        if not is_finite_point(v):
                            bad = True
                            break
                elif dtype == "DIMENSION":
                    for attr in ("defpoint", "defpoint2", "defpoint3", "defpoint4", "text_midpoint"):
                        if entity.dxf.hasattr(attr) and not is_finite_point(getattr(entity.dxf, attr)):
                            bad = True
                            break
            except Exception as exc:
                non_finite.append(f"{space_label}:{entity_ref(entity)} coordinate read error: {exc}")
                continue

            if bad:
                non_finite.append(f"{space_label}:{entity_ref(entity)} contains NaN/Inf coordinate.")

    for layout in doc.layouts:
        label = "Model" if layout.is_modelspace else f"Layout:{layout.name}"
        inspect_layout(layout, label)

    return {
        "non_finite_count": len(non_finite),
        "samples": non_finite[:MAX_REPORTED_SAMPLES],
    }


def check_degenerate_entities(msp: Any) -> Dict[str, Any]:
    """Check 5: Zero-length lines/polylines, non-positive radii, zero-height text."""
    degenerate: List[str] = []

    for entity in msp:
        dtype = entity.dxftype()
        try:
            if dtype == "LINE":
                length = dist_3d(entity.dxf.start, entity.dxf.end)
                if math.isfinite(length) and length < ZERO_LEN_TOL:
                    degenerate.append(f"{entity_ref(entity)} zero-length line (len={length:.2e}).")
            elif dtype == "LWPOLYLINE":
                pts = [(float(p[0]), float(p[1])) for p in entity.get_points("xy")]
                if len(pts) < 2:
                    degenerate.append(f"{entity_ref(entity)} has fewer than 2 vertices ({len(pts)}).")
                else:
                    total_len = sum(dist_2d(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
                    if entity.closed:
                        total_len += dist_2d(pts[-1], pts[0])
                    if math.isfinite(total_len) and total_len < ZERO_LEN_TOL:
                        degenerate.append(
                            f"{entity_ref(entity)} zero-length LWPOLYLINE (len={total_len:.2e})."
                        )
            elif dtype == "POLYLINE":
                verts = [tuple(v.dxf.location) for v in entity.vertices]
                if len(verts) < 2:
                    degenerate.append(f"{entity_ref(entity)} has fewer than 2 vertices ({len(verts)}).")
                else:
                    total_len = sum(dist_3d(verts[i], verts[i + 1]) for i in range(len(verts) - 1))
                    if getattr(entity, "is_closed", False):
                        total_len += dist_3d(verts[-1], verts[0])
                    if math.isfinite(total_len) and total_len < ZERO_LEN_TOL:
                        degenerate.append(
                            f"{entity_ref(entity)} zero-length POLYLINE (len={total_len:.2e})."
                        )
            elif dtype == "CIRCLE":
                r = float(entity.dxf.radius)
                if math.isfinite(r) and r <= 0.0:
                    degenerate.append(f"{entity_ref(entity)} non-positive radius ({r}).")
            elif dtype == "ARC":
                r = float(entity.dxf.radius)
                if math.isfinite(r) and r <= 0.0:
                    degenerate.append(f"{entity_ref(entity)} non-positive radius ({r}).")
                else:
                    sweep = (float(entity.dxf.end_angle) - float(entity.dxf.start_angle)) % 360.0
                    if sweep < ZERO_LEN_TOL and float(entity.dxf.start_angle) == float(
                        entity.dxf.end_angle
                    ):
                        degenerate.append(f"{entity_ref(entity)} zero angular sweep.")
            elif dtype == "ELLIPSE":
                major_len = dist_3d((0.0, 0.0, 0.0), entity.dxf.major_axis)
                ratio = float(entity.dxf.ratio)
                if major_len < ZERO_LEN_TOL or ratio <= 0.0:
                    degenerate.append(
                        f"{entity_ref(entity)} degenerate ellipse (major={major_len:.2e}, ratio={ratio})."
                    )
            elif dtype == "TEXT":
                h = float(getattr(entity.dxf, "height", 0.0))
                if h <= 0.0:
                    degenerate.append(f"{entity_ref(entity)} non-positive text height ({h}).")
            elif dtype == "MTEXT":
                h = float(getattr(entity.dxf, "char_height", 0.0))
                if h <= 0.0:
                    degenerate.append(f"{entity_ref(entity)} non-positive mtext char_height ({h}).")
        except Exception:
            continue

    return {
        "degenerate_count": len(degenerate),
        "samples": degenerate[:MAX_REPORTED_SAMPLES],
    }


# One millimetre in supported physical drawing units; relative cap avoids
# classifying short, deliberately open leader/tick paths as closed polygons.
_MM_PER_UNIT = {1: 25.4, 2: 304.8, 3: 1609344, 4: 1, 5: 10, 6: 1000,
                7: 1e6, 8: 0.0000254, 9: 0.0254, 10: 914.4, 11: 1e-7,
                12: 1e-6, 13: 0.001, 14: 100, 15: 10000, 16: 100000,
                17: 1e12, 18: 149597870700000, 19: 9.4607304725808e18,
                20: 3.085677581491367e19}


def check_unclosed_loops(doc: Any) -> Dict[str, Any]:
    """Flag near-closed open polylines before doc.audit() can change them."""
    unit = int(doc.header.get("$INSUNITS", 0))
    tol = 1 / _MM_PER_UNIT[unit] if unit in _MM_PER_UNIT else 0.0
    defects = []
    # Blocks use local coordinates; include them once, not once per INSERT.
    layouts = list(doc.layouts) + [b for b in doc.blocks if not b.name.lower().startswith(("*model_space", "*paper_space"))]
    for layout in layouts:
        for entity in layout.query("LWPOLYLINE"):
            if entity.closed:
                continue
            pts = [(float(x), float(y)) for x, y in entity.get_points("xy")]
            if len(pts) < 3 or not all(is_finite_point(pt) for pt in pts):
                continue
            perimeter = sum(dist_2d(a, b) for a, b in zip(pts, pts[1:]))
            gap = dist_2d(pts[0], pts[-1])
            effective = min(tol, perimeter * 0.001)
            if perimeter > 0 and gap <= effective:
                defects.append({"entity_ref": entity_ref(entity), "layer": entity.dxf.layer,
                                "gap_distance": gap, "vertex_count": len(pts),
                                "layout": layout.name, "tolerance": effective})
    return {"unclosed_count": len(defects), "unit_tolerance": tol, "defects": defects}


def _same_file(a: Path, b: Path) -> bool:
    if a.resolve() == b.resolve():
        return True
    try:
        return a.samefile(b)
    except OSError:
        return False


def _classic_pdf_pages(data: bytes, offset: int) -> List[List[float]]:
    """Validate the classic xref/page tree of ordinary vector plot PDFs.

    Reject unsupported compressed/incremental formats unless a real parser is
    available; never treat a page-looking string in a content stream as a page.
    """
    if not data[offset:].startswith(b"xref"):
        raise NotImplementedError("classic xref unavailable")
    table, sep, trailer = data[offset+4:].partition(b"trailer")
    if not sep or re.search(rb"/(?:Prev|XRefStm|Encrypt)\b", trailer):
        raise NotImplementedError("incremental/hybrid/encrypted PDF requires parser")
    lines = table.strip().splitlines()
    objects = {}
    cursor = 0
    while cursor < len(lines):
        first, count = map(int, lines[cursor].split())
        cursor += 1
        if first < 0 or count < 0 or count > len(lines) - cursor:
            raise ValueError("invalid xref subsection")
        for n in range(first, first+count):
            m = re.fullmatch(rb"(\d{10})\s+(\d{5})\s+([nf])\s*", lines[cursor])
            cursor += 1
            if not m:
                raise ValueError("invalid xref entry")
            if m[3] == b"n":
                start, gen = int(m[1]), int(m[2])
                prefix = re.match(rb"(\d+)\s+(\d+)\s+obj\b", data[start:])
                if start >= offset or not prefix or (int(prefix[1]), int(prefix[2])) != (n, gen):
                    raise ValueError("invalid object offset")
                end = data.find(b"endobj", start + prefix.end(), offset)
                if end < 0:
                    raise ValueError("unterminated object")
                objects[n, gen] = data[start + prefix.end():end]
    def ref(body, key):
        m = re.search(rb"/" + key + rb"\s+(\d+)\s+(\d+)\s+R\b", body)
        if not m:
            raise ValueError("missing " + key.decode())
        return int(m[1]), int(m[2])
    root = objects[ref(trailer, b"Root")]
    if not re.search(rb"/Type\s*/Catalog\b", root):
        raise ValueError("invalid catalog")
    pages = []
    visited = set()
    def walk(node, inherited=None, depth=0):
        if node in visited or depth > 100:
            raise ValueError("cyclic or excessively deep page tree")
        visited.add(node)
        obj = objects[node]
        box = re.search(rb"/MediaBox\s*\[([^]]+)\]", obj)
        bounds = [float(v) for v in box[1].split()] if box else inherited
        if re.search(rb"/Type\s*/Page\b", obj):
            if not bounds or len(bounds) != 4 or not all(map(math.isfinite, bounds)) or bounds[2] <= bounds[0] or bounds[3] <= bounds[1]:
                raise ValueError("missing or invalid page dimensions")
            pages.append(bounds)
            return 1
        kids = re.search(rb"/Kids\s*\[([^]]*)\]", obj)
        count = re.search(rb"/Count\s+(\d+)\b", obj)
        if not re.search(rb"/Type\s*/Pages\b", obj) or not kids or not count:
            raise ValueError("invalid page tree")
        refs = re.findall(rb"(\d+)\s+(\d+)\s+R\b", kids[1])
        if re.sub(rb"\d+\s+\d+\s+R\b", b"", kids[1]).strip():
            raise ValueError("invalid page references")
        total = sum(walk((int(a), int(b)), bounds, depth+1) for a,b in refs)
        if total != int(count[1]):
            raise ValueError("page count mismatch")
        return total
    walk(ref(root, b"Pages"))
    return pages


def verify_existing_pdf(path: Path) -> Dict[str, Any]:
    result = {"path": str(path), "verified": False, "size_bytes": 0,
              "sha256": None, "page_count": 0, "page_dimensions_pt": [],
              "method": None, "error": None}
    try:
        if not path.is_file():
            raise ValueError("PDF is missing or not a regular file")
        before = path.stat()
        data = path.read_bytes()
        result.update(size_bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
        if not re.match(rb"%PDF-[12]\.\d(?:\r|\n)", data):
            raise ValueError("invalid PDF header")
        tail = re.search(rb"startxref\s+(\d+)\s+%%EOF\s*\Z", data)
        if not tail or not 0 < int(tail[1]) < len(data):
            raise ValueError("missing or invalid PDF trailer/EOF")
        try:
            pages = _classic_pdf_pages(data, int(tail[1]))
            result["method"] = "stdlib_classic_xref"
        except NotImplementedError as exc:
            # The stdlib check intentionally handles ordinary classic plots.
            # A real parser may support additional formats, but is not required.
            try:
                from pypdf import PdfReader
            except ImportError:
                raise ValueError(f"PDF structural check failed: {exc}") from exc
            reader = PdfReader(io.BytesIO(data), strict=True)
            if reader.is_encrypted:
                raise ValueError("encrypted PDF cannot be verified")
            pages = [[float(v) for v in page.mediabox] for page in reader.pages]
            result["method"] = "pypdf"
        if not pages or any(len(b) != 4 or not all(map(math.isfinite,b)) or b[2] <= b[0] or b[3] <= b[1] for b in pages):
            raise ValueError("no readable pages with positive dimensions")
        after = path.stat()
        if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns):
            raise ValueError("PDF changed during verification")
        result.update(verified=True, page_count=len(pages),
                      page_dimensions_pt=[[b[2]-b[0], b[3]-b[1]] for b in pages])
    except Exception as exc:
        result["error"] = str(exc)
    return result


def check_duplicates(msp: Any) -> Dict[str, Any]:
    """Check 6: Exact/near-duplicate LINE, CIRCLE, ARC, LWPOLYLINE within 1e-4 tolerance."""
    duplicates: List[str] = []

    line_buckets: Dict[Tuple[int, ...], List[Tuple[str, Tuple[float, float, float], Tuple[float, float, float]]]] = defaultdict(list)
    circle_buckets: Dict[Tuple[int, ...], List[Tuple[str, Tuple[float, float, float], float]]] = defaultdict(list)
    arc_buckets: Dict[Tuple[int, ...], List[Tuple[str, Tuple[float, float, float], float, float, float]]] = defaultdict(list)
    lwpoly_seen: Dict[Tuple[Any, ...], str] = {}

    bucket_size = DUPLICATE_TOL * 10.0

    for entity in msp:
        dtype = entity.dxftype()
        ref = entity_ref(entity)
        try:
            if dtype == "LINE":
                p1 = (float(entity.dxf.start.x), float(entity.dxf.start.y), float(entity.dxf.start.z))
                p2 = (float(entity.dxf.end.x), float(entity.dxf.end.y), float(entity.dxf.end.z))
                if not (is_finite_point(p1) and is_finite_point(p2)):
                    continue
                if p2 < p1:
                    p1, p2 = p2, p1
                key = (
                    quantize(p1[0], bucket_size),
                    quantize(p1[1], bucket_size),
                    quantize(p2[0], bucket_size),
                    quantize(p2[1], bucket_size),
                )
                matched = None
                for other_ref, op1, op2 in line_buckets[key]:
                    if dist_3d(p1, op1) <= DUPLICATE_TOL and dist_3d(p2, op2) <= DUPLICATE_TOL:
                        matched = other_ref
                        break
                if matched:
                    duplicates.append(f"Duplicate LINE: {ref} matches {matched}")
                else:
                    line_buckets[key].append((ref, p1, p2))

            elif dtype == "CIRCLE":
                c = (float(entity.dxf.center.x), float(entity.dxf.center.y), float(entity.dxf.center.z))
                r = float(entity.dxf.radius)
                if not (is_finite_point(c) and is_finite_num(r)):
                    continue
                key = (
                    quantize(c[0], bucket_size),
                    quantize(c[1], bucket_size),
                    quantize(r, bucket_size),
                )
                matched = None
                for other_ref, oc, orad in circle_buckets[key]:
                    if dist_3d(c, oc) <= DUPLICATE_TOL and abs(r - orad) <= DUPLICATE_TOL:
                        matched = other_ref
                        break
                if matched:
                    duplicates.append(f"Duplicate CIRCLE: {ref} matches {matched}")
                else:
                    circle_buckets[key].append((ref, c, r))

            elif dtype == "ARC":
                c = (float(entity.dxf.center.x), float(entity.dxf.center.y), float(entity.dxf.center.z))
                r = float(entity.dxf.radius)
                sa = float(entity.dxf.start_angle) % 360.0
                ea = float(entity.dxf.end_angle) % 360.0
                if not (is_finite_point(c) and is_finite_num(r) and is_finite_num(sa) and is_finite_num(ea)):
                    continue
                key = (
                    quantize(c[0], bucket_size),
                    quantize(c[1], bucket_size),
                    quantize(r, bucket_size),
                )
                matched = None
                for other_ref, oc, orad, osa, oea in arc_buckets[key]:
                    if (
                        dist_3d(c, oc) <= DUPLICATE_TOL
                        and abs(r - orad) <= DUPLICATE_TOL
                        and abs(sa - osa) <= ANGLE_TOL_DEG
                        and abs(ea - oea) <= ANGLE_TOL_DEG
                    ):
                        matched = other_ref
                        break
                if matched:
                    duplicates.append(f"Duplicate ARC: {ref} matches {matched}")
                else:
                    arc_buckets[key].append((ref, c, r, sa, ea))

            elif dtype == "LWPOLYLINE":
                pts = [
                    (quantize(float(p[0]), DUPLICATE_TOL), quantize(float(p[1]), DUPLICATE_TOL))
                    for p in entity.get_points("xy")
                ]
                if len(pts) < 2:
                    continue
                fwd = tuple(pts)
                rev = tuple(reversed(pts))
                canon = (bool(entity.closed), min(fwd, rev))
                if canon in lwpoly_seen:
                    duplicates.append(f"Duplicate LWPOLYLINE: {ref} matches {lwpoly_seen[canon]}")
                else:
                    lwpoly_seen[canon] = ref
        except Exception:
            continue

    return {
        "duplicate_count": len(duplicates),
        "samples": duplicates[:MAX_REPORTED_SAMPLES],
    }


def check_layer_hygiene(doc: Any, msp: Any) -> Dict[str, Any]:
    """Check 7: Loose Model Space geometry on Layer 0/Defpoints, ByLayer compliance."""
    layer0_entities: List[str] = []
    defpoints_entities: List[str] = []
    non_bylayer_color: List[str] = []
    hatch_non_bylayer_color: List[str] = []
    non_bylayer_linetype: List[str] = []
    non_bylayer_lineweight: List[str] = []
    undefined_layers: set[str] = set()

    defined_layers = {layer.dxf.name.lower() for layer in doc.layers}

    for entity in msp:
        dtype = entity.dxftype()
        layer = getattr(entity.dxf, "layer", "0")
        layer_lower = layer.lower()

        if layer_lower not in defined_layers:
            undefined_layers.add(layer)

        if layer == "0" and dtype != "VIEWPORT":
            layer0_entities.append(entity_ref(entity))
        elif layer_lower == "defpoints" and dtype != "VIEWPORT":
            defpoints_entities.append(entity_ref(entity))

        # DXF color 256 == BYLAYER; 0 == BYBLOCK (valid inside blocks, unusual on loose msp entities)
        color = entity.dxf.get("color", 256)
        if color != 256:
            entry = f"{entity_ref(entity)} color={color}"
            non_bylayer_color.append(entry)
            if dtype == "HATCH":
                hatch_non_bylayer_color.append(entry)

        linetype = str(entity.dxf.get("linetype", "ByLayer"))
        if linetype.lower() != "bylayer":
            non_bylayer_linetype.append(f"{entity_ref(entity)} linetype={linetype}")

        # DXF lineweight -1 == BYLAYER (ezdxf.const.LINEWEIGHT_BYLAYER)
        lineweight = entity.dxf.get("lineweight", -1)
        if lineweight != -1:
            non_bylayer_lineweight.append(f"{entity_ref(entity)} lineweight={lineweight}")

    return {
        "layer0_count": len(layer0_entities),
        "layer0_samples": layer0_entities[:MAX_REPORTED_SAMPLES],
        "defpoints_count": len(defpoints_entities),
        "defpoints_samples": defpoints_entities[:MAX_REPORTED_SAMPLES],
        "non_bylayer_color_count": len(non_bylayer_color),
        "non_bylayer_color_samples": non_bylayer_color[:MAX_REPORTED_SAMPLES],
        "hatch_non_bylayer_color_count": len(hatch_non_bylayer_color),
        "hatch_non_bylayer_color_samples": hatch_non_bylayer_color[:MAX_REPORTED_SAMPLES],
        "non_bylayer_linetype_count": len(non_bylayer_linetype),
        "non_bylayer_linetype_samples": non_bylayer_linetype[:MAX_REPORTED_SAMPLES],
        "non_bylayer_lineweight_count": len(non_bylayer_lineweight),
        "non_bylayer_lineweight_samples": non_bylayer_lineweight[:MAX_REPORTED_SAMPLES],
        "undefined_layers": sorted(undefined_layers),
    }


def _edge_endpoints(edge: Any) -> Optional[Tuple[Tuple[float, float], Tuple[float, float]]]:
    """Extract 2D start/end points for common DXF HATCH edge types."""
    etype = edge.__class__.__name__
    if etype == "LineEdge":
        return (float(edge.start[0]), float(edge.start[1])), (float(edge.end[0]), float(edge.end[1]))
    if etype == "ArcEdge":
        cx, cy = float(edge.center[0]), float(edge.center[1])
        r = float(edge.radius)
        sa = math.radians(float(edge.start_angle))
        ea = math.radians(float(edge.end_angle))
        if abs((float(edge.end_angle) - float(edge.start_angle)) % 360.0) < 1e-6 and abs(
            float(edge.end_angle) - float(edge.start_angle)
        ) >= 359.999:
            return ((cx + r, cy), (cx + r, cy))
        p1 = (cx + r * math.cos(sa), cy + r * math.sin(sa))
        p2 = (cx + r * math.cos(ea), cy + r * math.sin(ea))
        return p1, p2
    if etype == "EllipseEdge":
        # Full ellipse is self-closed if sweep ~ 360
        sweep = abs(float(edge.end_angle) - float(edge.start_angle))
        if sweep >= 359.999 or abs(sweep - 2.0 * math.pi) < 1e-3:
            c = (float(edge.center[0]), float(edge.center[1]))
            return c, c
        return None
    if etype == "SplineEdge":
        pts = list(getattr(edge, "control_points", []) or getattr(edge, "fit_points", []))
        if len(pts) >= 2:
            return (float(pts[0][0]), float(pts[0][1])), (float(pts[-1][0]), float(pts[-1][1]))
        return None
    return None


def check_hatches(doc: Any) -> Dict[str, Any]:
    """Check 8: Verify HATCH entities have valid, closed boundary paths."""
    total_hatches = 0
    invalid_hatches: List[str] = []

    for layout in doc.layouts:
        space_label = "Model" if layout.is_modelspace else f"Layout:{layout.name}"
        for entity in layout.query("HATCH"):
            total_hatches += 1
            paths = list(entity.paths)
            if not paths:
                invalid_hatches.append(f"{space_label}:{entity_ref(entity)} has 0 boundary paths.")
                continue

            for idx, path in enumerate(paths):
                ptype = path.__class__.__name__
                if ptype == "PolylinePath":
                    verts = list(path.vertices)
                    if len(verts) < 3:
                        invalid_hatches.append(
                            f"{space_label}:{entity_ref(entity)} path[{idx}] has < 3 vertices ({len(verts)})."
                        )
                        continue
                    is_closed = bool(getattr(path, "is_closed", False))
                    if not is_closed:
                        p_first = (float(verts[0][0]), float(verts[0][1]))
                        p_last = (float(verts[-1][0]), float(verts[-1][1]))
                        if dist_2d(p_first, p_last) > HATCH_CLOSE_TOL:
                            invalid_hatches.append(
                                f"{space_label}:{entity_ref(entity)} path[{idx}] PolylinePath is unclosed "
                                f"(gap={dist_2d(p_first, p_last):.4f})."
                            )
                elif ptype == "EdgePath":
                    edges = list(path.edges)
                    if not edges:
                        invalid_hatches.append(
                            f"{space_label}:{entity_ref(entity)} path[{idx}] EdgePath has 0 edges."
                        )
                        continue
                    endpoints: List[Tuple[Tuple[float, float], Tuple[float, float]]] = []
                    can_verify = True
                    for edge in edges:
                        ep = _edge_endpoints(edge)
                        if ep is None:
                            can_verify = False
                            break
                        endpoints.append(ep)
                    if can_verify and endpoints:
                        if len(endpoints) == 1:
                            if dist_2d(endpoints[0][0], endpoints[0][1]) > HATCH_CLOSE_TOL:
                                invalid_hatches.append(
                                    f"{space_label}:{entity_ref(entity)} path[{idx}] single-edge EdgePath is unclosed."
                                )
                        else:
                            all_pts = [pt for pair in endpoints for pt in pair]
                            unmatched = 0
                            for i, pt in enumerate(all_pts):
                                has_neighbor = any(
                                    j != i and dist_2d(pt, other) <= HATCH_CLOSE_TOL
                                    for j, other in enumerate(all_pts)
                                )
                                if not has_neighbor:
                                    unmatched += 1
                            if unmatched > 0:
                                invalid_hatches.append(
                                    f"{space_label}:{entity_ref(entity)} path[{idx}] EdgePath has "
                                    f"{unmatched} open edge endpoint(s)."
                                )

    return {
        "total_hatches": total_hatches,
        "invalid_hatch_count": len(invalid_hatches),
        "samples": invalid_hatches[:MAX_REPORTED_SAMPLES],
    }


def check_dimensions(doc: Any) -> Dict[str, Any]:
    """Check 9: Verify DIMENSION entities and rendered geometry blocks."""
    total_dims = 0
    unrendered: List[str] = []

    for layout in doc.layouts:
        space_label = "Model" if layout.is_modelspace else f"Layout:{layout.name}"
        for dim in layout.query("DIMENSION"):
            total_dims += 1
            geom_name = dim.dxf.get("geometry", None)
            if not geom_name or geom_name not in doc.blocks:
                unrendered.append(
                    f"{space_label}:{entity_ref(dim)} missing geometry block ({geom_name!r})."
                )
            else:
                blk = doc.blocks.get(geom_name)
                if blk is None or len(list(blk)) == 0:
                    unrendered.append(
                        f"{space_label}:{entity_ref(dim)} geometry block {geom_name!r} is empty."
                    )

    return {
        "total_dimensions": total_dims,
        "unrendered_count": len(unrendered),
        "samples": unrendered[:MAX_REPORTED_SAMPLES],
    }


def _extract_mtext_plain(entity: Any) -> str:
    try:
        return str(entity.plain_text())
    except Exception:
        return str(getattr(entity, "text", ""))


def check_paperspace(doc: Any) -> Dict[str, Any]:
    """Check 10: Paper Space layouts, VIEWPORT extents/zoom-lock/non-plot layer, and placeholder text."""
    layouts_info: List[Dict[str, Any]] = []
    issues: List[str] = []
    placeholder_hits: List[str] = []
    total_model_viewports = 0
    unlocked_viewport_count = 0
    plotting_viewport_layer_count = 0

    layer_plot_map: Dict[str, int] = {}
    for layer in doc.layers:
        layer_plot_map[layer.dxf.name.lower()] = int(layer.dxf.get("plot", 1))

    for layout in doc.layouts:
        if layout.is_modelspace:
            continue
        vps = list(layout.query("VIEWPORT"))
        # Overall Paper Space viewport usually has id == 1; model-view viewports have id != 1
        model_vps = [vp for vp in vps if getattr(vp.dxf, "id", 0) != 1]
        total_model_viewports += len(model_vps)

        vp_details: List[Dict[str, Any]] = []
        for vp in model_vps:
            w = float(getattr(vp.dxf, "width", 0.0))
            h = float(getattr(vp.dxf, "height", 0.0))
            vh = float(getattr(vp.dxf, "view_height", 0.0))
            scale = round(h / vh, 6) if (vh > 0.0 and h > 0.0) else None
            valid = w > 0.0 and h > 0.0 and vh > 0.0
            if not valid:
                issues.append(
                    f"Layout '{layout.name}' {entity_ref(vp)} has invalid extents "
                    f"(width={w}, height={h}, view_height={vh})."
                )

            # (a) Check viewport zoom-lock flag (VSF_LOCK_ZOOM, bit 16384)
            flags = int(vp.dxf.get("flags", 0))
            zoom_locked = bool(flags & VSF_LOCK_ZOOM)
            if not zoom_locked:
                unlocked_viewport_count += 1
                issues.append(
                    f"Layout '{layout.name}' {entity_ref(vp)} is not zoom-locked "
                    f"(missing VSF_LOCK_ZOOM flag {VSF_LOCK_ZOOM})."
                )

            # (b) Check viewport sits on a non-plotting layer (layer.dxf.plot == 0 or Defpoints)
            vp_layer = str(getattr(vp.dxf, "layer", "0"))
            vp_layer_lower = vp_layer.lower()
            if vp_layer_lower == "defpoints":
                non_plot_layer = True
            elif vp_layer_lower in layer_plot_map:
                non_plot_layer = layer_plot_map[vp_layer_lower] == 0
            else:
                non_plot_layer = False

            if not non_plot_layer:
                plotting_viewport_layer_count += 1
                issues.append(
                    f"Layout '{layout.name}' {entity_ref(vp)} sits on plotting layer "
                    f"'{vp_layer}' (expected non-plot layer with plot=0 or Defpoints)."
                )

            vp_details.append(
                {
                    "handle": getattr(vp.dxf, "handle", "?"),
                    "layer": vp_layer,
                    "width": round(w, 4),
                    "height": round(h, 4),
                    "view_height": round(vh, 4),
                    "approx_scale": scale,
                    "valid": valid,
                    "zoom_locked": zoom_locked,
                    "non_plot_layer": non_plot_layer,
                }
            )

        # (c) Scan Paper Space ATTRIB (attached to INSERT or standalone), TEXT, MTEXT for placeholders
        def _scan_text(source_desc: str, text_val: str) -> None:
            match = PLACEHOLDER_PATTERN.search(text_val)
            if match:
                token = match.group(0).strip()
                snippet = " ".join(text_val.split())[:80]
                msg = (
                    f"Layout '{layout.name}' {source_desc} contains unresolved "
                    f"placeholder token '{token}' in {snippet!r}."
                )
                placeholder_hits.append(msg)
                issues.append(msg)

        for txt in layout.query("TEXT"):
            _scan_text(entity_ref(txt), str(txt.dxf.get("text", "")))

        for mtxt in layout.query("MTEXT"):
            _scan_text(entity_ref(mtxt), _extract_mtext_plain(mtxt))

        for ins in layout.query("INSERT"):
            for attrib in getattr(ins, "attribs", []):
                tag = getattr(attrib.dxf, "tag", "?")
                _scan_text(
                    f"{entity_ref(attrib)}[tag={tag}]",
                    str(attrib.dxf.get("text", "")),
                )

        for attrib in layout.query("ATTRIB"):
            tag = getattr(attrib.dxf, "tag", "?")
            _scan_text(
                f"{entity_ref(attrib)}[tag={tag}]",
                str(attrib.dxf.get("text", "")),
            )

        non_vp_count = sum(1 for e in layout if e.dxftype() != "VIEWPORT")
        if non_vp_count > 0 and len(model_vps) == 0:
            issues.append(
                f"Layout '{layout.name}' has {non_vp_count} Paper Space entities but 0 model-view VIEWPORTs."
            )

        layouts_info.append(
            {
                "name": layout.name,
                "total_entities": len(list(layout)),
                "viewport_count_total": len(vps),
                "model_viewport_count": len(model_vps),
                "viewports": vp_details,
            }
        )

    return {
        "paperspace_layout_count": len(layouts_info),
        "total_model_viewports": total_model_viewports,
        "unlocked_viewport_count": unlocked_viewport_count,
        "plotting_viewport_layer_count": plotting_viewport_layer_count,
        "placeholder_text_count": len(placeholder_hits),
        "placeholder_samples": placeholder_hits[:MAX_REPORTED_SAMPLES],
        "layouts": layouts_info,
        "issues": issues,
    }


# ---------------------------------------------------------------------------
# Rendering (PNG & Plotted PDF)
# ---------------------------------------------------------------------------


def _build_render_config(ezdxf_mod: Any) -> Any:
    """Create a clean white-background engineering render config across ezdxf versions."""
    try:
        from ezdxf.addons.drawing.config import (  # type: ignore
            BackgroundPolicy,
            ColorPolicy,
            Configuration,
        )

        # Swap black/white ACI 7 so white model lines render crisply as black on white paper
        color_policy = getattr(ColorPolicy, "COLOR_SWAP_BW", ColorPolicy.COLOR)
        return Configuration.defaults().with_changes(
            background_policy=BackgroundPolicy.WHITE,
            color_policy=color_policy,
        )
    except Exception:
        return None


def _render_layout_to_figure(doc: Any, layout: Any, dpi: int = 200) -> Any:
    import matplotlib.pyplot as plt  # type: ignore
    from ezdxf.addons.drawing import Frontend, RenderContext  # type: ignore
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend  # type: ignore

    fig = plt.figure(figsize=(11.69, 8.27), dpi=dpi)
    fig.patch.set_facecolor("white")
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.96])
    ax.set_facecolor("white")

    ctx = RenderContext(doc)
    from matplotlib.path import Path as PlotPath
    from matplotlib.patches import PathPatch
    from ezdxf.addons.drawing.matplotlib import to_matplotlib_path

    class _ClosedMiterMatplotlibBackend(MatplotlibBackend):
        def draw_path(self, path, properties):
            mpl_path = to_matplotlib_path([path])
            codes = mpl_path.codes.copy() if mpl_path.codes is not None else None
            joinstyle = "miter"
            if codes is not None:
                starts = [i for i, code in enumerate(codes) if code == PlotPath.MOVETO]
                for start, stop in zip(starts, starts[1:] + [len(codes)]):
                    last = stop - 1
                    # Only replace an existing straight return segment; never
                    # close an open path or discard a curved terminal segment.
                    if last > start and codes[last] == PlotPath.LINETO and tuple(mpl_path.vertices[last]) == tuple(mpl_path.vertices[start]):
                        codes[last] = PlotPath.CLOSEPOLY
                    # Acute straight corners can produce a long miter spike.
                    # Use bevel on the whole affected path rather than distort
                    # geometric vertices or rely on backend-specific limits.
                    vertices = mpl_path.vertices[start:stop]
                    local_codes = codes[start:stop]
                    if len(vertices) > 2 and all(c in (PlotPath.MOVETO, PlotPath.LINETO, PlotPath.CLOSEPOLY) for c in local_codes):
                        closed = local_codes[-1] == PlotPath.CLOSEPOLY
                        vertices = list(vertices[:-1] if closed else vertices)
                        indices = range(len(vertices)) if closed else range(1, len(vertices)-1)
                        for i in indices:
                            a, b, c = vertices[i-1], vertices[i], vertices[(i+1)%len(vertices)]
                            u, v = a-b, c-b
                            norm = math.hypot(*u)*math.hypot(*v)
                            if norm and float(u @ v)/norm > math.cos(math.radians(28)):
                                joinstyle = "bevel"
                                break
                mpl_path = PlotPath(mpl_path.vertices, codes)
            self.ax.add_patch(PathPatch(
                mpl_path, fill=False, color=properties.color,
                linewidth=self.get_lineweight(properties),
                joinstyle=joinstyle, capstyle="butt", zorder=self._get_z(),
            ))

    out = _ClosedMiterMatplotlibBackend(ax)
    cfg = _build_render_config(None)
    if cfg is not None:
        frontend = Frontend(ctx, out, config=cfg)
    else:
        frontend = Frontend(ctx, out)
    frontend.draw_layout(layout, finalize=True)
    ax.set_aspect("equal", adjustable="datalim")
    ax.axis("off")
    return fig


def render_outputs(
    doc: Any,
    render_dir: Optional[str],
    pdf_out: Optional[str],
) -> Dict[str, Any]:
    """Render Model Space PNG, Paper Space PNGs, and plotted PDF."""
    import matplotlib.pyplot as plt  # type: ignore
    from matplotlib.backends.backend_pdf import PdfPages  # type: ignore

    result: Dict[str, Any] = {
        "pngs": [],
        "pdf": None,
        "errors": [],
    }

    msp = doc.modelspace()
    ps_layouts = [
        l for l in doc.layouts if not l.is_modelspace and len(list(l)) > 0
    ]

    if render_dir:
        out_dir = Path(render_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

        # Model Space PNG
        try:
            fig = _render_layout_to_figure(doc, msp, dpi=220)
            msp_path = out_dir / "modelspace.png"
            fig.savefig(msp_path, dpi=220, facecolor="white")
            plt.close(fig)
            result["pngs"].append(str(msp_path))
        except Exception as exc:
            result["errors"].append(f"Failed to render Model Space PNG: {exc}")

        # Paper Space PNGs
        for layout in ps_layouts:
            try:
                fig = _render_layout_to_figure(doc, layout, dpi=220)
                ps_path = out_dir / f"layout_{safe_filename(layout.name)}.png"
                fig.savefig(ps_path, dpi=220, facecolor="white")
                plt.close(fig)
                result["pngs"].append(str(ps_path))
            except Exception as exc:
                result["errors"].append(
                    f"Failed to render Paper Space '{layout.name}' PNG: {exc}"
                )

    if pdf_out:
        pdf_path = Path(pdf_out)
        pdf_path.parent.mkdir(parents=True, exist_ok=True)
        layouts_for_pdf = ps_layouts if ps_layouts else [msp]
        try:
            with PdfPages(pdf_path) as pdf:
                for layout in layouts_for_pdf:
                    fig = _render_layout_to_figure(doc, layout, dpi=300)
                    pdf.savefig(fig, facecolor="white")
                    plt.close(fig)
            result["pdf"] = str(pdf_path)
        except Exception as exc:
            result["errors"].append(f"Failed to render PDF '{pdf_out}': {exc}")

    return result


# ---------------------------------------------------------------------------
# Main Orchestration & Reporting
# ---------------------------------------------------------------------------


def run_audit(args: argparse.Namespace) -> Tuple[Dict[str, Any], int]:
    dxf_path = Path(args.input_dxf)
    if not dxf_path.is_file():
        sys.stderr.write(f"[ERROR] Input DXF file not found: {dxf_path}\n")
        sys.exit(1)

    need_render = bool(args.render_dir or args.pdf_out)
    ezdxf_mod, _ = check_dependencies(need_render=need_render)

    try:
        doc = ezdxf_mod.readfile(str(dxf_path))
    except Exception as exc:
        sys.stderr.write(f"[ERROR] Failed to read DXF '{dxf_path}': {exc}\n")
        sys.exit(1)

    msp = doc.modelspace()
    if args.verify_pdf:
        protected = Path(args.verify_pdf)
        outputs = [Path(v) for v in (args.pdf_out, args.json_out) if v]
        if args.render_dir:
            outputs.append(Path(args.render_dir) / "modelspace.png")
            outputs.extend(Path(args.render_dir) / f"layout_{safe_filename(l.name)}.png"
                           for l in doc.layouts if not l.is_modelspace and len(l))
        if any(_same_file(protected, out) for out in outputs):
            sys.stderr.write("[ERROR] Output path aliases --verify-pdf; refusing to modify it.\n")
            sys.exit(1)

    # Run entity/geometry checks on unmodified doc BEFORE doc.audit() because
    # doc.audit() mutates doc in-place (e.g., auto-deleting unrendered DIMENSIONs).
    c2_header = check_header(doc, args.expected_units)
    c3_inv = check_inventory_and_extents(ezdxf_mod, msp)
    c4_finite = check_finite_coordinates(doc)
    c5_degen = check_degenerate_entities(msp)
    c6_dups = check_duplicates(msp)
    c7_layers = check_layer_hygiene(doc, msp)
    c8_hatches = check_hatches(doc)
    c9_dims = check_dimensions(doc)
    c10_ps = check_paperspace(doc)
    c11_loops = check_unclosed_loops(doc)
    c1_audit = check_doc_audit(doc)

    critical_defects: List[str] = []
    minor_defects: List[str] = []
    warnings: List[str] = []

    # Aggregate Check 1
    if c1_audit["error_count"] > 0:
        critical_defects.append(
            f"doc.audit() reported {c1_audit['error_count']} structural error(s): "
            + "; ".join(c1_audit["errors_sample"][:5])
        )
    if c1_audit["fix_count"] > 0:
        warnings.append(f"doc.audit() applied {c1_audit['fix_count']} automatic fix(es).")

    # Aggregate Check 2
    critical_defects.extend(c2_header["critical"])
    minor_defects.extend(c2_header["minor"])
    warnings.extend(c2_header["warnings"])

    # Aggregate Check 3
    if c3_inv["total_entities"] == 0:
        critical_defects.append("Model Space is empty (0 entities).")

    # Aggregate Check 4
    if c4_finite["non_finite_count"] > 0:
        critical_defects.append(
            f"Detected {c4_finite['non_finite_count']} non-finite (NaN/Inf) coordinate(s): "
            + "; ".join(c4_finite["samples"][:5])
        )

    # Aggregate Check 5
    if c5_degen["degenerate_count"] > 0:
        minor_defects.append(
            f"Detected {c5_degen['degenerate_count']} zero-length or degenerate entit(ies): "
            + "; ".join(c5_degen["samples"][:5])
        )

    # Aggregate Check 6
    if c6_dups["duplicate_count"] > 0:
        minor_defects.append(
            f"Detected {c6_dups['duplicate_count']} exact/near-duplicate entit(ies) (tol={DUPLICATE_TOL}): "
            + "; ".join(c6_dups["samples"][:5])
        )

    # Aggregate Check 7
    if c7_layers["layer0_count"] > 0:
        critical_defects.append(
            f"Found {c7_layers['layer0_count']} loose Model Space entit(ies) on Layer '0': "
            + "; ".join(c7_layers["layer0_samples"][:5])
        )
    if c7_layers["defpoints_count"] > 0:
        minor_defects.append(
            f"Found {c7_layers['defpoints_count']} loose Model Space entit(ies) on Layer 'Defpoints': "
            + "; ".join(c7_layers["defpoints_samples"][:5])
        )
    if c7_layers["hatch_non_bylayer_color_count"] > 0:
        minor_defects.append(
            f"Found {c7_layers['hatch_non_bylayer_color_count']} HATCH entit(ies) with non-ByLayer color (expected color=256): "
            + "; ".join(c7_layers["hatch_non_bylayer_color_samples"][:5])
        )
    other_non_bylayer = c7_layers["non_bylayer_color_count"] - c7_layers["hatch_non_bylayer_color_count"]
    if other_non_bylayer > 0:
        warnings.append(
            f"Found {other_non_bylayer} non-HATCH Model Space entit(ies) with hard-coded non-ByLayer color."
        )
    if c7_layers["non_bylayer_linetype_count"] > 0:
        warnings.append(
            f"Found {c7_layers['non_bylayer_linetype_count']} Model Space entit(ies) with hard-coded non-ByLayer linetype."
        )
    if c7_layers["non_bylayer_lineweight_count"] > 0:
        warnings.append(
            f"Found {c7_layers['non_bylayer_lineweight_count']} Model Space entit(ies) with hard-coded non-ByLayer lineweight."
        )
    if c7_layers["undefined_layers"]:
        minor_defects.append(
            "Entities reference undefined layer(s): " + ", ".join(c7_layers["undefined_layers"])
        )

    # Aggregate Check 8
    if c8_hatches["invalid_hatch_count"] > 0:
        critical_defects.append(
            f"Found {c8_hatches['invalid_hatch_count']} HATCH entit(ies) with missing or unclosed boundaries: "
            + "; ".join(c8_hatches["samples"][:5])
        )

    # Aggregate Check 9
    if c9_dims["unrendered_count"] > 0:
        critical_defects.append(
            f"Found {c9_dims['unrendered_count']} DIMENSION entit(ies) missing rendered geometry blocks: "
            + "; ".join(c9_dims["samples"][:5])
        )
    if c9_dims["total_dimensions"] == 0:
        warnings.append("No DIMENSION entities found in drawing.")

    # Aggregate Check 10
    if c10_ps["issues"]:
        minor_defects.extend(c10_ps["issues"])

    if c11_loops["unclosed_count"]:
        minor_defects.append(f"Detected {c11_loops['unclosed_count']} near-closed open LWPOLYLINE(s); use close=True.")
    pdf_verification = verify_existing_pdf(Path(args.verify_pdf)) if args.verify_pdf else None
    if pdf_verification is not None and not pdf_verification["verified"]:
        critical_defects.append(f"Existing PDF verification failed: {pdf_verification['error']}")

    # Rendering
    renders: Dict[str, Any] = {"pngs": [], "pdf": None, "errors": []}
    if need_render:
        renders = render_outputs(doc, args.render_dir, args.pdf_out)
        if renders["errors"]:
            critical_defects.extend(renders["errors"])

    # Verdict determination
    failed = len(critical_defects) > 0 or (args.strict and len(minor_defects) > 0)
    verdict = "FAIL" if failed else "PASS"
    exit_code = 1 if failed else 0

    report: Dict[str, Any] = {
        "file": str(dxf_path.resolve()),
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "strict_mode": bool(args.strict),
        "expected_units": args.expected_units,
        "verdict": verdict,
        "exit_code": exit_code,
        "summary": {
            "critical_defect_count": len(critical_defects),
            "minor_defect_count": len(minor_defects),
            "warning_count": len(warnings),
        },
        "critical_defects": critical_defects,
        "minor_defects": minor_defects,
        "warnings": warnings,
        "checks": {
            "doc_audit": c1_audit,
            "header": c2_header,
            "inventory_and_extents": c3_inv,
            "finite_coordinates": c4_finite,
            "degenerate_entities": c5_degen,
            "duplicates": c6_dups,
            "layer_hygiene": c7_layers,
            "hatches": c8_hatches,
            "dimensions": c9_dims,
            "paperspace": c10_ps,
            "unclosed_loops": c11_loops,
            "pdf_verification": pdf_verification,
        },
        "renders": renders,
    }

    if args.json_out:
        json_path = Path(args.json_out)
        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    return report, exit_code


def print_console_summary(report: Dict[str, Any]) -> None:
    checks = report["checks"]
    if checks["pdf_verification"] is not None:
        pdf = checks["pdf_verification"]
        print(f"Existing PDF: {'VERIFIED' if pdf['verified'] else 'FAILED'} ({pdf['page_count']} pages, SHA-256={pdf['sha256']})")
    hdr = checks["header"]
    inv = checks["inventory_and_extents"]
    aud = checks["doc_audit"]
    ly = checks["layer_hygiene"]
    ht = checks["hatches"]
    dm = checks["dimensions"]
    ps = checks["paperspace"]

    print(f"CAD AUDIT REPORT: {os.path.basename(report['file'])}")
    print(f"VERDICT: {report['verdict']} (strict={report['strict_mode']})")
    print(
        f"SUMMARY: {report['summary']['critical_defect_count']} critical, "
        f"{report['summary']['minor_defect_count']} minor, "
        f"{report['summary']['warning_count']} warning(s)"
    )
    print("CHECKS EXECUTED:")
    print(f"- doc.audit(): {aud['error_count']} errors, {aud['fix_count']} fixes")
    print(
        f"- Header: $ACADVER={hdr['acadver']} ({hdr['acadver_release']}), "
        f"$INSUNITS={hdr['insunits']} ({hdr['insunits_name']}), "
        f"$MEASUREMENT={hdr['measurement']}, $LUNITS={hdr['lunits']} ({hdr['lunits_name']})"
    )
    bbox = inv["bbox"]
    if bbox:
        bbox_str = (
            f"({bbox['min_x']}, {bbox['min_y']}) to ({bbox['max_x']}, {bbox['max_y']}) "
            f"[{bbox['width']} x {bbox['height']}]"
        )
    else:
        bbox_str = "unavailable"
    print(
        f"- Inventory & Extents: {inv['total_entities']} Model Space entities "
        f"across {inv['layer_count']} layer(s); bbox {bbox_str}"
    )
    print(f"- Finite Coordinates: {checks['finite_coordinates']['non_finite_count']} non-finite")
    print(f"- Degenerate Entities: {checks['degenerate_entities']['degenerate_count']} degenerate")
    print(f"- Duplicate Entities: {checks['duplicates']['duplicate_count']} duplicates (tol {DUPLICATE_TOL})")
    print(
        f"- Layer Hygiene: {ly['layer0_count']} on Layer 0, {ly['defpoints_count']} on Defpoints, "
        f"{ly['non_bylayer_color_count']} non-ByLayer colors, "
        f"{ly['non_bylayer_linetype_count']} non-ByLayer linetypes, "
        f"{ly['non_bylayer_lineweight_count']} non-ByLayer lineweights"
    )
    print(f"- Hatches: {ht['total_hatches']} total, {ht['invalid_hatch_count']} invalid/unclosed")
    print(f"- Dimensions: {dm['total_dimensions']} total, {dm['unrendered_count']} unrendered")
    print(
        f"- Paper Space: {ps['paperspace_layout_count']} layout(s), "
        f"{ps['total_model_viewports']} model viewport(s), "
        f"{ps['unlocked_viewport_count']} unlocked, "
        f"{ps['plotting_viewport_layer_count']} on plotting layer, "
        f"{ps['placeholder_text_count']} placeholder text(s)"
    )

    print("CRITICAL DEFECTS:")
    if report["critical_defects"]:
        for item in report["critical_defects"]:
            print(f"- {item}")
    else:
        print("- None")

    print("MINOR DEFECTS:")
    if report["minor_defects"]:
        for item in report["minor_defects"]:
            print(f"- {item}")
    else:
        print("- None")

    if report["warnings"]:
        print("WARNINGS:")
        for item in report["warnings"]:
            print(f"- {item}")

    renders = report["renders"]
    if renders["pngs"] or renders["pdf"]:
        print("RENDERS:")
        for p in renders["pngs"]:
            print(f"- PNG: {p}")
        if renders["pdf"]:
            print(f"- PDF: {renders['pdf']}")


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(argv)
    report, exit_code = run_audit(args)
    print_console_summary(report)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
