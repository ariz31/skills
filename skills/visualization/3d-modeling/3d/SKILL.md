---
name: 3d
description: Source-grounded interactive Three.js models, single HTML, with a 95/100 gate.
---

# 3D

Create source-grounded parametric Three.js models, default interactive HTML. Activate for @3d, /3d, legacy threejs-modeling aliases or genuine 3D/CAD/WebGL/BIM/terrain/digital twin/cutaway/exploded model creation, refinement, repair, verification or conversion. Ask for missing subject; never invent unsolicited models for informational/image-only/incidental requests. Honor requested format.

## 1. Define contract
Identify audience, scope, detail, sources, dimensions, units, interactions and delivery. Prefer approved drawings/measurements, authoritative survey/GIS/manufacturer sources, then attributed secondary sources; disclose conflicts/uncertainty. Distinguish conceptual from measured reconstruction/design. Retain source-linked IDs, values, units, datum, provenance and tolerance. Never invent dimensions, coordinates, concealed details or compliance. Default SI (1 unit = 1 m), right-handed Y-up, explicit origin/orientation/datum, local metric coordinates and georeferencing transforms.

## 2. Geometry
Universal Z-fighting prevention is mandatory for every 3D domain: resolve positive-area coplanar opaque overlap by physical reveal, segmentation or rendered micro-recess, preserving exact nominal dimensions. Follow the geometry and rendering protocols; use the auditor before delivery.

Use semantic assembly hierarchy and inventory. Canonical parameters drive placements, rotations, profiles, openings, connections, clearances and elevations. Use accurate primitives, extrusions, sweeps, curves, meshes or validated assets; label box abstractions. Model visible/hidden components and interfaces without invented reinforcement/services. Measure original geometry, not reversible exploded/cutaway presentation. Preserve stable IDs, names, dimensions, provenance, materials and layers. Load [geometry protocol](references/geometry-protocol.md) for detailed requirements.

## 3. Visual fidelity and interaction
Use the [clean viewport shell](references/rendering-delivery.md#default-viewport-shell-clean-hud): icon-only controls; no permanent debug, status or mouse-hint HUD.

Apply linked realism, grounding, close-up, orthographic and idle-render rules; use appropriate PBR, texture scale, normals, lights, shadows, transparency and color management. Balance technical legibility, detail and performance. Default responsive orbit/pan/zoom, fit, perspective/orthographic presets, orientation, visibility, inspection/isolation, measurements and cutaways as applicable. Support units, annotations, touch/keyboard, fullscreen, compact controls and instant feedback. Normalize and clamp wheel zoom, preserve touch pinch, flush residual zoom on mode changes. For enclosed interiors model complete walls, ceiling and fixtures; cutaway is reversible visibility, not omitted geometry. Preserve camera/selection on updates. Validate inputs and regenerate dependent geometry consistently; engineering calculations require verified equations and units.

## 4. Build and deliver

Apply [scale-adaptive rendering](references/rendering-delivery.md): keep Early-Z for bounded scenes and switch tiers at 500 source meshes.
Follow [rendering and delivery](references/rendering-delivery.md). Pin import maps; revise exact source. Prefer self-contained single HTML, compatible dependencies and explicit network/server needs. Robust startup, resize/DPR, error/WebGL feedback; never blank silently. Use instancing, shared resources, LOD/disposal as applicable. Separate model, geometry, rendering, interactions and verification; no placeholders, fabricated dimensions, dead controls or broken assets. Deliver verified artifact or complete source with limitations.

Enforce single-flight `requestAnimationFrame` scheduling (`inTick` + `!rafId` guard) so `controls.update()` `'change'` callbacks never fork duplicate loops, and preserve PBR quality rather than downgrading materials to mask scheduling lag.

## 5. Verify
Run the [Z-fighting auditor](scripts/zfighting_audit.py) on the exact artifact; unresolved primary Z-fighting vetoes PASS. Static evidence never replaces actual visual/runtime checks.

Load [audit protocol](references/audit-protocol.md). Check inventory, finite dimensions, geometry, transforms, connections, clearances, intersections, datum; compare actual geometry against independent sources/calculations via local-axis measurements/sections, not world AABB alone. With browser render exact HTML; inspect viewpoints/close-ups, console, controls, mobile/resize, parameters and promised offline mode. Record expected/observed values, tolerances, evidence and gaps.

PASS ≥95/100 and no critical defects or unverified essential requirements: geometry 30, completeness 20, spatial/technical 15, visual 15, interaction 10, performance 5, code 5. Incorrect critical dimensions, engineering errors, fabricated sources, incomplete essentials, unusable rendering or broken essential controls veto PASS.

## 6. Rework and composition
Fix/recheck actual candidate. Under `max`, share the unified 3-round remediation cap; no nested budgets. At exhaustion/blocker deliver verified partial results with Gap Report. Delegate’s 9/10 cannot override 3D’s 95/100. Use [Gemini Task adapter](adapters/gemini-task.md) when available. Disclose runtime/independence gaps, verdict, opening instructions and assumptions. Embedded scene supplies mount/resize/activate/deactivate/reset/dispose, pauses inactive rendering and respects shell navigation/fullscreen. Audit-only stays read-only; verify integrated candidate.


- [Antigravity adapter](adapters/antigravity.md)
- [Codex adapter](adapters/codex.md)

With Sim, consume verified numerical state; own geometry/camera, not a duplicate solver. With Structural, preserve member IDs and dimensions. With bim, use source-grounded RC lintel cutouts/reveals and stairwell landing notches; require `vis_after_none === 0` and BIM gates. Render consumes only frozen, audited source/cameras.

When explicitly selected, `audio` adds natural narration, procedural SFX and synchronized export without changing this skill's domain or verification gates.

See [evaluation scenarios](evaluations/SCENARIOS.md).

See [runtime realism hardening](references/rendering-delivery.md) for software rendering and pinned textures.
