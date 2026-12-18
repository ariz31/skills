---
name: bim
description: "Multi-discipline 3D BIM X-ray HTML5 viewer with rebar & MEPF."
---

# BIM

Build a measurable, interactive HTML5 coordination viewer, not a stamped design or an IFC authoring tool. Use for multi-discipline BIM X-ray, rebar and MEPF coordination. Route pure drafting to cad, design checks to structural, and generic single-system visualization elsewhere. Never infer field dimensions, reinforcement, loads or clearances without labeling assumptions.

## Stage 0: plan before modeling

Confirm source dimensions, levels and datum, structural and MEPF scope, construction status, clearances and delivery mode. Use ask for consequential missing inputs. Build a single-owner `plan_manifest.json` by the [architecture contract](references/bim-architecture-contract.md). Freeze IDs, coordinates, owners, dimensions, tolerances, exclusions, camera positions and runtime evidence targets. Resolve interfaces before modeling; record assumptions and changes rather than silently moving existing geometry. Use structural for independently scoped engineering calculations, estimate for quantities, and cad for explicit drafting output.

## Stage 1: construct and verify

1. Build audited architecture, structural, rebar and MEPF layer groups from the same geometry manifest. Build routed systems along physical centerlines with slope, fittings, terminals, clearances and tagged penetrations. Do not make a clash disappear by hiding geometry.
2. Implement 12 exclusive layers with the rebar subfilter and seven X-ray modes (Alt+1–Alt+7). Make controls usable with keyboard, pointer and touch. Separate material opacity from visibility and restore original render state after each mode.
3. Batch rebar into at most eight instanced draw calls in the normal pass. Verify counts at runtime, not from source tokens. Validate cover, spacing and unique element ownership from the manifest. Use labels and cutaways to expose uncertainty, not to mask defects.
4. Run [the static checker](scripts/bim_static_audit.py) using `--html <viewer> --json --strict --clash-json <geometry>`. Run the independent finite-cylinder/OBB gate before interaction polish. Verify every applicable pair with actual dimensions and identify approved penetrations separately. A static pass is not a WebGL, geometry-completeness or field certification.

## Stages 2–3: inspect and deliver

Run M1–M7, visual comparisons, console and WebGL checks, and the scored [audit protocol](references/audit-protocol.md). Use delegate or max only when available and share the remediation budget; neither substitutes for the domain gates. Compose render only after freezing an audited viewer; independently verify render geometry. Re-run affected gates after changes. Deliver the exact tested HTML, plan manifest, clash input/results and SHA-256 evidence, distinguishing verified, assumed and unverified items. If browser/WebGL is unavailable label the deliverable **STATIC-CHECKED (RUNTIME UNVERIFIED)**, never a final pass.

Compose architecture-walkthrough for walkable inspection and 3d for related geometry, retaining BIM clash and independent domain gates.
