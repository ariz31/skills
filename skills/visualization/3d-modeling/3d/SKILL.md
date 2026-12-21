---
name: 3d
description: Source-grounded interactive Three.js models, single HTML, with a 95/100 gate.
---

# 3D

Build source-grounded parametric Three.js models in interactive HTML. Activate for @3d, /3d, legacy threejs-modeling aliases, or genuine WebGL, terrain, digital twin, cutaway or exploded model work. Compose CAD/BIM only for interactive 3D deliverables; pure drafting belongs to CAD. Clarify missing subjects. Exclude informational, image-only and incidental requests.

## 1. Define contract
Lock audience, scope, detail, sources, dimensions, units, interactions and delivery. Prefer approved measurements/drawings, authoritative survey/GIS/manufacturer sources, then attributed secondary sources. Disclose conflicts, uncertainty and conceptual vs measured scope. Retain source-linked IDs, values, units, datum, provenance and tolerance. Never invent dimensions, coordinates, concealed details or compliance. Default SI (1 unit = 1 m), right-handed Y-up, explicit origin/orientation/datum and local metric coordinates with georeferencing transforms.

## 2. Geometry
Prevent Z-fighting in every domain: resolve positive-area coplanar opaque overlap with physical reveal, segmentation or rendered micro-recess, preserving nominal dimensions. Audit the exact artifact.

Use semantic assemblies and inventory. Canonical parameters drive placements, rotations, profiles, openings, connections, clearances and elevations. Use accurate primitives, extrusions, sweeps, curves, meshes or validated assets; label abstractions. Model visible and hidden interfaces without invented reinforcement/services. Measure original geometry, not exploded/cutaway presentation. Preserve IDs, names, dimensions, provenance, materials and layers. Load [geometry protocol](references/geometry-protocol.md).

## 3. Visual fidelity and interaction
Use an icon-only viewport: no permanent debug, status or mouse hints.

Follow realism, grounding, close-up, orthographic and idle-render rules; balance PBR, texture scale, normals, lighting, shadows, transparency and color management against legibility and performance. Default responsive orbit/pan/zoom, fit, perspective/orthographic presets, orientation, visibility, inspection/isolation, measurements and cutaways. Support units, annotations, touch/keyboard, fullscreen, compact controls and instant feedback. Normalize and clamp wheel zoom, preserve touch pinch, flush residual zoom on mode changes. For enclosed interiors model complete walls, ceiling and fixtures; cutaway is reversible visibility, not omitted geometry. Preserve camera/selection on updates. Validate inputs, regenerate dependent geometry, and verify engineering equations and units.

## 4. Build and deliver

Use [rendering and delivery](references/rendering-delivery.md) for clean HUD, runtime realism, pinned textures and scale-adaptive rendering: keep Early-Z for bounded scenes; switch tiers at 500 source meshes.
Pin import maps. Revise exact source; prefer self-contained HTML. Disclose network/server needs. Ensure startup, resize/DPR and error/WebGL feedback. Use instancing, shared resources, LOD/disposal as applicable. Separate model, geometry, rendering, interactions and verification; no placeholders, fabricated dimensions, dead controls or broken assets. Deliver verified artifact or complete source with limitations.

Enforce single-flight `requestAnimationFrame` scheduling (`inTick` + `!rafId` guard) so `controls.update()` `'change'` callbacks never fork duplicate loops, and preserve PBR quality rather than downgrading materials to mask scheduling lag.

## 5. Verify
Run the [Z-fighting auditor](scripts/zfighting_audit.py) on the exact artifact; unresolved primary Z-fighting vetoes PASS. Static evidence never replaces actual visual/runtime checks.

Follow [audit protocol](references/audit-protocol.md): check inventory, finite dimensions, transforms, connections, clearances, intersections and datum. Compare geometry with independent sources/calculations using local-axis measurements/sections, not world AABB alone. Render exact HTML; inspect viewpoints/close-ups, console, controls, mobile/resize, parameters and promised offline mode. Record values, tolerances, evidence and gaps.

PASS ≥95/100 and no critical defects or unverified essential requirements: geometry 30, completeness 20, spatial/technical 15, visual 15, interaction 10, performance 5, code 5. Incorrect critical dimensions, engineering errors, fabricated sources, incomplete essentials, unusable rendering or broken essential controls veto PASS.

## 6. Rework and composition
Fix/recheck actual candidate. Under `max` or `ultra`, share the unified 3-round remediation cap; no nested budgets. On cap/blocker, deliver verified partials with Gap Report. Delegate's 9/10 cannot override 3D's 95/100. Disclose runtime/independence gaps, verdict, opening instructions and assumptions. Embedded scenes expose mount/resize/activate/deactivate/reset/dispose, pause inactive rendering and respect shell navigation/fullscreen. Audit-only stays read-only; verify integrated candidate.

Host adapters: [Gemini Task](adapters/gemini-task.md), [Antigravity](adapters/antigravity.md), or [Codex](adapters/codex.md).



With Sim, consume verified numerical state; own geometry/camera, not a duplicate solver. With Structural, preserve member IDs and dimensions. With bim, use source-grounded RC lintel cutouts/reveals and stairwell landing notches; require `vis_after_none === 0` and BIM gates. Render consumes frozen, audited source/cameras.

Explicit `audio` adds narration, procedural SFX and synchronized export; gates unchanged.

See [evaluation scenarios](evaluations/SCENARIOS.md).
