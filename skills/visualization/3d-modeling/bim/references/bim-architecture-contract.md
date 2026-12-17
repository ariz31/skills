# BIM architecture and manifest contract

## Single source of truth

Keep a versioned `plan_manifest.json` with `schema_version: 1`, project units in metres, right-handed X east, Y up, Z south (or explicit project mapping), source and alignment records, scope and limitations. Include keyed `levels` with elevations, `elements` with unique ID, owner, level, layer, dimensions, transform, material and provenance, `interfaces` with both endpoint IDs and purpose, `views` with position, target, lens and mode, and `revision` with parent digest and changed IDs. Every mesh resolves to one manifest element; no duplicated geometry across systems. Retain real units to avoid unit-scaled clearance misses. Record source conflict resolution explicitly. Export world-space clash primitives from these same geometry inputs, never guess them from screenshots.

| Owner | Physical scope | Interface evidence |
| --- | --- | --- |
| Architecture | envelope, openings, stairs, finishes | opening ID, level, rough/finished dimensions and exit route |
| Structural | slabs, beams, columns and foundations | surveyed/design axis, extents and opening approval |
| Rebar | family, cover, spacing, hooks and segments | host ID, diameter, effective length and instance mapping |
| Mechanical | ducts, equipment, access envelopes | connectors, orientation, fittings and service space |
| Electrical | trays, conduits, fixtures | circuit/route ID, offsets and bend radii |
| Plumbing | supply, drainage, fixtures | centerline, invert, slope and access/cleanout |
| Fire protection | mains, branches, heads | route, ceiling relationship and approvals |

For retaining walls, replace floor levels with stations/datum and use stem, base and soil/backfill groups, keeping structural/rebar/drainage interfaces explicit. For other civil assets adapt the domain objects, not the metric and ownership rules. Expose unused systems as out-of-scope, not phantom equipment.

## Viewer and audit hooks

Build one renderer, one camera/controller, one frame scheduler; restore GPU resources on reset and dispose geometries/materials on teardown. Provide an operable default and fit-to-view; cap mobile pixel ratio, apply LOD, and avoid expensive per-instance labels. Use anchored, keyboard-accessible native controls.

Mark the layer selection inputs as 12 distinct `data-bim-layer` values: site, envelope, interiors, openings, foundations, frame, slabs, rebar, mechanical, electrical, plumbing, fire. Use same-name radio inputs for exclusive visibility and provide a distinct reset/default control outside that set. Expose `id="rebar-subfilter"`; disable it when rebar is not applicable. Mark seven mode controls `data-bim-xray="1"` through `"7"` for architecture, structural, rebar, mechanical, electrical, plumbing and fire. Each keeps the active system in full fidelity and ghosts context through reversible material state. Bind Alt+1–Alt+7 with explicit digit mapping, a modifier guard (`altKey`), and exclusions for text entry and reserved modifiers. Restore exact prior opacity, depth-write and material references on exit. Do not mutate a shared material to ghost individual instances. Support reduced motion and provide a non-WASD navigation alternative.

Inventory at most eight normal-pass rebar batches for straight and bent segment families, coloring via instance color rather than per-bar materials. Record explicit per-pass overhead for shadows/picking separately; use renderer-call deltas in a fixed equivalent frame and inspect mobile frame time. Batch by geometry/material, not storey. Attributes or a separate index map retain instance→bar→host provenance.

Bundle local resources where possible; if approved, external script/import-map endpoints must be immutable-version HTTPS URLs on jsDelivr or unpkg. Static inspection is not a sandbox or a supply-chain certification. Only run a trusted viewer and inspect actual dependencies and network traffic.
