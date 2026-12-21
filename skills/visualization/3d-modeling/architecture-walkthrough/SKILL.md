---
name: architecture-walkthrough
description: "Interactive Three.js architecture and landscape walkthroughs."
---

# Architecture Walkthrough

Create a single-file interactive 3D architectural or landscape viewer with realistic scene geometry, first-person movement, orbit inspection and minimalist controls. Activate on @architecture-walkthrough, /architecture-walkthrough, $architecture-walkthrough or genuine interactive walkable architecture intent. Do not substitute it for static images, ordinary explanations, cinematic-only animation or drawings. Compose required 3d for geometry, rendering and its universal Z-fighting audit; this skill owns walkthrough and viewport UX.

## 1. Intake and scope

Lock site, dimensions, source drawings, datum, levels, walkable surfaces, landscape, materials, lighting, target devices, offline requirements and deliverable. Use ask only for material unknowns. Label approximations; do not invent surveyed measurements. Default pure 3D HTML: no CAD pane, DXF payload, export control or CAD dependency. Compose cad only for explicitly requested CAD/DXF/2D drafting output; cad owns drawing/parity.

## 2. Scene and interface

Use [scene and UI protocol](references/scene-and-ui-protocol.md). One metric parametric SPEC drives architecture, landscape, walkable zones, metadata and measurements. Use stable IDs and nominal geometry, physical reveals/split solids before render-only offsets; apply the canonical 3d geometry, rendering and audit protocols. Build accurate source-based geometry, procedural PBR textures, organic vegetation and daylight/night lighting. Full-bleed viewport, single-line title, icon-only walkthrough, movable floating controls, no redundant badges. Model complete enclosed interiors with reversible auto-cutaway; all interior presets and walkthrough restore the shell. Pin compatible Three.js and addons with an ES module import map when using remote modules. Extend existing source/model directly; never rebuild from a summary. Compose bim or render when their distinct deliverables are requested. With BIM, model actual RC lintel cuts/reveals and stairwell/landing notches; retain its rebar, clash, clearance and runtime gates, including `vis_after_none === 0`. Render receives only frozen audited geometry/cameras. Clearly disclose CDN dependence or bundle verified local dependencies for offline delivery.

## 3. Movement and input

Follow [walkthrough input contract](references/walkthrough-input-contract.md) for M1-M7: one authoritative mode/state; clean orbit handoff; no entry-key double trigger; automatic concurrent keyboard, pointer and touch; dynamic bottom-left joystick, independent full-screen look, complete synchronous cleanup; Pegman filters walkable elevations, normals and bounds. Preserve orientation with quaternion-based Euler conversion; reset/presets/orthographic/measure exit walkthrough cleanly. Never teleport to roof/basin or stale landing. When levels are connected, sample explicit walkable stairs, notched landings and ramps with bounded elevation changes and reject disconnected surfaces or false walk targets over slab voids. Use a deterministic tick and collision/walk-ground policy; apply canonical 3d wheel anti-spike normalization, pinch preservation and zero residual zoom.

## 4. Implement and deliver

Apply scale-adaptive tiering, Early-Z, shadow invalidation and GPU hygiene from the [scene protocol](references/scene-and-ui-protocol.md).

Separate SPEC, scene builder, controller and shell. Bind actual viewer events to the testable controller; expose the required DOM and the same controller factory for verification. Validate finite buffers/transforms, resize/DPR, touch, keyboard focus, resource cleanup and initialization/error states. Use textContent for untrusted inspector values. No fake controls, duplicate state machines or fabricated tests. Deliver exact verified HTML, instructions and assumptions.

## 5. Verify

Run [behavior verifier](scripts/verify_walkthrough_template.js) with Node on the exact HTML (all applicable cases, including M1.4, PERF and M7 for multilevel circulation), plus canonical 3d coplanarity/geometry checks. Follow [audit protocol](references/audit-protocol.md): scene 25, visuals/UI 20, M1-M7 30, performance/resilience 15, code/evidence 10; PASS >=95/100, no critical veto. Require independent audit where available; disclose SELF-REVIEW otherwise. Real browser orbit, multi-touch, device layout and visual inspection are separate from deterministic mock tests. If runtime/essential evidence missing, report provisional/FAIL, not certified.

## 6. Composition and remediation

For complex sites use delegate with architecture, landscape and controller/QA workstreams; preserve one integrated shell and exact final candidate gate. Under max use its unified three-round remediation cap and no nested budget. Correct defects and rerun affected tests; at blocker report verified partial work and gaps. Do not activate CAD implicitly. When composed with sibling architecture or BIM skills on one building, deliver independent standalone HTML per skill from one shared frozen plan_manifest.json/SPEC and modular geometry builder; deterministically rebuild every companion after shared geometry edits, preserving each native UX and audit gate. Validate shared plan revisions against [plan_manifest.v1.schema.json](references/plan_manifest.v1.schema.json) before freezing or recompiling them.

Host-specific guidance: [Gemini Task](adapters/gemini-task.md), [Antigravity](adapters/antigravity.md), [Codex](adapters/codex.md). See [evaluation scenarios](evaluations/SCENARIOS.md).
