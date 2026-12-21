---
name: architecture-interior
description: "Editable 3D interiors with furniture and live clearances."
---

# Architecture Interior

Create a single-file interactive Three.js studio for editing furnished interior layouts. Use @architecture-interior, /architecture-interior or $architecture-interior, or clear intent to edit a 3D interior floorplan. Choose architecture-walkthrough for first-person circulation, 3d for general modeling, cad for CAD deliverables, and 2d for static schematics. Compose them on request. Use delegate or max for independent review when authorized, and animate or audio for optional narrated demonstrations.

## Define the layout

Resolve room dimensions, wall thickness, ceiling height, openings, fixed services, furniture needs, units and output. Record assumptions and preserve supplied dimensions. Set a metric datum, stable IDs, plan coordinates and one canonical model for 3D rendering, plan overlays, editing, collision and measurements.

## Build the studio

Follow [interior protocol](references/interior-protocol.md). Provide an orbit view, top view, accessible object selection, numeric edits and touch/pointer drag. Show live four-direction clearances against walls and neighboring footprints. Place functional furniture at realistic dimensions, with snapping, rotation and collision feedback. Keep openings, door swing and required routes free where dimensions permit. Reject illegal commits and preserve the last valid layout.

Click furniture or a movable partition to open a contextual action bar: drag, nudge, snap, duplicate, delete, rotate by −90°/+90°/45° or slider, and Undo/Redo. Keep drag grounded on Y = 0; preserve a valid mounting elevation where applicable. Allow partitions to move, rotate and resize within the room, updating hosted openings, colliders and clearances in the same transaction.

Model cabinetry as distinct base, upper and tall modules. Include recessed toe kicks, door and drawer reveals, pulls, countertop overhangs and backsplash. Use the protocol’s planning dimensions and verify aisle clearances. Bind fixtures to their actual host walls in cutaway views; use +Z front and consistent wall-local door swing transforms. Provide independent Labels and Clean presentation controls plus layout, light and cutaway variations; display changes must not mutate the model.

Expose parametric doors and windows with reversible wall rebuilding. Keep roof/ceiling and near-wall cutaways reversible. Provide prompt-to-add controls for supported furniture and opening types using a bounded parser, a ghost preview and explicit placement. Keep unsupported requests visible and never silently add or discard objects.

## Deliver and verify

Deliver one interactive HTML file with embedded model data and stated Three.js dependency. Honor any offline requirement. Apply scale-adaptive rendering and the depth and z-fighting rules in the interior protocol. Keep selections and editable objects independent of static batches.

Verify geometry, dimensions, clearances, invalid move recovery, opening updates, prompt previews, save/load round trips, desktop/mobile input and both rendering tiers. Score geometry 30, editing 30, visual clarity 15, performance 15 and evidence 10. Require 95/100 and zero unresolved collisions, bad openings, persistent z-fighting or lost edits. Run the protocol’s mandatory final fixture audit across every bundled variation. Nonfinite geometry, incorrect floor or mount grounding, reversed or out-of-order fixtures, invalid partition geometry, overlaps, blocked door swings and unresolved coplanar overlap veto PASS. Report missing essential browser evidence as provisional and disclose self-review when independent audit is unavailable.

Compose bim for discipline coordination when requested: host door/window heads under source-verified jamb-bearing RC lintels using actual wall cutouts/reveals; update related geometry, clearance and collisions atomically. Preserve slab/landing stairwell notches and fixed structural/MEPF envelopes. Require BIM rebar/clash/clearance/runtime checks including `vis_after_none === 0` without weakening interior fixture audit. Compose render only for geometry-locked downstream captures from a frozen audited viewer/camera; preserve all gates. For composed architecture/BIM skills on one building, deliver independent standalone HTML per skill compiled from a shared frozen plan_manifest.json/SPEC and modular geometry builder; propagate committed shared edits by deterministic rebuild of all companions, retaining each native editing/navigation UX and independent quality gate. Validate shared plan revisions against [plan_manifest.v1.schema.json](references/plan_manifest.v1.schema.json) before freezing or recompiling them.

- [Gemini Task adapter](adapters/gemini-task.md)
- [Codex adapter](adapters/codex.md)
- [Antigravity adapter](adapters/antigravity.md)
- [Evaluation scenarios](evaluations/SCENARIOS.md)
