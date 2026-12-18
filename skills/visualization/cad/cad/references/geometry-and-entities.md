# CAD Geometry, Entities, and Implementation Reference

This reference defines the exact Python (`ezdxf`), `structural_model.v1.json` handoff, AutoCAD Script (`.scr`), AutoLISP (`.lsp`), 3D CAD, and `.dwg` conversion patterns required to produce engineering-accurate CAD deliverables.

## 1. Parametric Python Geometry Architecture

Never eyeball coordinates or hard-code derived vertices. Structure every CAD generator script around a single source of truth (`PARAMS`) and analytical geometry computation.

### 1.1 Single-Source-of-Truth Pattern

- Declare all governing dimensions, thicknesses, clearances, spacings, and tolerances once in a top-level `PARAMS` dictionary or `@dataclass`.
- Place the Model Space origin `(0.0, 0.0)` at a clear physical datum (such as Grid A-1 intersection, bottom-left corner of a building footprint, or Datum A bore center).
- Compute every derived vertex, intersection, offset, fillet tangent point, and bolt-hole coordinate analytically with `math`, `numpy`, or `shapely`.
- Validate coordinates before emitting entities: assert `math.isfinite(x)` and `math.isfinite(y)`, reject zero-length segments (`dist > 1e-6`), and verify closed polygons with `shapely.geometry.Polygon(pts).is_valid`.

```python
import math
from dataclasses import dataclass
from shapely.geometry import Polygon

@dataclass(frozen=True)
class ColumnParams:
    width_mm: float = 400.0
    depth_mm: float = 500.0
    cover_mm: float = 40.0
    tie_dia_mm: float = 10.0
    bar_dia_mm: float = 20.0

def compute_column_geometry(p: ColumnParams):
    outer = Polygon([
        (0.0, 0.0),
        (p.width_mm, 0.0),
        (p.width_mm, p.depth_mm),
        (0.0, p.depth_mm),
    ])
    assert outer.is_valid and outer.area > 0.0
    tie_outer = outer.buffer(-p.cover_mm, join_style=2)
    bar_offset = p.cover_mm + p.tie_dia_mm + p.bar_dia_mm / 2.0
    bar_box = outer.buffer(-bar_offset, join_style=2)
    return outer, tie_outer, bar_box
```

### 1.2 Analytical Intersections, Offsets, and Fillets

- **Line-line and wall-junction intersections:** Solve with `shapely.geometry.LineString.intersection()` or 2x2 linear systems via `numpy.linalg.solve()`, never approximate trim points.
- **Parallel offsets (wall thicknesses, road shoulders, concrete cover):** Use `shapely` `.buffer(d, join_style=2)` (mitered corners) or `.parallel_offset(d, side="left", join_style=2)`.
- **Exact tangent fillets:** For two segments meeting at vertex `V` with unit directions `u1`, `u2` and interior angle `theta`, compute tangent distance `t = R / math.tan(theta / 2.0)`, tangent points `T1 = V + t * u1` and `T2 = V + t * u2`, and arc center `C = V + (R / math.sin(theta / 2.0)) * unit(u1 + u2)`.

## 2. DXF Document Setup and Entity Best Practices

### 2.1 Document Initialization

Always pass `setup=True` so standard linetypes (`DASHED`, `DASHED2`, `CENTER`, `CENTER2`, `HIDDEN`, `HIDDEN2`, `PHANTOM2`), text styles, and dimension styles are registered cleanly.

```python
import ezdxf

doc = ezdxf.new("R2018", setup=True)
doc.header["$INSUNITS"] = 4        # 4=mm, 6=m, 1=in, 2=ft
doc.header["$MEASUREMENT"] = 1     # 1=Metric, 0=Imperial
doc.header["$LUNITS"] = 2          # 2=Decimal
doc.header["$LUPREC"] = 0          # 0 decimals for mm arch/struct
doc.header["$LTSCALE"] = 1.0
doc.header["$PSLTSCALE"] = 1
doc.header["$DIMSCALE"] = 50.0     # Match 1:50 Model Space dims, or 1.0 for Paper Space
msp = doc.modelspace()
```

Create layers with explicit `color`, `linetype`, `lineweight`, and `plot` flags:

```python
def add_layer(doc, name: str, color: int, lineweight: int, linetype: str = "CONTINUOUS", plot: bool = True):
    layer = doc.layers.add(name)
    layer.dxf.color = color
    layer.dxf.lineweight = lineweight
    layer.dxf.linetype = linetype
    layer.dxf.plot = 1 if plot else 0
    return layer
```

### 2.2 Closed `LWPOLYLINE` Entities

- Prefer closed `LWPOLYLINE` over disconnected `LINE` segments for walls, columns, slabs, footings, mechanical part profiles, and structural sections.
- Pass `close=True` and do NOT repeat the first vertex at the end of the point list (a repeated closing vertex creates a zero-length segment).
- Use polyline bulge `b = math.tan(included_angle / 4.0)` on `(x, y, start_width, end_width, bulge)` tuples when an outline contains exact tangent fillets.

```python
pts = [(0.0, 0.0), (400.0, 0.0), (400.0, 500.0), (0.0, 500.0)]
msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": "S-COLS"})
```

### 2.3 Exact `ARC` and `CIRCLE` Entities

- AutoCAD `ARC` angles are measured in counter-clockwise degrees from the `+X` axis.
- Always compute `start_angle` and `end_angle` with `math.degrees(math.atan2(dy, dx)) % 360.0`.

```python
msp.add_circle(center=(100.0, 100.0), radius=10.0, dxfattribs={"layer": "S-REBR"})
msp.add_arc(center=(900.0, 0.0), radius=900.0, start_angle=0.0, end_angle=90.0, dxfattribs={"layer": "A-DOOR"})
```

### 2.4 `HATCH` Entities with Verified Closed Boundaries

- Construct every `HATCH` from verified closed polyline loops (never unclosed lines or self-intersecting rings).
- Orient outer boundary loops counter-clockwise and internal island/hole loops clockwise, or mark outer loops with `ezdxf.const.BOUNDARY_PATH_OUTERMOST` and islands with `ezdxf.const.BOUNDARY_PATH_DEFAULT`.
- Calibrate hatch `scale` to `$INSUNITS` and sheet scale `S` so pattern spacing renders clearly (for example, `ANSI31` at `scale = 1.0 * S` in mm, or `AR-CONC` at `scale = 0.05 * S` to `0.1 * S` depending on section size).
- Pass `color=256` explicitly to both `msp.add_hatch(color=256, ...)` and `hatch.set_pattern_fill(..., color=256)` (or `hatch.set_solid_fill(color=256)`), because `ezdxf` defaults both methods to `color=7` instead of `256` (`ByLayer`).

```python
from ezdxf import const

hatch = msp.add_hatch(color=256, dxfattribs={"layer": "G-ANNO-HATC"})
hatch.set_pattern_fill("ANSI31", color=256, scale=10.0, angle=0.0)
hatch.paths.add_polyline_path(outer_pts, is_closed=True, flags=const.BOUNDARY_PATH_OUTERMOST)
if hole_pts:
    hatch.paths.add_polyline_path(hole_pts, is_closed=True, flags=const.BOUNDARY_PATH_DEFAULT)
```

### 2.5 Reusable `BLOCK` and `INSERT` Definitions

- Define repeating components once (doors, windows, columns, grid bubbles, section markers, fasteners, north arrows, title blocks).
- Place all geometry inside the `BLOCK` definition on Layer `0` with `color = 0` (`ByBlock`) or `color = 256` (`ByLayer`) and `linetype = "ByLayer"`. When inserted onto a target discipline layer, the block automatically adopts that layer's color, lineweight, and visibility.
- Use `ATTDEF` inside blocks (especially Title Blocks and Grid Bubbles) and populate attributes via `blockref.add_auto_attribs(values)`.

```python
blk = doc.blocks.new(name="GRID_BUBBLE")
blk.add_circle((0.0, 0.0), radius=250.0, dxfattribs={"layer": "0", "color": 256})
blk.add_attdef(
    tag="GRID_ID",
    insert=(0.0, 0.0),
    dxfattribs={"layer": "0", "height": 200.0, "halign": 1, "valign": 2},
).set_placement((0.0, 0.0), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)

ref = msp.add_blockref("GRID_BUBBLE", insert=(0.0, 6500.0), dxfattribs={"layer": "S-GRID"})
ref.add_auto_attribs({"GRID_ID": "A"})
```

### 2.6 Associative `DIMSTYLE` and Dimensions (Mandatory `.render()`)

- Create a dedicated `DIMSTYLE` configured for the drawing scale and discipline.
- Always call `.render()` on every dimension returned by `add_linear_dim`, `add_aligned_dim`, `add_radius_dim`, `add_diameter_dim`, or `add_angular_dim_cra`.
- Why `.render()` is mandatory: `ezdxf` builds the anonymous `*D#` visual block only when `.render()` is invoked. Without `.render()`, non-AutoCAD DXF viewers, `ezdxf.addons.drawing`, and PDF plotters display missing or broken dimensions.

```python
dimstyle = doc.dimstyles.new("STD-S50")
dimstyle.dxf.dimscale = 50.0
dimstyle.dxf.dimtxt = 2.5
dimstyle.dxf.dimasz = 2.5
dimstyle.dxf.dimexo = 1.5
dimstyle.dxf.dimexe = 1.5
dimstyle.dxf.dimgap = 1.0
dimstyle.dxf.dimdec = 0
dimstyle.dxf.dimtad = 1
dimstyle.dxf.dimtih = 0
dimstyle.dxf.dimtoh = 0

# Linear (horizontal or vertical)
d1 = msp.add_linear_dim(
    base=(0.0, -600.0), p1=(0.0, 0.0), p2=(4000.0, 0.0), angle=0.0,
    dimstyle="STD-S50", dxfattribs={"layer": "G-ANNO-DIMS"},
)
d1.render()

# Aligned (angled feature)
d2 = msp.add_aligned_dim(
    p1=(0.0, 0.0), p2=(3000.0, 2000.0), distance=500.0,
    dimstyle="STD-S50", dxfattribs={"layer": "G-ANNO-DIMS"},
)
d2.render()

# Radius and Diameter
d3 = msp.add_radius_dim(
    center=(1000.0, 1000.0), radius=250.0, angle=45.0,
    dimstyle="STD-S50", dxfattribs={"layer": "G-ANNO-DIMS"},
)
d3.render()

d4 = msp.add_diameter_dim(
    center=(2000.0, 1000.0), radius=150.0, angle=30.0,
    dimstyle="STD-S50", dxfattribs={"layer": "G-ANNO-DIMS"},
)
d4.render()
```

## 3. Paper Space `Layout`, `PageSetup`, and `VIEWPORT` Setup

Every complete sheet deliverable must include a properly configured Paper Space layout with a title block and zoom-locked viewport on a non-plot layer (`plot = 0`).

```python
from ezdxf import const

psp = doc.layouts.new("A3-PLAN")
psp.page_setup(size=(420, 297), margins=(10, 10, 10, 20), units="mm")

# Printable frame inside margins: X in [20, 410] (390 mm), Y in [10, 287] (277 mm)
psp.add_lwpolyline(
    [(20.0, 10.0), (410.0, 10.0), (410.0, 287.0), (20.0, 287.0)],
    close=True,
    dxfattribs={"layer": "G-ANNO-TTLB"},
)

# Insert title block at bottom-right corner (410, 10) with zero placeholder tokens
tb_ref = psp.add_blockref("TITLE_BLOCK_A3", insert=(410.0, 10.0), dxfattribs={"layer": "G-ANNO-TTLB"})
tb_ref.add_auto_attribs({
    "PROJECT_NAME": "PROPOSED 2-STOREY RESIDENCE",
    "DRAWING_TITLE": "FLOOR FRAMING PLAN",
    "SHEET_NO": "S-01",
    "SCALE": "1:50",
    "UNITS": "MILLIMETERS",
    "DATE": "2026-12-08",
    "REV": "0",
})

# Viewport centered in available sheet area above title block
vp_w, vp_h = 370.0, 205.0
vp_cx, vp_cy = 215.0, 175.0
scale_denominator = 50.0

vp = psp.add_viewport(
    center=(vp_cx, vp_cy),
    size=(vp_w, vp_h),
    view_center_point=(model_cx, model_cy),
    view_height=vp_h * scale_denominator,   # Use vp_h * scale_denominator / 1000.0 if Model is in meters
    status=1,
    dxfattribs={"layer": "G-ANNO-VPRT"},
)
vp.dxf.flags |= const.VSF_LOCK_ZOOM
```

### Viewport Checklist

- Verify `view_width = view_height * (vp_w / vp_h)` exceeds the total Model Space bounding-box width (including annotations) by at least 10%.
- Verify `view_height` exceeds the total Model Space bounding-box height by at least 10%.
- Confirm `status = 1` (active), `VSF_LOCK_ZOOM` bit is set, and the viewport layer (`G-ANNO-VPRT` or `M-VPRT`) has `plot = 0`.
- Remove unused default `Layout1` if replaced by named sheet layouts, or configure `Layout1` directly for single-sheet drawings.

## 4. Consuming `structural_model.v1.json` Verbatim

When drafting structural plans, elevations, member cross-sections, or rebar schedules from an upstream `structural` analysis, consume `structural_model.v1.json` (validated against the bundled `structural_model.v1.schema.json`) **verbatim** as a read-only input.

### 4.1 Read-Only Handoff Contract

- **Never mutate structural calculations:** Do not re-size concrete/steel sections, alter bar counts or stirrup spacings, recompute DCR/SCWB ratios, or invent missing loads or capacities. If `project_meta.analysis_status != "verified"`, flag the incomplete or failed status prominently on the sheet notes or stop and return control to `structural`.
- **Unit conversion discipline:** `structural_model.v1.json` uses SI units (`project_meta.units == "SI"`). Coordinates (`grid_x`, `grid_y`, `story_elevations`, `nodes`) are in meters (`m`); convert to millimeters (`* 1000.0`) when drafting in `$INSUNITS = 4` (mm). Member section dimensions (`b`, `h`, `cover`) and reinforcement (`diameter_mm`, `spacing_mm`) are mapped directly without rounding or alteration.
- **Boundary with `estimate`:** Render `quantity_takeoff` figures verbatim in drawing schedule tables only when requested; defer cost estimating, BOQ pricing, and waste factors to `estimate`.

### 4.2 Schema-to-CAD Field Mapping

| `structural_model.v1.json` Path | CAD Target Layer | Drafting Use |
| :--- | :--- | :--- |
| `project_meta` (`revision`, `code_standard`, `seismic_zone`, `soil_profile`, `analysis_status`) | `G-ANNO-TTLB`, `G-ANNO-TEXT` | Title block revision, governing code note, design criteria block |
| `geometry.grid_x`, `geometry.grid_y`, `geometry.story_elevations` | `S-GRID`, `G-ANNO-DIMS` | Structural grid lines, grid bubbles, story elevation markers, overall dimensions |
| `geometry.nodes` (`id`, `x`, `y`, `z`) & `geometry.members` (`id`, `start_node`, `end_node`, `type`, `material_id`) | `S-COLS`, `S-BEAM`, `S-FNDN` | Framing plan member lines, column/beam footprints, member ID callouts |
| `member_designs[]` (`member_id`, `b`, `h`, `cover`, `main_bars[]`, `stirrups`) | `S-COLS`, `S-BEAM`, `S-REBR`, `G-ANNO-TEXT` | True-scale section outlines, clear cover offset, longitudinal bar circles (`diameter_mm`, `count`), stirrup loops (`diameter_mm`, `spacing_mm`), rebar schedule table |
| `quantity_takeoff[]` (`member_id`, `concrete_m3`, `concrete_grade`, `rebar_kg_by_diameter`, `formwork_m2`) | `G-ANNO-TEXT` | Optional read-only schedule summary (copied verbatim) |

```python
import json
from pathlib import Path

def load_verified_structural_model(path: Path) -> dict:
    model = json.loads(path.read_text(encoding="utf-8"))
    if model.get("schema_version") != 1:
        raise ValueError(f"Unsupported schema_version: {model.get('schema_version')!r}")
    status = model["project_meta"]["analysis_status"]
    if status != "verified":
        raise ValueError(f"Refusing to draft unverified structural model (analysis_status={status!r}).")
    return model

# Example: extract grid coordinates in mm and member rebar schedule verbatim
model = load_verified_structural_model(Path("structural_model.v1.json"))
grid_x_mm = [x * 1000.0 for x in model["geometry"]["grid_x"]]
grid_y_mm = [y * 1000.0 for y in model["geometry"]["grid_y"]]
designs_by_id = {d["member_id"]: d for d in model["member_designs"]}
```

## 5. 3D CAD Workflow
For 3D meshes remove unintended duplicate coplanar faces. For WebGL handoff compose with the canonical 3d geometry, rendering and audit protocols (universal Z-fighting gate); render offsets must never alter nominal DXF/CAD coordinates, dimensions or BOM.


Select the 3D authoring pathway based on user intent and available environment libraries. Use `cad` for engineering 3D DXF, STEP/STL, and AutoLISP solids; route interactive browser Three.js/WebGL cutaway or inspection models to `3d`.

| Pathway | Output Format | Best For | Key Capability & Limitation |
| :--- | :--- | :--- | :--- |
| 1. 3D DXF (`ezdxf`) | `.dxf` (`MESH`, `3DFACE`, 3D `POLYLINE`) | Structural space frames, terrain TIN surfaces, architectural massing, 3D wireframes | 100% deterministic with zero external CAD kernel. Cannot author binary ACIS `3DSOLID` SAT streams directly. |
| 2. AutoCAD Script / AutoLISP | `.scr` or `.lsp` | Native AutoCAD 3D ACIS solids (`EXTRUDE`, `REVOLVE`, `UNION`, `SUBTRACT`, `FILLETEDGE`) | Executes natively inside AutoCAD to build true B-Rep `3DSOLID` entities. Requires AutoCAD to run. |
| 3. CadQuery / OpenCASCADE | `.step` / `.stp` and `.stl` (plus 2D `.dxf` projections) | Parametric mechanical parts, assemblies, CNC/3D-print geometry, AutoCAD `IMPORT` | True B-Rep solid modeling in Python when `cadquery` is installed; export lossless `.step` for AutoCAD import. |

### 5.1 3D DXF via `ezdxf`

Use `msp.add_mesh()` for closed polyhedral volumes, `msp.add_3dface()` for triangulated terrain or shell facets, and `msp.add_polyline3d()` for 3D centerlines, rebar cages, and truss members.

```python
mesh = msp.add_mesh(dxfattribs={"layer": "S-COLS"})
with mesh.edit_data() as md:
    md.vertices = [
        (0, 0, 0), (400, 0, 0), (400, 500, 0), (0, 500, 0),
        (0, 0, 3000), (400, 0, 3000), (400, 500, 3000), (0, 500, 3000),
    ]
    md.faces = [
        [0, 3, 2, 1], [4, 5, 6, 7],
        [0, 1, 5, 4], [1, 2, 6, 5],
        [2, 3, 7, 6], [3, 0, 4, 7],
    ]
```

### 5.2 Companion AutoCAD Script (`.scr`) / AutoLISP (`.lsp`) for ACIS Solids

When native AutoCAD 3D ACIS solids are required, generate a deterministic `.lsp` (or `.scr`) file that disables object snaps (`OSMODE 0`) during creation, builds closed profiles, runs solid boolean/fillet operations, and restores user settings.

```lisp
(defun c:BUILD_BRACKET (/ old_osmode old_cmdecho base_solid hole_solid)
  (setq old_osmode (getvar "OSMODE"))
  (setq old_cmdecho (getvar "CMDECHO"))
  (setvar "OSMODE" 0)
  (setvar "CMDECHO" 0)
  (command "_.-LAYER" "_M" "M-OBJT" "_C" "7" "" "")
  (command "_.BOX" "0,0,0" "120,80,20")
  (setq base_solid (entlast))
  (command "_.CYLINDER" "60,40,0" "15" "20")
  (setq hole_solid (entlast))
  (command "_.SUBTRACT" base_solid "" hole_solid "")
  (setvar "OSMODE" old_osmode)
  (setvar "CMDECHO" old_cmdecho)
  (princ "\n3D ACIS solid created successfully.")
  (princ)
)
```

### 5.3 CadQuery B-Rep STEP/STL Export (When Available)

Check `import cadquery as cq` before choosing this route. When available, build exact B-Rep solids and export `.step` (lossless CAD interchange) and `.stl` (mesh preview):

```python
import cadquery as cq

part = (
    cq.Workplane("XY")
    .box(120.0, 80.0, 20.0)
    .faces(">Z").workplane()
    .hole(30.0)
    .edges("|Z").fillet(6.0)
)
cq.exporters.export(part, "bracket.step")
cq.exporters.export(part, "bracket.stl")
```

## 6. Automatic `.dwg` Conversion and `.dxf` Fallback

Always treat R2018 `.dxf` (`AC1032`) as the primary lossless deliverable because it is an open, deterministic format that AutoCAD opens natively with zero geometry loss.

### 6.1 Automated Converter Detection in Python

Attempt `.dwg` conversion only when a verified converter binary is installed in the environment. Prefer `ODAFileConverter` over `dxf2dwg` (LibreDWG).

```python
import shutil
import subprocess
from pathlib import Path

def try_convert_dxf_to_dwg(dxf_path: Path, out_dir: Path) -> Path | None:
    out_dir.mkdir(parents=True, exist_ok=True)
    dwg_path = out_dir / f"{dxf_path.stem}.dwg"

    oda_bin = shutil.which("ODAFileConverter")
    if oda_bin:
        cmd = [
            oda_bin,
            str(dxf_path.parent),
            str(out_dir),
            "ACAD2018",
            "DWG",
            "0",
            "1",
            dxf_path.name,
        ]
        if shutil.which("xvfb-run"):
            cmd = ["xvfb-run", "-a"] + cmd
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0 and dwg_path.exists() and dwg_path.stat().st_size > 0:
            return dwg_path

    libredwg_bin = shutil.which("dxf2dwg")
    if libredwg_bin:
        res = subprocess.run(
            [libredwg_bin, "-y", "-o", str(dwg_path), str(dxf_path)],
            capture_output=True,
            text=True,
        )
        if res.returncode == 0 and dwg_path.exists() and dwg_path.stat().st_size > 0:
            return dwg_path

    return None
```

### 6.2 Transparent Fallback Policy

- If neither `ODAFileConverter` nor `dxf2dwg` is present (or if conversion fails), NEVER fabricate a `.dwg` file or rename `.dxf` to `.dwg`.
- Deliver the verified R2018 `.dxf` file alongside the plotted `.pdf` sheet.
- Include one concise conversion note for the user: open the `.dxf` directly in AutoCAD and run `SAVEAS` -> `AutoCAD 2018 Drawing (*.dwg)`.


## 7. Closed outlines, vector plot joins and annotation order

Use `msp.add_lwpolyline([(x0,y0),(x1,y0),(x1,y1),(x0,y1)], close=True, dxfattribs={"layer": layer})` for every intended closed outline, including walls, column profiles and sheet borders. Hatch boundaries use `add_polyline_path(vertices, is_closed=True)`. Never substitute four independent LINEs or duplicate the first vertex in an open path. Keep open leaders, ticks and centerlines open. The audit flags open polylines of at least three vertices when endpoint distance is at most one physical mm **and** 0.1% of the open path length (exact closure always qualifies). This is a defect heuristic, not automatic healing; fix intent at the generator. Unknown units have zero absolute tolerance; invalid units already fail header validation.

### 7.1 Closed-miter PDF plotting

A connected closed path must emit an actual closing segment/CLOSEPOLY in the vector backend; use a `PathPatch(fill=False, joinstyle="miter", capstyle="butt")` with physical lineweight in points, not four capped line strokes. Retain curved terminal segments and genuine open paths; never close every path indiscriminately. The audit renderer's `_ClosedMiterMatplotlibBackend` converts exact straight return segments to CLOSEPOLY; use bevel joins at acute angles prone to spikes (or limit miter length to a verified safe ratio). Inspect at 600 DPI, not merely a screen thumbnail. Preserve sheet scale and lineweight hierarchy.

### 7.2 Z-order and annotation masking

Draw structural/architectural geometry, fills/hatches, grids, dimensions/leaders, then annotation masks and text. Use MTEXT background fill (`mtext.set_bg_color("canvas", scale=1.15)`) or an explicit WIPEOUT/white-paper fill immediately behind labels. For deterministic Paper Space masking, put masks/text above the viewport geometry and establish draw order with layout redraw ordering; never mask meaningful dimension ticks or hide actual clashes. Plot and inspect because viewers differ in WIPEOUT/MTEXT background treatment.

### 7.3 Paper-Space linetypes and explicit overhead dashes

Keep $LTSCALE, $PSLTSCALE and entity linetype_scale consistent with target paper dash lengths. ezdxf drawing pipeline `LinetypeStage2d` applies entity scale times viewport scale; use the existing frontend pipeline, and a scale callback of 1.0 for geometry already expressed in paper coordinates (never apply viewport scale twice). Verify identical paper-length dashes across different viewport scales. Where the renderer collapses HIDDEN/overhead into solid lines, emit true geometric dash segments on a semantic continuous-linetype overhead layer from the same model:

```python
from math import hypot
def add_dashed_line(layout, a, b, dash, gap, layer):
    length = hypot(b[0]-a[0], b[1]-a[1])
    if not (dash > 0 and gap > 0):
        raise ValueError("positive dash and gap required")
    if not length:
        return
    ux, uy = (b[0]-a[0])/length, (b[1]-a[1])/length
    for i in range(__import__("math").ceil(length/(dash+gap))):
        start = i*(dash+gap)
        end = min(start+dash, length)
        layout.add_line((a[0]+ux*start,a[1]+uy*start),
                        (a[0]+ux*end,a[1]+uy*end),
                        dxfattribs={"layer": layer})
```
Convert paper dash and gap to model units using the viewport scale and drawing units before calling this function; for paper geometry use paper units. Avoid double-dashing or duplicate continuous outlines. For closed boundaries retain actual closed polyline topology and use dashed plot representation separately.
