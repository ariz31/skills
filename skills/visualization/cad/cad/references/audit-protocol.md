# CAD Audit Protocol and Quality Gate

## 1. Gate Threshold and Verdict Rules

Every CAD deliverable produced by the `cad` skill must pass a deterministic Python audit (`scripts/cad_audit.py`) and a direct visual inspection of rendered PNG/PDF sheets before delivery.

A drawing earns `VERDICT: PASS` only when both conditions hold:

- **Composite Score:** `>= 95/100` across the five rubric categories below.
- **Zero Critical Defects:** Zero triggered items from the Critical-Defect Veto list.

If any Critical-Defect Veto triggers, the verdict is automatically `FAIL` regardless of the numeric score. Remediate all critical defects and re-run `scripts/cad_audit.py` plus visual inspection until the drawing achieves `>= 95/100` with zero critical defects.

## 2. 100-Point Audit Rubric

Score each category from deterministic audit evidence and visual inspection:

| Category | Max Points | Evaluation Criteria |
| --- | ---: | --- |
| Geometry & Dimensional Accuracy | 30 | 1:1 true Model Space scale; exact parametric coordinates matching specification (or verbatim `structural_model.v1.json`) within tolerance; zero NaN/Inf, zero-length, or duplicate entities; valid closed `LWPOLYLINE` hatch boundaries; `doc.audit()` returns zero errors. |
| CAD Standards & Layer Hygiene | 20 | Explicit `$ACADVER`, `$INSUNITS`, `$MEASUREMENT`, and `$LUNITS`; disciplined semantic layer naming (ISO 13567 / AIA / ASME); `ByLayer` colors, linetypes, and lineweights (including `color=256` on `HATCH`); zero loose Model Space geometry on Layer `0` or `Defpoints`; reusable `BLOCK` definitions for repeating symbols. |
| Completeness & Annotations | 20 | All requested views, sections, details, and schedules present; associative `DIMENSION` entities with rendered `*D` geometry blocks; legible `MTEXT`/`TEXT` callouts, grid bubbles, and section markers; zero unresolved title-block placeholders (`TBD`/`XXX`); no fabricated dimensions or unverified code claims. |
| Paper Space & Plot Readiness | 15 | Configured Paper Space layout(s) with standard sheet size, title block, and border; properly scaled `VIEWPORT` entities with valid extents, zoom-lock (`VSF_LOCK_ZOOM`) enabled, and placement on a non-plot viewport layer (`plot = 0`); clean plot hierarchy and readable lineweights on white paper background. |
| Verification & Visual QA | 15 | `scripts/cad_audit.py` executed with `--strict` and exit code `0`; high-DPI PNG and plotted PDF generated and visually inspected via `view_file`; zero clipped views, text collisions, or unreadable overlays. |

**Total:** `100` points. **PASS Threshold:** `>= 95/100` AND `0` critical defects.

## 3. Critical-Defect Veto List

Any single occurrence below forces `VERDICT: FAIL` and blocks delivery until resolved:

1. **`doc.audit()` fatal errors:** `ezdxf` auditor reports one or more unrecovered DXF structural errors.
2. **Empty Model Space or NaN/Inf coordinates:** Model Space contains `0` entities, or any entity vertex, center, insertion point, radius, or boundary path contains `NaN` or `Inf`.
3. **Material dimensional discrepancy:** Computed geometry deviates from the user specification, governing calculation, or `structural_model.v1.json` beyond stated drafting tolerance.
4. **Unrendered or missing dimension geometry:** Any `DIMENSION` entity lacks a valid rendered geometry block (empty or missing `*D` block), or required dimensions are omitted.
5. **Loose model geometry on Layer `0`:** Model Space contains loose drawing entities placed directly on Layer `0` (entities inside `BLOCK` definitions on Layer `0` are valid and exempt).
6. **Missing or invalid `$INSUNITS`:** Header `$INSUNITS` is absent, set to `0` (Unitless), invalid, or mismatches `--expected-units`.
7. **Unclosed hatch boundaries:** Any `HATCH` entity has zero boundary paths or an open/unclosed polyline or edge loop.
8. **Clipped, overlapping, or unreadable visual plot:** Rendered PNG/PDF exhibits cut-off geometry, illegible/microscopic text, colliding dimension strings, or broken viewport framing.
9. **Fabricated dimensions or code compliance:** Unverified dimensions, mutated structural values, invented capacities, or fabricated code citations (NSCP, AISC, ASME, ISO) not grounded in user inputs or verified calculations.

## 4. Automated Verification Procedure

Run `scripts/cad_audit.py` on every generated `.dxf` file before visual QA:

```bash
python3 scripts/cad_audit.py <input.dxf> \
  --render-dir <qa_renders_dir> \
  --pdf-out <output.pdf> \
  --json-out <audit_report.json> \
  --expected-units <mm|m|in|ft> \
  --strict
```

### 4.1 Pre-Mutation Execution Order

`scripts/cad_audit.py` MUST execute all entity, header, coordinate, layer, hatch, dimension, viewport, and title-block checks on the unmodified DXF document **BEFORE** calling `doc.audit()`. Calling `doc.audit()` first mutates the in-memory `ezdxf` document in place (for example, auto-deleting unrendered `DIMENSION` entities or silently repairing broken references), which would mask real defects from downstream entity checks.

### 4.2 Deterministic Checks Executed

The script executes eleven deterministic checks in order and exits with `0` on PASS or `1` on failure:

1. **Header Validation:** Verifies `$ACADVER`, `$INSUNITS`, `$MEASUREMENT`, `$LUNITS`, and unit parity against `--expected-units` (missing/unitless/mismatched `$INSUNITS` = critical; Metric/Imperial `$MEASUREMENT` or `$LUNITS` mismatch = minor).
2. **Entity Inventory & Extents:** Tabulates Model Space entity counts by layer and DXF type and computes Model Space bounding box extents (`0` Model Space entities = critical).
3. **Finite Coordinate Check:** Scans `LINE`, `LWPOLYLINE`, `POLYLINE`, `CIRCLE`, `ARC`, `ELLIPSE`, `SPLINE`, `TEXT`, `MTEXT`, `INSERT`, `HATCH`, `3DFACE`, `POINT`, `SOLID`, `TRACE`, `LEADER`, and `DIMENSION` across Model Space and Paper Space for `NaN`/`Inf` (critical).
4. **Zero-Length & Degenerate Entity Check:** Flags lines or polylines shorter than `1e-6`, circles/arcs with radius `<= 0`, zero-sweep arcs, and zero-height text (minor).
5. **Duplicate Geometry Detection:** Detects exact and near-duplicate lines, circles, arcs, and polylines within `1e-4` tolerance (minor).
6. **Layer Hygiene Check:** Flags loose Model Space entities on Layer `0` (critical) or `Defpoints` (minor), entities referencing undefined layers (minor), `HATCH` entities with non-`ByLayer` color (`color != 256`, minor), and other hard-coded non-`ByLayer` colors, linetypes, or lineweights (warnings).
7. **Hatch Boundary Integrity:** Verifies every `HATCH` entity has non-empty, closed polyline or edge boundary paths (critical).
8. **Dimension Parity Check:** Verifies each `DIMENSION` entity has a populated rendered `*D` geometry block (critical if missing or empty; warning if `0` dimensions exist).
9. **Paper Space, Viewport Zoom-Lock & Non-Plot Layer Check:** Verifies non-Model Space layouts, model-view `VIEWPORT` presence (`id != 1`), positive viewport width/height/`view_height`, zoom-lock flag (`VSF_LOCK_ZOOM`), and placement on a non-plot layer (`layer.dxf.plot == 0` or `Defpoints`) (minor).
10. **Title-Block Placeholder Check:** Scans Paper Space `ATTRIB`, `TEXT`, and `MTEXT` strings for unresolved placeholder tokens such as `TBD`, `XXX`, `TODO`, or `PLACEHOLDER` (minor).
11. **DXF Structural Audit (Runs Last):** Executes `doc.audit()` after checks 1–10 complete; records fatal structural errors (critical) and automatic fixes (warnings).

### 4.3 `--strict` Promotion Rules

- **Default mode (no `--strict`):** Exits `1` (`FAIL`) if any **critical defect** occurs (or if rendering fails when `--render-dir`/`--pdf-out` is requested). Minor defects and warnings are recorded in the console and `--json-out` report without failing the exit code.
- **Strict mode (`--strict`, mandatory for final sign-off):** Promotes **every minor defect** — `$MEASUREMENT`/`$LUNITS` unit-system mismatches, degenerate entities, duplicate geometry, `Defpoints` clutter, undefined layers, non-`ByLayer` `HATCH` colors (`color != 256`), Paper Space viewport extent/zoom-lock/non-plot-layer violations, and unresolved title-block placeholder tokens (`TBD`/`XXX`/`TODO`/`PLACEHOLDER`) — to `FAIL` (exit code `1`).

## 5. Visual QA Checklist

After `scripts/cad_audit.py` writes the rendered PNG(s) and PDF, inspect every sheet directly using `view_file`:

- **Framing & Extents:** Confirm all views, details, and title block borders sit cleanly inside sheet margins with zero clipped geometry.
- **Dimension & Text Legibility:** Confirm dimension values, arrows/ticks, callouts, and title block fields are readable at print scale with zero overlapping text or colliding leader lines.
- **Lineweight & Color Hierarchy:** Confirm primary geometry (cut walls, steel profiles, outlines) reads heavier than secondary lines (gridlines, hatches, dimensions, centerlines) on the white plot background.
- **Hatch & Fill Cleanliness:** Confirm hatch patterns stay strictly inside closed boundaries with appropriate pattern scale (neither solid black blobs nor invisible).
- **Geometric & Scale Fidelity:** Confirm proportions, orthogonality, symmetry, grid alignment, and viewport scale match the stated specification.
- **Title Block & Metadata:** Confirm drawing title, sheet number, units, scale, date, and discipline notes are populated with zero placeholder tokens (`TBD`, `XXX`).

## 6. Honest Fallback Disclosures

Never fabricate verification evidence, rendered images, or binary formats when runtime tools are absent:

- **Visual Rendering Unavailable:** If `matplotlib` or `ezdxf.addons.drawing` is unavailable or fails in the host environment, run `scripts/cad_audit.py` without `--render-dir`/`--pdf-out` to verify all deterministic DXF checks, then disclose explicitly in `VISUAL QA:` that PNG/PDF rendering was unavailable and visual inspection could not be performed. Never invent visual observations or claim a full `>= 95/100` visually verified sign-off without inspecting rendered sheets.
- **`.dwg` Conversion Unavailable:** If neither `ODAFileConverter` nor `dxf2dwg` is installed (or conversion returns an error), deliver the verified R2018 `.dxf` (plus plotted `.pdf` when available), never rename `.dxf` to `.dwg`, and include one concise AutoCAD conversion note (`SAVEAS` -> `AutoCAD 2018 Drawing (*.dwg)`).

## 7. Exact Audit Report Format

Record the final audit outcome using this exact structure:

```text
SCORE: <integer>/100
VERDICT: <PASS | FAIL>
CHECKS EXECUTED:
- Header: $ACADVER=<ver>, $INSUNITS=<code/unit>, $MEASUREMENT=<val>, $LUNITS=<val>
- Inventory & Extents: <total> Model Space entities across <n> layers; bbox (<min_x>, <min_y>) to (<max_x>, <max_y>)
- Finite Coordinates: <count> non-finite values
- Degenerate Entities: <count> zero-length/invalid entities
- Duplicate Entities: <count> duplicates (tol 1e-4)
- Layer Hygiene: <n0> on Layer 0, <ndef> on Defpoints, <ncolor> non-ByLayer colors, <nlt> non-ByLayer linetypes, <nlw> non-ByLayer lineweights
- Hatches: <total> hatches, <unclosed> invalid/unclosed
- Dimensions: <total> dimensions, <unrendered> missing geometry blocks
- Paper Space & Viewports: <n_layouts> layouts, <n_vp> model viewports (<unlocked> unlocked zoom, <plottable> on plottable layer)
- Title-Block Placeholders: <count> unresolved placeholder tokens (TBD/XXX)
- doc.audit() [post-check]: <errors> errors, <fixes> fixes
CRITICAL DEFECTS:
- <None | itemized list of critical defects with entity handles/layers>
MINOR DEFECTS:
- <None | itemized list of minor defects and rubric deductions>
VISUAL QA:
- <Sheet/PNG filenames inspected via view_file and concise verification observations | explicit disclosure if renderer unavailable>
```

## 8. Remediation Policy

When `VERDICT: FAIL` occurs:

1. Fix every item under `CRITICAL DEFECTS` at the parametric Python generator source (do not manually patch raw DXF text).
2. Fix minor defects until `--strict` exits `0` and the rubric score reaches `>= 95/100`.
3. Re-run `scripts/cad_audit.py` with `--render-dir`, `--pdf-out`, `--json-out`, and `--strict`, and re-inspect the updated PNG/PDF via `view_file`.
4. Stop once the drawing achieves `>= 95/100` with `0` critical defects and clean visual QA.
