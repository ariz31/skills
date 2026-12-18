# CAD Drafting Standards Reference

This reference defines the deterministic drafting, unit, layer, sheet, scale, and annotation standards for the `cad` skill. Apply these rules to every generated DXF, companion script, and plotted PDF sheet.

## 1. DXF Header Variables

Initialize every drawing in AutoCAD R2018 (`AC1032`) format with explicit unit and scale metadata. Never leave `$INSUNITS` set to `0` (Unitless) on an engineering drawing.

| Header Variable | Recommended Value | Allowed Codes / Meaning | Engineering Rule |
| :--- | :--- | :--- | :--- |
| `$ACADVER` | `AC1032` | `AC1032` = AutoCAD 2018–2026 DXF | Required default for full UTF-8, `LWPOLYLINE`, `HATCH`, `MTEXT`, `VIEWPORT`, and `MESH` support. |
| `$INSUNITS` | `4` (mm) or `6` (m) | `1` = Inches (`in`), `2` = Feet (`ft`), `4` = Millimeters (`mm`), `5` = Centimeters (`cm`), `6` = Meters (`m`) | Must match the Model Space coordinate units explicitly. Default to `4` (mm) for architectural, structural detailing, and mechanical drawings; `6` (m) for civil, road, and site plans; `1` (in) or `2` (ft) only when Imperial is requested. |
| `$MEASUREMENT` | `1` (Metric) | `1` = Metric (ISO linetypes and `acadiso.pat` hatches), `0` = Imperial (ANSI linetypes and `acad.pat` hatches) | Set `1` for `mm`, `cm`, `m`; set `0` for `in`, `ft`. Mismatches against `$INSUNITS` are flagged as minor hygiene defects (promoted to failure in `--strict` mode). |
| `$LUNITS` | `2` (Decimal) | `1` = Scientific, `2` = Decimal, `3` = Engineering, `4` = Architectural, `5` = Fractional | Use `2` for all Metric and decimal-inch Mechanical drawings. Use `4` only for Imperial Architectural feet-and-inches drawings. |
| `$LUPREC` | `0`, `2`, or `3` | Number of decimal places displayed for linear readouts (`0` to `8`) | Use `0` for architectural/structural `mm`, `2` for civil `m` and general mechanical `mm`, `3` for precision mechanical tolerances or survey coordinates. |
| `$AUNITS` | `0` | `0` = Decimal degrees, `1` = Degrees/Minutes/Seconds (DMS), `2` = Grads, `3` = Radians | Use `0` for general drafting; use `1` for civil/geodetic bearings when requested. |
| `$LTSCALE` | `1.0` | Global linetype scale multiplier | Keep `1.0` (or `0.5` for compact ISO dash spacing) when using Paper Space layouts with `$PSLTSCALE = 1`. When plotting directly from Model Space at scale `1:S`, set `$LTSCALE = S` (or `0.5 * S`). |
| `$PSLTSCALE` | `1` | `1` = Scale linetypes by Paper Space viewport scale, `0` = No special Paper Space scaling | Always set to `1` so dashed and center linetypes plot with consistent physical dash lengths across viewports of different scales. |
| `$DIMSCALE` | `1.0` or `S` | Overall dimension feature multiplier | Set to `1.0` for Paper Space dimensioning. Set to the plot scale denominator `S` (e.g., `50.0` for `1:50`) when placing dimensions in 1:1 Model Space. |

### Header Setup Rules

- Model Space geometry is ALWAYS drafted at true `1:1` engineering scale in the units declared by `$INSUNITS`.
- Never mix units inside a single Model Space (for example, drafting walls in meters while inserting door blocks in millimeters).
- Verify `$INSUNITS`, `$MEASUREMENT`, `$LUNITS`, `$LTSCALE`, and `$DIMSCALE` programmatically before saving.

## 2. Semantic Layer Standards

Every model entity MUST live on a named semantic layer with `color = ByLayer` (`256`), `linetype = ByLayer`, and `lineweight = ByLayer` (`-1`).

- Reserve Layer `0` strictly for geometry inside reusable `BLOCK` definitions. Never place loose Model Space entities on Layer `0`.
- Encode `ezdxf` lineweights in hundredths of a millimeter (for example, `0.35 mm` = `35`, `0.50 mm` = `50`).
- Valid AutoCAD / DXF lineweight integer values (in 1/100 mm): `0`, `5`, `9`, `13`, `15`, `18`, `20`, `25`, `30`, `35`, `40`, `50`, `53`, `60`, `70`, `80`, `90`, `100`, `106`, `120`, `140`, `158`, `200`, `211`.

### 2.1 Architectural, Civil, and Structural Layers (AIA / ISO 13567 / NSCP-DPWH Aligned)

| Layer Name | Discipline & Purpose | ACI Color | Lineweight (mm / DXF) | Linetype | Plot |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `A-WALL` | Cut walls, masonry partitions, shear wall outlines | 7 (White/Black) | 0.50 mm (`50`) | `CONTINUOUS` | Yes |
| `A-DOOR` | Door panels, frames, and swing arcs | 3 (Green) | 0.25 mm (`25`) | `CONTINUOUS` | Yes |
| `A-GLAZ` | Windows, glazing mullions, curtain walls | 4 (Cyan) | 0.20 mm (`20`) | `CONTINUOUS` | Yes |
| `S-GRID` | Structural column and wall grid lines, grid bubbles | 8 (Dark Gray) | 0.13 mm (`13`) | `CENTER2` | Yes |
| `S-COLS` | Structural columns (concrete and steel) | 7 (White/Black) | 0.50 mm (`50`) | `CONTINUOUS` | Yes |
| `S-BEAM` | Structural beams, girders, joists (solid in section, dashed overhead) | 4 (Cyan) | 0.35 mm (`35`) | `CONTINUOUS` | Yes |
| `S-REBR` | Reinforcing bars, stirrups, ties, dowels, hooks | 1 (Red) | 0.35 mm (`35`) | `CONTINUOUS` | Yes |
| `S-FNDN` | Footings, grade beams, pile caps, foundation outlines | 6 (Magenta) | 0.35 mm (`35`) | `DASHED2` | Yes |
| `C-ROAD` | Roadway edges, pavement limits, curbs, lane markings | 7 (White/Black) | 0.35 mm (`35`) | `CONTINUOUS` | Yes |
| `C-TOPO` | Topographic contours, spot elevations, grading lines | 30 (Orange/Brown) | 0.18 mm (`18`) | `DASHED` | Yes |
| `G-ANNO-DIMS` | Dimension lines, extension lines, ticks, and dim text | 1 (Red) | 0.18 mm (`18`) | `CONTINUOUS` | Yes |
| `G-ANNO-TEXT` | General notes, callouts, leaders, room and member tags | 2 (Yellow) | 0.25 mm (`25`) | `CONTINUOUS` | Yes |
| `G-ANNO-HATC` | Concrete, masonry, earth, and material hatch fills | 9 (Light Gray) | 0.13 mm (`13`) | `CONTINUOUS` | Yes |
| `G-ANNO-TTLB` | Paper Space sheet border, title block frame, revision table | 7 (White/Black) | 0.50 mm (`50`) | `CONTINUOUS` | Yes |
| `G-ANNO-VPRT` | Paper Space viewport boundary frames (non-plot; legacy equivalent: `Defpoints`) | 5 (Blue) | 0.13 mm (`13`) | `CONTINUOUS` | No (`plot=0`) |

### 2.2 Mechanical and Manufacturing Layers (ASME Y14.5 / ISO 128 Aligned)

| Layer Name | Purpose | ACI Color | Lineweight (mm / DXF) | Linetype | Plot |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `M-OBJT` | Visible object edges, part outlines, primary profiles | 7 (White/Black) | 0.50 mm (`50`) | `CONTINUOUS` | Yes |
| `M-HIDD` | Hidden internal edges, blind holes, obscured features | 4 (Cyan) | 0.25 mm (`25`) | `HIDDEN2` | Yes |
| `M-CNTR` | Centerlines, axes of symmetry, bolt-circle pitch lines | 1 (Red) | 0.18 mm (`18`) | `CENTER2` | Yes |
| `M-SECT` | Cutting-plane lines, viewing-plane arrows | 6 (Magenta) | 0.70 mm (`70`) | `PHANTOM2` | Yes |
| `M-HATC` | Section cut cross-hatching (`ANSI31`, `ANSI32`, `ANSI37`) | 8 (Dark Gray) | 0.18 mm (`18`) | `CONTINUOUS` | Yes |
| `M-DIMS` | Linear, aligned, radial, diameter, and angular dimensions | 3 (Green) | 0.18 mm (`18`) | `CONTINUOUS` | Yes |
| `M-GDT` | GD&T feature control frames, datum targets, surface finish symbols | 2 (Yellow) | 0.25 mm (`25`) | `CONTINUOUS` | Yes |
| `M-TTLB` | Paper Space drawing border, title block, BOM and parts list | 7 (White/Black) | 0.50 mm (`50`) | `CONTINUOUS` | Yes |
| `M-VPRT` | Paper Space viewport frames (non-plot; legacy equivalent: `Defpoints`) | 5 (Blue) | 0.13 mm (`13`) | `CONTINUOUS` | No (`plot=0`) |

### 2.3 Non-Plot Viewport Layer Rule

- Always set `layer.dxf.plot = 0` on `G-ANNO-VPRT` or `M-VPRT` so viewport rectangles never appear on plotted PDFs or prints.
- AutoCAD's built-in `Defpoints` layer is intrinsically non-plotting, but dedicated `G-ANNO-VPRT` / `M-VPRT` layers with `plot = 0` are preferred for clean layer filtering and deterministic auditing (`scripts/cad_audit.py` verifies that every model-view `VIEWPORT` resides on a non-plot layer).

## 3. Standard Sheet Sizes, Margins, and Title Blocks

### 3.1 ISO A-Series Sheets (Metric, Landscape Default)

| Sheet | Outer Size (W x H mm) | Left Binding Margin (mm) | Top / Right / Bottom Margins (mm) | Printable Border Frame (W x H mm) | Typical Use |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `A4` | `297 x 210` | `20` | `10` | `267 x 190` | Single mechanical parts, connection details, calculation sketches |
| `A3` | `420 x 297` | `20` | `10` | `390 x 277` | Default technical sheet for plans, sections, multi-view mechanical parts |
| `A2` | `594 x 420` | `20` | `10` | `564 x 400` | Multi-bay structural framing plans, detailed assembly drawings |
| `A1` | `841 x 594` | `25` | `10` | `806 x 574` | Full architectural floor plans, DPWH highway/bridge sheets, civil site plans |

### 3.2 ANSI Sheets (Imperial, Landscape Default)

| Sheet | Outer Size (W x H in) | Metric Equivalent (mm) | Left Margin (in) | Top / Right / Bottom Margins (in) | Printable Border Frame (W x H in) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ANSI A` | `11.0 x 8.5` | `279.4 x 215.9` | `0.50` | `0.50` | `10.0 x 7.5` |
| `ANSI B` | `17.0 x 11.0` | `431.8 x 279.4` | `0.50` | `0.50` | `16.0 x 10.0` |
| `ANSI C` | `22.0 x 17.0` | `558.8 x 431.8` | `0.75` | `0.50` | `20.75 x 16.0` |
| `ANSI D` | `34.0 x 22.0` | `863.6 x 558.8` | `0.75` | `0.50` | `32.75 x 21.0` |

### 3.3 Title Block `BLOCK` Specification (`ATTRIB` Fields)

Define the title block as a reusable `BLOCK` (for example, `TITLE_BLOCK_A3` or `TITLE_BLOCK_ANSI_B`) on Layer `0` and insert it in Paper Space on `G-ANNO-TTLB` (or `M-TTLB`) anchored to the bottom-right corner of the inner border frame. Per ISO 7200, keep the title block width at or below `180 mm` on ISO sheets (typical `180 x 50 mm` for A3/A2/A1, `180 x 36 mm` for A4).

Required `ATTDEF` / `ATTRIB` tags:

| Tag Name | Purpose | Example Value |
| :--- | :--- | :--- |
| `PROJECT_NAME` | Project or client title | `PROPOSED 2-STOREY RESIDENCE` |
| `DRAWING_TITLE` | Specific view or sheet content | `SECOND FLOOR FRAMING PLAN` |
| `SHEET_NO` | Sheet code and sequence | `S-02` |
| `DWG_NO` | Document control number | `PRJ-2026-S02` |
| `SCALE` | Plotted viewport scale | `1:50` or `AS SHOWN` |
| `UNITS` | Model drawing units | `MILLIMETERS` |
| `DRAWN_BY` | Drafter initials or name | `J. DELA CRUZ` |
| `CHECKED_BY` | Reviewer or Engineer of Record | `ENGR. M. SANTOS` |
| `DATE` | Issue date (`YYYY-MM-DD`) | `2026-12-08` |
| `REV` | Revision identifier | `0` or `A` |

**Zero-Placeholder Rule:** Populate every title block attribute with verified project metadata or explicit discipline labels (e.g., `FOR REVIEW`, `N/A` when unissued). Never leave unresolved placeholder tokens (`TBD`, `XXX`, `TODO`, `PLACEHOLDER`) in `ATTRIB`, `TEXT`, or `MTEXT` fields—`scripts/cad_audit.py` flags these tokens and fails them under `--strict`.

## 4. Standard Viewport Scale Factors

Always choose a standard engineering scale so the model fits inside the Paper Space viewport with at least 10% to 15% breathing margin around annotations and callouts. Lock every model-view `VIEWPORT` with `VSF_LOCK_ZOOM` and place it on a non-plot layer (`plot = 0`).

| Standard Scale (`1:S`) | Scale Denominator (`S`) | Viewport Zoom (`mm` Model to `mm` Paper) | Viewport Zoom (`m` Model to `mm` Paper) | `view_height` Formula (`mm` Model) | `view_height` Formula (`m` Model) | Typical Discipline Use |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `1:1` | `1` | `1.0000` | `1000.0` | `vp_h * 1` | `vp_h * 0.001` | Mechanical parts, full-size joinery/hardware details |
| `1:5` | `5` | `0.2000` | `200.0` | `vp_h * 5` | `vp_h * 0.005` | Steel connections, rebar stirrup details, mechanical sub-assemblies |
| `1:10` | `10` | `0.1000` | `100.0` | `vp_h * 10` | `vp_h * 0.010` | Column/beam cross-sections, wall sections, stair details |
| `1:20` | `20` | `0.0500` | `50.0` | `vp_h * 20` | `vp_h * 0.020` | Enlarged room plans, toilet/kitchen details, footing details |
| `1:25` | `25` | `0.0400` | `40.0` | `vp_h * 25` | `vp_h * 0.025` | Structural foundation details, culvert/drainage sections |
| `1:50` | `50` | `0.0200` | `20.0` | `vp_h * 50` | `vp_h * 0.050` | Residential floor plans, elevations, framing plans |
| `1:100` | `100` | `0.0100` | `10.0` | `vp_h * 100` | `vp_h * 0.100` | Commercial floor plans, building elevations, structural key plans |
| `1:200` | `200` | `0.0050` | `5.0` | `vp_h * 200` | `vp_h * 0.200` | Site development plans, road cross-section sets, lot layouts |
| `1:500` | `500` | `0.0020` | `2.0` | `vp_h * 500` | `vp_h * 0.500` | Subdivision master plans, highway plan-and-profile sheets |

Where `vp_h` is the viewport height in Paper Space millimeters. For Imperial drawings (`in` Model to `in` Paper), use `view_height = vp_h_in * S` (for example, `1/4" = 1'-0"` corresponds to `S = 48`).

## 5. Text Height and Dimension Scaling Formulas

### 5.1 Plotted Paper Space Text Heights (ISO 3098 / ASME Y14.2)

| Text Category | Metric Plotted Height (`H_plot`) | Imperial Plotted Height | Notes |
| :--- | :--- | :--- | :--- |
| General notes, dimensions, callouts, leaders | `2.5 mm` to `3.5 mm` | `0.10 in` to `0.14 in` | `2.5 mm` is the strict legibility floor on A3/A4 prints; `3.0 mm` recommended for A1/A2. |
| Subtitles, section labels, detail titles | `3.5 mm` to `5.0 mm` | `0.14 in` to `0.20 in` | Underline or pair with scale subtitle at `2.5 mm`. |
| Drawing titles, sheet numbers, grid bubbles | `5.0 mm` to `7.0 mm` | `0.20 in` to `0.28 in` | Reserve `7.0 mm` for primary sheet number and title block headers. |

### 5.2 Model Space Scaling Formula

When placing text or dimensions in 1:1 Model Space intended to plot at scale `1:S`:

```text
H_model_mm = H_plot_mm * S                  (when Model is in mm and Paper is in mm)
H_model_m  = (H_plot_mm * S) / 1000.0       (when Model is in m and Paper is in mm)
H_model_in = H_plot_in * S                  (when Model is in in and Paper is in in)
```

Example: For a `1:50` structural plan drafted in millimeters (`$INSUNITS = 4`), `2.5 mm` plotted notes require `H_model = 2.5 * 50 = 125.0 mm`, and `5.0 mm` titles require `H_model = 5.0 * 50 = 250.0 mm`.

### 5.3 Dimension Feature Scaling Table

Configure each `DIMSTYLE` with base plotted values in Paper Space millimeters and set `dimscale = S` (for mm Model Space) or `dimscale = S / 1000.0` (for m Model Space). When placing dimensions directly in Paper Space, set `dimscale = 1.0`.

| DXF `DIMSTYLE` Variable | Purpose | Base Plotted Value (mm) | Base Plotted Value (in) | Effective Model Size at `1:S` (mm) |
| :--- | :--- | :--- | :--- | :--- |
| `dimtxt` | Dimension text height | `2.5` to `3.0` | `0.125` | `2.5 * S` to `3.0 * S` |
| `dimasz` | Arrowhead size (closed filled) | `2.5` | `0.125` | `2.5 * S` |
| `dimtsz` | Architectural tick size (`0` = use arrowheads) | `2.0` (Arch/Struct) or `0.0` (Mech) | `0.094` or `0.0` | `2.0 * S` |
| `dimexo` | Extension line offset from origin point | `1.5` | `0.0625` | `1.5 * S` |
| `dimexe` | Extension line extension past dimension line | `1.5` to `2.0` | `0.094` | `1.5 * S` to `2.0 * S` |
| `dimgap` | Gap between dimension line and dimension text | `1.0` | `0.045` | `1.0 * S` |
| `dimdli` | Baseline / stacked dimension line spacing | `8.0` to `10.0` | `0.375` | `8.0 * S` to `10.0 * S` |
| `dimtad` | Vertical text placement (`1` = above line) | `1` (ISO / Arch) or `0` (ANSI Mech) | `1` or `0` | N/A |
| `dimtih` / `dimtoh` | Text inside/outside horizontal (`0` = aligned with line) | `0` (ISO / Arch) or `1` (ANSI Mech) | `0` or `1` | N/A |
| `dimdec` | Decimal places for primary dimension text | `0` (mm Arch/Struct), `2` (m / Mech) | `2` or `3` | N/A |
| `dimscale` | Overall dimension scale multiplier | `1.0` (Paper Space) or `S` (Model Space) | `1.0` or `S` | Scales all geometric vars above |


## 6. Monochrome and DPWH-compatible CTB presets

Use this proposed engineering plotting preset unless the project provides an authoritative CTB. DPWH-compatible is a drafting convention, not certification of compliance with an unavailable agency template. Apply physical paper widths via CTB or equivalent backend mapping; preserve ByLayer properties (ACI here denotes indexed layer colors).

| Role | ACI | Paper lineweight mm | Monochrome output | DPWH-style shade |
|---|---:|---:|---|---|
| Primary cut structural walls/columns | 7 | 0.60 | Black | 100% black |
| Section profiles / sheet border | 1 | 0.50 | Black | 100% black |
| Visible outlines / walls | 2 | 0.35 | Black | 100% black |
| Door/window leaves and secondary geometry | 3 | 0.25 | Black | 85% black |
| Dimensions, leaders, callouts | 4 | 0.18 | Black | 100% black |
| Hidden / overhead | 5 | 0.18 | Black dashed | 70% black |
| Grids / centerlines | 6 | 0.13 | Black | 55% black |
| Hatches, background and furniture detail | 8 | 0.09 | Black or screened gray | 30–45% black |

Keep `DEFPOINTS`, viewport framing and construction-only layers non-plotting; no loose model geometry on DEFPOINTS. Use architectural `_DOTBLANK` ticks where specified, double-lined door leaves with accurate swing, and collinear wall cuts at openings; avoid duplicate edges. Use grayscale tiers for distinction without relying on color. Validate plotting widths on actual sheet scale and inspect 600-DPI crops.

Never invent PRC/PE licenses, PTR numbers, TINs, professional names, seals or rendered/forged signatures. For planning or educational drawings keep signatory fields blank or role-only ("Prepared By", "Reviewed By"); complete factual project information separately. Only user-supplied, verified authorization may support professional signatory metadata; never manufacture a signature or imply professional approval.
