---
name: bim
description: "Multi-discipline 3D BIM X-ray viewer with rebar, MEPF & QA."
---

# BIM

Build a measurable, interactive HTML5 coordination viewer, not a stamped design or an IFC authoring tool. Use for multi-discipline BIM X-ray, rebar and MEPF coordination. Route pure drafting to cad, design checks to structural, and generic single-system visualization elsewhere. Never infer field dimensions, reinforcement, loads or clearances without labeling assumptions.

## Stage 0: plan before modeling

Confirm source dimensions, levels and datum, structural and MEPF scope, construction status, clearances and delivery mode. Use ask for consequential missing inputs. Build a single-owner `plan_manifest.json` by the [architecture contract](references/bim-architecture-contract.md). Freeze IDs, coordinates, owners, dimensions, tolerances, exclusions, camera positions and runtime evidence targets. Resolve interfaces before modeling; record assumptions and changes rather than silently moving existing geometry. Use structural for independently scoped engineering calculations, estimate for quantities, and cad for explicit drafting output.

## Stage 1: construct and verify

1. Build audited architecture, structural, rebar and MEPF layer groups from the same geometry manifest. Build routed systems along physical centerlines with slope, fittings, terminals, hanger offsets, required separations and sleeve IDs. Coordinate real RC lintel cutouts, jamb bearings and stairwell landing notches; not overlapping solids. Do not make a clash disappear by hiding geometry.
2. Implement 12 exclusive layers with the rebar subfilter and seven X-ray modes (Alt+1-Alt+7). Make controls usable with keyboard, pointer and touch. Separate material opacity from visibility and restore original render state after each mode.
3. Batch rebar into at most eight instanced draw calls in the normal pass. Verify counts at runtime, not from source tokens. Validate cover, spacing, beam-column and column-pedestal continuity, crown collisions, void exclusions and unique ownership from the manifest. Use labels and cutaways to expose uncertainty, not to mask defects.
4. Validate the shared plan against [plan_manifest.v1.schema.json](references/plan_manifest.v1.schema.json) using `--manifest-json <plan_manifest.json> --json --strict`. Run [static](scripts/bim_static_audit.py) with `--html <viewer> --perf-gate --json --strict --clash-json <geometry> --clearance-json <clearance>` (finite cylinder/OBB, 15-axis OBB SAT and positive clearances). Run [six-check rebar audit](scripts/bim_rebar_audit.py) with `--rebar-json <bars> --json --strict`. Compare exports to manifest IDs and model transforms. Never skip approved penetrating pairs; use real voids. Static PASS is not WebGL or field certification.

## Stages 2-3: inspect and deliver

Run [runtime QA](scripts/bim_runtime_qa_template.py) with `--html <viewer> --out-dir <qa> --json --strict`: five camera views, `window.__BIM_QA__`, draw calls <=850, `vis_after_none === 0`, zero console/page errors. Run M1-M7, visual comparisons, and the scored [audit protocol](references/audit-protocol.md). Use delegate or max only when available and share the remediation budget; neither substitutes for the domain gates. Compose render only after freezing an audited viewer; independently verify render geometry. Re-run affected gates after changes. Deliver exact tested HTML, plan manifest, clash/clearance/rebar inputs/results, runtime captures and SHA-256 evidence, distinguishing verified, assumed and unverified items. If browser/WebGL is unavailable label the deliverable **STATIC-CHECKED (RUNTIME UNVERIFIED)**, never a final pass.

Compose architecture-walkthrough for circulation, architecture-interior for editing, 3d for geometry, render after audited freeze, structural only for verified read-only envelopes. Opt-in MEPF permit drafts hand off their owned loads and physical routes; never activate or certify them implicitly. Retain every independent domain gate.

Skip superseded manifest solids. Hide rebar in Normal/Cutaway unless explicitly isolated. Verify intended MEPF connectivity, capture close-up junction evidence, and require N-way SHA-256 parity for copies of the same deliverable.

- [Gemini Task adapter](adapters/gemini-task.md)
- [Codex adapter](adapters/codex.md)
- [Antigravity adapter](adapters/antigravity.md)
- [Evaluation scenarios](evaluations/SCENARIOS.md)
