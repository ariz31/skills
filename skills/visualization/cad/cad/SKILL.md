---
name: cad
description: Create AutoCAD/DXF/DWG 2D plans, details, and 3D CAD or AutoLISP scripts with deterministic Python audit and a 95/100 gate. Use @cad, /cad, or CAD drafting requests.
---
# CAD

Produce engineering-accurate AutoCAD-compatible DXF/DWG drawings, plotted PDF sheets, and optional CAD scripts from one deterministic Python model. Activate for `@cad`, `/cad`, `$cad`, or AutoCAD, DXF, DWG, technical drafting, 2D plans/sections/details, Paper Space sheets, or `.scr`/`.lsp` requests. Do not activate for interactive Three.js/WebGL web models (`3d`), frame/member analysis and sizing (`structural`), or prose-only questions.

## 1. Intake, boundaries, and composition

Lock discipline/scope (civil, structural, architectural, mechanical, site), linear units (`mm`, `m`, `in`, `ft`), datum, governing standards, sheet views, and verified inputs before drafting. Never invent dimensions, survey coordinates, concealed reinforcement, or code clauses. Outputs are planning or educational artifacts, never signed/sealed professional engineering certification.

- **Composition:** Use `ask` for missing dimensions, units, or sheet scope. Pair with `3d` when an interactive Three.js/WebGL model is requested alongside CAD drawings, preserving shared IDs and dimensions without substituting formats. Consume member sizes, schedules, and `structural_model.v1.json` from `structural` verbatim without altering calculations. Pass verified quantities to `estimate` without putting unverified pricing on drawings. Use `review` for read-only CAD audits. Activate `delegate` for multi-sheet (`>=3` sheets) or multi-discipline packages; its 9/10 gate never overrides `cad`'s `>=95/100` gate. Under `max` or `ultra`, share the coordinator's retry budget with no nested dispatch.
- **Runtime detection:** Probe Python/`ezdxf`, PDF/PNG renderers, `.dwg` converters (ODA File Converter or LibreDWG), and native sub-agents before promising converted, plotted, or independent outputs.

## 2. Coordinate contract and 1:1 Model Space geometry

Compute all coordinates, curves, offsets, and schedules from one parametric Python source so geometry, dimensions, and labels never drift. Follow [geometry and entities](references/geometry-and-entities.md) for entity rules and tolerances.

- **1:1 Model Space & units:** Draft geometry at true 1:1 scale in Model Space; apply viewport scales strictly in Paper Space (`LAYOUT`). Set `$INSUNITS` and `$MEASUREMENT` explicitly in the DXF header.
- **Topology & blocks:** Enforce finite coordinates (zero NaN/Inf), zero-length and duplicate removal, exact endpoint snapping, closed `LWPOLYLINE` hatch boundaries, and named `BLOCK`/`INSERT` definitions for symbols, grids, markers, and title blocks.
- **2D-first with 3D support:** Default to 2D orthographic plans, elevations, sections, and details. For 3D CAD, emit 3D DXF meshes/faces/wireframes, companion AutoLISP (`.lsp`) or `.scr` scripts for native ACIS solids, or STEP if CadQuery/OpenCASCADE is installed.

## 3. Standards, CAD hygiene, and output pipeline

Follow [drafting standards](references/drafting-standards.md) for discipline layers, ACI colors, lineweights, linetypes, text heights, and sheet layouts. Default to Metric SI (`mm`/`m`) with NSCP 2015, DPWH, ISO 13567, ISO 128, and AIA conventions, or ASME Y14.5/Imperial on request. Assign every model entity to a named semantic layer with `ByLayer` properties; keep zero loose entities on Layer `0` (reserved for `BLOCK` definitions). Use scaled associative `DIMSTYLE` matching Model Space geometry, and configure Paper Space sheets with borders, complete non-placeholder title blocks, non-plot viewport layers, and locked scaled `VIEWPORT` objects.

Build all deliverables from one verified generator script:
1. Primary DXF R2018 (`AC1032`) via `ezdxf`.
2. Optional `.scr`/`.lsp` scripts for native AutoCAD macros or 3D ACIS solids.
3. Automatic `.dwg` conversion when ODA File Converter or LibreDWG is available; otherwise deliver verified `.dxf` and disclose the `.dxf` fallback transparently without faking `.dwg`.
4. Print-ready scaled `.pdf` sheet alongside the CAD file.

## 4. Verification gate (>=95/100) and fallbacks

Load [audit protocol](references/audit-protocol.md) and [evaluation scenarios](evaluations/SCENARIOS.md). Run [CAD audit script](scripts/cad_audit.py) with `--expected-units`, `--render-dir`, `--pdf-out`, `--json-out`, and `--strict`, then visually inspect every rendered high-DPI PNG for lineweight hierarchy, legibility, clipping/overlap, scale, and title-block completeness.

- **PASS:** `>=95/100` across Geometry & Accuracy (30), CAD Standards & Layer Hygiene (20), Completeness & Annotations (20), Paper Space & Plot Readiness (15), and Verification & Visual QA (15), with zero critical defects.
- **Critical-defect veto:** Any `doc.audit()` error, wrong Model Space scale or `$INSUNITS`, NaN/Inf or broken topology, fabricated dimensions, uninspected render, or illegible/clipped plot vetoes PASS; placeholder title blocks, unlocked/plotting viewports, and non-ByLayer `HATCH` colors fail `--strict` as minor defects. Fix defects at source and re-audit.
- **Fallbacks:** Without visual inspection, run static checks and disclose `STATIC-CHECKED (VISUAL UNVERIFIED)`. Without Python/`ezdxf`, disclose unverified geometry and block PASS. Without sub-agents, run sequential passes labeled `SELF-REVIEW`.

- [antigravity adapter](adapters/antigravity.md)
- [codex adapter](adapters/codex.md)
- [gemini-task adapter](adapters/gemini-task.md)

Compose bim or render only for distinct requested multidisciplinary viewer or geometry-locked capture deliverables; preserve CAD verification.
