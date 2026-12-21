# BIM architecture and manifest contract

## Single source of truth

Keep one frozen `plan_manifest.json` conforming to [plan_manifest.v1.schema.json](plan_manifest.v1.schema.json) (`schema_version: "1.0.0"`). All numeric lengths, offsets and coordinates use the declared `datum.units` consistently (`m` or `mm`); normalize them once to SI metres at the geometry boundary. Use right-handed X east, Y up, Z south (or explicit project mapping), datum/north and stable level, wall, room and opening IDs. An opening's offset runs along its host from the wall start to its near edge. Keep BIM-specific source and alignment records, scope, limitations, provenance, element ownership/transforms/materials, interface endpoints, views, and revision lineage in `extensions.bim` or a separately versioned evidence sidecar keyed to that same manifest revision and stable IDs. Do not submit the prior richer numeric-version manifest as schema v1; migrate the shared core and retain its evidence. Every mesh resolves to one manifest element; no duplicate geometry across systems. Document source conflicts and export clash primitives from the same world geometry, not from screenshots.

Run `python3 scripts/bim_static_audit.py --manifest-json <plan_manifest.json> --json --strict` from the BIM package before freezing/exporting it. Check field structure, collection-local IDs, references/level ordering, host length and opening fit/non-overlap and nondegenerate room areas. Nonzero polygon area is not a complete polygon-validity proof; independently inspect self-intersections and coordination. Manifest validation supplements rather than replaces clash, clearance, rebar and browser checks.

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

## Static viewer performance and runtime evidence

Run `python3 scripts/bim_static_audit.py --html <viewer.html> --perf-gate --json --strict` on the exact final viewer. The gate checks Early-Z configuration, PointLight construction and zero-intensity visibility, nonzero backdrop blur, pixel-ratio caps, physical material options, and animation/visibility hygiene. Typical WebGL renderer construction auto-enables the static gate; use the explicit flag in delivery evidence. Non-strict mode can report failing findings despite exit 0; use strict mode to veto delivery. Explicit `--no-perf-gate` disables checking and never certifies performance.

Default to six active point lights or fewer, a capped DPR of 1.5, and standard material for plain non-transmissive glazing. Hide zero-intensity point lights rather than merely dimming them. Keep justification and measured runtime evidence for any exception; allow-log-depth, allow-point-lights, allow-physical-mat and allow-dpr directives use the `/* bim-perf: allow-<rule> <reason> */` form on the statement or immediately preceding line. A `-file` suffix broadens scope and needs file-wide justification. No inline exception for blur or loop hygiene; a point-light-count exception cannot waive hiding zero-intensity lights.

The static count cannot prove concurrent runtime lights, especially with dynamic loops, array/indexed bindings and anonymous pushes. Measure active lights across presets/layers via browser and `__BIM_QA__` telemetry; verify visibility, DPR, frames and rendering on the exact artifact. Dirty-flag/state-hash gate `syncUI()` DOM writes, including animation-frame activity; avoid unchanged 60 Hz rewrites. Use 8-12 radial segments for small MEPF pipes/conduits/clamps and 16-24 for hero tanks/columns/arches; cap at the upper bound while preserving physical dimensions and fit. These two are protocol and runtime review requirements, not static scanner claims.
