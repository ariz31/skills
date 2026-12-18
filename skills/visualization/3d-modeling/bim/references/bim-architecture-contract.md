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

Inherit the canonical 3d default clean viewport shell (3d rendering-delivery.md, Default viewport shell). Keep the 12 layer radios, seven X-ray modes, rebar subfilter and optional QA/rebar/clash metrics in the collapsed controls drawer; expose numerical QA through `window.__BIM_QA__` unchanged. Never show element, rebar, clash, draw-call, triangle or FPS counters as permanent on-canvas badges or bottom telemetry; no desktop mouse-hint footer. Keep essential model annotations and actionable errors accessible. The drawer toggle is icon-only (sliders or stacked layers); preserve all required DOM and runtime hooks.

Build one renderer, one camera/controller, one frame scheduler; restore GPU resources on reset and dispose geometries/materials on teardown. Provide an operable default and fit-to-view; cap mobile pixel ratio, apply LOD, and avoid expensive per-instance labels. Use anchored, keyboard-accessible native controls.

Mark the layer selection inputs as 12 distinct `data-bim-layer` values: site, envelope, interiors, openings, foundations, frame, slabs, rebar, mechanical, electrical, plumbing, fire. Use same-name radio inputs for exclusive visibility and provide a distinct reset/default control outside that set. Expose `id="rebar-subfilter"`; disable it when rebar is not applicable. Mark seven mode controls `data-bim-xray="1"` through `"7"` for architecture, structural, rebar, mechanical, electrical, plumbing and fire. Each keeps the active system in full fidelity and ghosts context through reversible material state. Bind Alt+1–Alt+7 with explicit digit mapping, a modifier guard (`altKey`), and exclusions for text entry and reserved modifiers. Restore exact prior opacity, depth-write and material references on exit. Do not mutate a shared material to ghost individual instances. Support reduced motion and provide a non-WASD navigation alternative.

Inventory at most eight normal-pass rebar batches for straight and bent segment families, coloring via instance color rather than per-bar materials. Record explicit per-pass overhead for shadows/picking separately; use renderer-call deltas in a fixed equivalent frame and inspect mobile frame time. Batch by geometry/material, not storey. Attributes or a separate index map retain instance→bar→host provenance.

Bundle local resources where possible; if approved, external script/import-map endpoints must be immutable-version HTTPS URLs on jsDelivr or unpkg. Static inspection is not a sandbox or a supply-chain certification. Only run a trusted viewer and inspect actual dependencies and network traffic.


## Physical interface handoffs

Model RC masonry lintels as distinct structural members with verified jamb bearing, opening head/reveal and a real cutout in hosted wall geometry; no coplanar duplicates or decorative beam overlapping an opening. Stairwell landing notches are physical voids with continuous landing, headroom and slab/beam interface IDs, not a visibility trick. Preserve verified geometry from structural_model.v1.json verbatim and flag any absent reinforcement or envelope rather than infer it. MEPF opt-in drafts publish only their discipline-owned load slice plus world-space centerlines/envelopes, hanger/saddle-clamp offsets to beam soffit, sleeve IDs cross-linked to penetrations, service/maintenance access and separation minima. Use separate manifest interface evidence when the unchanged load schema does not define a geometry field; never inject unknown properties into the strict schema. No permit certification.

Both rebar and clash inputs come from the same plan manifest and measured world transforms. Export unique stable host/bar/segment/primitive IDs, map every instance to a host; any omitted family, clearance pair or unresolved assumptions prevent full PASS. The geometry-only audit never proves code compliance.

## Runtime QA hook and freeze

Expose `window.__BIM_QA__` with async or synchronous `setView(key)`, `getMetrics()` and `setLayer("none")` (or `setLayers([])`). getMetrics returns nonnegative integer `draw_calls`, `triangles` and `visible_meshes` from the actual rendered scene, never constants; optional fallback is actual `window.__BIM_RENDERER__.info.render` and `window.__BIM_SCENE__.traverseVisible`. Use five camera presets: exterior_hero, roof_tank, mepf_risers_brackets, structural_rebar_xray, rear_lintels_openings. Presets must show their intended system; capture after rendering settles. In every active view count real visible meshes and nonzero draws, <=850 draw calls; clear ALL layers and verify `vis_after_none === 0` with inherited visibility, including rebar/fixtures/clones. Restore defaults for interactive use. Never hide actual clash geometry to obtain PASS.

Freeze exact audited HTML, dependency versions, geometry manifest and QA evidence hashes before handing to render; downstream capture preserves the source read-only and uses only audited camera/visibility presets. Editing interior openings/structure after freeze invalidates relevant clash/rebar/runtime/render proofs; re-audit before another freeze. Walkthrough and 3d composition retain independent circulation and z-fighting gates.
