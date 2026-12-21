---
name: cad
description: AutoCAD/DXF/DWG drawings, AutoLISP and Python audit. Use @cad.
---
# CAD

Generate AutoCAD-compatible DXF/DWG drawings, plotted PDFs and CAD scripts from one deterministic Python model. Activate for `@cad`, `/cad`, `$cad`, AutoCAD/DXF/DWG, 2D drafting, Paper Space or `.scr`/`.lsp`; not web models (`3d`), member analysis (`structural`) or conceptual prose.

## 1. Intake, boundaries, and composition

Lock discipline, scope, units (`mm`, `m`, `in`, `ft`), datum, standards, views and verified inputs. Never invent dimensions, coordinates, reinforcement, code clauses, PRC/PE licenses, PTRs, TINs or signatures. Planning/educational sheets remain unsigned; use blank or role-only signatory lines.

- **Composition:** Use `ask` for missing dimensions, units, or sheet scope. Pair with `3d` when an interactive Three.js/WebGL model is requested alongside CAD drawings, preserving shared IDs and dimensions without substituting formats. Consume member sizes, schedules, and `structural_model.v1.json` from `structural` verbatim without altering calculations. Pass verified quantities to `estimate` without putting unverified pricing on drawings. Use `review` for read-only CAD audits. Activate `delegate` for multi-sheet (`>=3` sheets) or multi-discipline packages; its 9/10 gate never overrides `cad`'s `>=95/100` gate. Under `max` or `ultra`, share the unified 3-round remediation cap with no nested dispatch.
- **Runtime detection:** Probe Python/`ezdxf`, PDF/PNG renderers, `.dwg` converters (ODA File Converter or LibreDWG), and native sub-agents before promising converted, plotted, or independent outputs.

## 2. Coordinate contract and 1:1 Model Space geometry

Compute all coordinates, curves, offsets, and schedules from one parametric Python source so geometry, dimensions, and labels never drift. Follow [geometry and entities](references/geometry-and-entities.md) for entity rules and tolerances.

- **1:1 Model Space & units:** Draft geometry at true 1:1 scale in Model Space; apply viewport scales strictly in Paper Space (`LAYOUT`). Set `$INSUNITS` and `$MEASUREMENT` explicitly in the DXF header.
- **Topology & blocks:** Require finite coordinates, no zero-length/duplicate entities, endpoint snapping, `close=True` LWPOLYLINE loops for all closed shapes/hatches (never four independent lines or coincident open endpoints), and named BLOCK/INSERT symbols.
- **2D-first with 3D support:** Default to 2D orthographic plans, elevations, sections, and details. For 3D CAD, emit 3D DXF meshes/faces/wireframes, companion AutoLISP (`.lsp`) or `.scr` scripts for native ACIS solids, or STEP if CadQuery/OpenCASCADE is installed.

## 3. Standards, CAD hygiene, and output pipeline

Follow [drafting standards](references/drafting-standards.md) for discipline layers, ACI colors, lineweights, linetypes, text heights, and sheet layouts. Default to Metric SI (`mm`/`m`) with NSCP 2015, DPWH, ISO 13567, ISO 128, and AIA conventions, or ASME Y14.5/Imperial on request. Assign every model entity to a named semantic layer with `ByLayer` properties; keep zero loose entities on Layer `0` (reserved for `BLOCK` definitions). Use scaled associative `DIMSTYLE` matching Model Space geometry, and configure Paper Space sheets with borders, complete non-placeholder title blocks, non-plot viewport layers, and locked scaled `VIEWPORT` objects.

Use DPWH/monochrome CTB hierarchy, closed-miter/bevel PDF paths, geometry-first annotation masking, Paper-Space `LinetypeStage2d` scale parity and explicit overhead/hidden dash geometry when needed. Build from one verified generator:
1. Primary DXF R2018 (`AC1032`) via `ezdxf`.
2. Optional `.scr`/`.lsp` scripts for native AutoCAD macros or 3D ACIS solids.
3. Automatic `.dwg` conversion when ODA File Converter or LibreDWG is available; otherwise deliver verified `.dxf` and disclose the `.dxf` fallback transparently without faking `.dwg`.
4. Print-ready scaled `.pdf` sheet alongside the CAD file.

## 4. Verification gate (>=95/100) and fallbacks

Load [audit protocol](references/audit-protocol.md) and [evaluation scenarios](evaluations/SCENARIOS.md). Run [CAD audit](scripts/cad_audit.py) with `--expected-units`, `--json-out`, `--strict` (near-closed loops fail). Generate new plots with `--render-dir`/`--pdf-out`; verify existing plots with read-only `--verify-pdf` instead. Inspect every sheet plus five 600-DPI crops: junction, door/window, dense core, grid-over-text, title-block corner.

- **PASS:** `>=95/100` across Geometry & Accuracy (30), CAD Standards & Layer Hygiene (20), Completeness & Annotations (20), Paper Space & Plot Readiness (15), and Verification & Visual QA (15), with zero critical defects.
- **Critical-defect veto:** Any `doc.audit()` error, wrong Model Space scale or `$INSUNITS`, NaN/Inf or broken topology, fabricated dimensions, uninspected render, or illegible/clipped plot vetoes PASS; placeholder title blocks, unlocked/plotting viewports, and non-ByLayer `HATCH` colors fail `--strict` as minor defects. Fix defects at source and re-audit.
- **Fallbacks:** Without visual inspection, run static checks and disclose `STATIC-CHECKED (VISUAL UNVERIFIED)`. Without Python/`ezdxf`, block PASS even under minima/fast. Without sub-agents, run sequential passes labeled `SELF-REVIEW`.

- [antigravity adapter](adapters/antigravity.md)
- [codex adapter](adapters/codex.md)
- [gemini-task adapter](adapters/gemini-task.md)

Chain `cad -> 3d/bim -> render` for distinct viewer and geometry-locked capture outputs; retain CAD verification.
