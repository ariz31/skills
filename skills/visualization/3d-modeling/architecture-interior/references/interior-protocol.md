# Interior studio protocol

## Model and geometry

Store each room boundary, wall segment, opening and furnishing with a stable ID and explicit SI dimensions. Use Y-up and XZ plan coordinates. Validate finite positive dimensions, orthogonal or oriented footprints as appropriate, elevation and parent IDs. Maintain an editable document separate from render objects. Regenerate wall panels from wall-local opening intervals and sill/head heights. Enforce nonoverlapping openings, valid jambs and wall bounds. Rebuild only affected wall geometry and atomically refresh colliders, swing arcs, picking and dimensions. Keep floor and trim separated geometrically to avoid coplanar surfaces.

## Editing and clearances

Use pointer capture during drag and a plane intersection for plan motion. Keep a candidate pose until validity passes. Validate oriented footprints against walls, room bounds, other furniture and reserved circulation or door swings. Use a broad phase followed by oriented intersection checks. Display positive nearest-boundary distances along four plan axes from the selected footprint, accounting for rotation. Use consistent units and mark obstructed or unavailable directions. Commit valid edits atomically with undo/redo and restore the prior pose on cancel, lost capture or invalid release. Support keyboard and numeric controls alongside drag. Validate versioned JSON imports before replacing the active layout and export canonical data for round trips.

Parse prompt-to-add text into a predefined catalog item or opening with bounded dimensions and optional placement hints. Preview the candidate and its clearance conflicts. Require a valid explicit commit. Treat prompt text as data, disable arbitrary code and escape UI text.

## Click-to-edit and movable partitions

On click or keyboard selection, anchor a focusable contextual bar to the furniture or partition, with horizontal XZ drag on Y = 0, −90°/+90°/45° and slider rotation, G for grid snapping, R for rotation, arrow nudge, duplicate, delete and Undo/Redo (Ctrl/⌘+Z, Ctrl+Y or Ctrl/⌘+Shift+Z). Ignore shortcuts inside text fields and return focus when closing. Desktop and touch use the same validation. Keep preview edits separate; duplicate with a fresh ID and a collision-free placement, or reject without mutating the document.

Store movable partitions in `partitions[]` as `{id, x, z, length, thickness, height, rotationY, material, hostedOpeningIds}`: stable IDs, SI lengths, radians and Y = 0 base. The perimeter shell is fixed. Clamp or reject using the entire rotated footprint, floor-to-partition contact and intended end junctions, not the center alone. On every move, rotation, resize or delete, revalidate hosted openings in wall-local coordinates, preserving clear width, jambs and usable swing. If a valid fit is impossible, reject rather than orphan or silently delete an opening. Commit geometry, opening transforms, collision/swing footprints, picking, dimensions and all four clearance rays atomically; Undo/Redo and versioned import must restore the same relationships.

## Cabinetry and room intent

- Base/island: 0.85–0.90 m finished counter height, nominal 0.60 m depth and a 0.10 m toe-kick plinth recessed behind the fronts. Use separate doors/drawers with 2–4 mm reveals and visible pulls, a 25–40 mm countertop, 20–30 mm overhang and a backsplash where against a wall.
- Upper modules: 0.32–0.38 m deep and undersides 0.45–0.55 m above the counter; align joints with base modules where function permits. Tall/pantry: 2.10–2.40 m, coordinated with ceiling and nearby openings.
- Check primary aisles ≥0.90 m and secondary aisles ≥0.75 m as design defaults, not accessibility or code certification. Include handle projections and appliance/cabinet door and drawer sweeps. Flag tighter existing conditions explicitly; do not silently shrink furniture or claim compliance. Keep seating oriented to usable surfaces and fixed fixtures to their actual access side.

## Display variations

Inherit the canonical 3d default clean viewport shell (3d rendering-delivery.md, Default viewport shell): single-line title, icon-only controls drawer toggle, no permanent telemetry or mouse-hint footer. Keep the contextual edit bar visible only on selection; put Labels and Clean controls inside the drawer and retain accessible exit from Clean mode.

Ship a labelled working view, a Labels toggle that hides room/fixture tags and dimension text, and Clean/Presentation mode that hides grid, guides, labels, dimensions and nonessential HUD while retaining an accessible way to exit. Restore prior Labels and working settings on exit. Layout presets load a validated candidate; light and cutaway presets change only rendering. Presentation toggles never alter model geometry, delete label data or affect JSON export.

## Final fixture geometry and spatial order audit

On the exact deliverable, record reproducible evidence per layout variation for every fixture, cabinet, partition and furniture item. Check finite geometry and transforms; exact Y = 0 or specified mount contact within disclosed tolerance; functional orientation and logical wall/zone order; usable opening and appliance swings; zero unintended overlaps and zero unresolved coplanar Z-fighting pairs. Evaluate canonical geometry even when hidden by cutaways, clean view or batching. Inspect cabinet reveals, grounding and narrow aisles in plan and close-up. Record variant, item IDs, evidence, tolerances and defects; recheck any changed geometry. Any unresolved fixture or ordering defect, blocked swing, or missing essential evidence vetoes the 95/100 gate.

## Rendering

At far/near <= 10000 and span <= 100 m set logarithmicDepthBuffer false. Verify alternative depth settings outside this envelope. Freeze shadow maps after boot and invalidate on lights, edits and cutaways. Disable invisible lights and avoid foliage raycasts, redundant HUD updates and hidden or idle rendering.

Count source meshes before batching. Below 500 use 512×512 canvases, default DPR up to 1.5, six or fewer active point lights, full-rate ambient motion and physical materials for real transmission/clearcoat/sheen. Allow compact-scene ceilings of DPR 2 or eight point lights only with measured justification; composed BIM viewers record the relevant scoped static-gate exceptions. At 500 or more cap DPR at 1.5, proportionally scale canvas drawing to 256×256, allow at most six fill lights and at most one per storey, simplify glass, use unlit ghosts and exclude animated vertices from shadow casting. Throttle decorative animation and omit blur over WebGL. Batch only compatible static meshes sharing visibility, material, discipline, shadow, render-order, vertex attribute and inspect keys. Preserve asset IDs and all independent toggles, edit targets and selection. Dispose unshared retired GPU resources. Audit both sides of the threshold, geometry, material clarity and picking after edits.

## Orientation and parent-wall cutaway

Default Y-up, +Z front, XZ plan; declare any source-specific conversion once. Generate hinges, door leaves, swing sectors and collision footprints from the same wall-local transform, including mirrored or rotated openings. Verify identical swing geometry in plan and 3D. Associate wall-mounted fixtures with stable parent wall IDs; cutaway hides the wall and its attached objects together without changing the canonical model. Detached furniture stays visible. Default Labels on and Clean off; restore both on exit. Preserve fixed services/geometry and model IDs when editing an existing studio; never reconstruct the source from a summary.


## BIM-composed interiors and audited render handoff

Use the shared plan_manifest and SI stable host/opening/lintel/member/MEPF IDs. For every hosted door/window under a sourced RC masonry lintel, derive actual wall-local panel cuts from the verified lintel head, soffit, depth and jamb-bearing limits; retain a separate structural lintel envelope and source-grounded reveals. Preserve exact clear opening, frame, swing and bearing dimensions. Do not overlap wall solids with lintels or invent steel design/bearing requirements; missing authoritative details remain provisional, and editable partition changes must not move fixed structural envelopes. Reject a proposed opening/partition edit when verified host/lintel fit, support or required inter-discipline clearances cannot be retained. Commit wall geometry, opening transforms, source IDs, colliders, swing and clearance rays atomically; undo/redo and round-trip preserve the same relationship. Re-run affected BIM checks on committed revision.

Where the studio borders a stairwell, retain the exact physical slab aperture and landing notch and exclude it from furniture placement and routes. Verify headroom, unobstructed landings, actual opening/frame and physical interfaces rather than preview visibility. Use explicit owning groups for all BIM meshes; independent Labels/Clean/cutaway presentation preserves model IDs and canonical document. A real effective visibility traversal after all BIM layers are disabled must establish `vis_after_none === 0`, including descendants, attached hardware and instanced meshes; restore prior visibility before fixture audits. Measure actual clashes, clearances and applicable rebar continuity; BIM and the separate interior 95/100 fixture/spatial gate both remain binding.

For requested downstream render, freeze the exact audited HTML, model document, camera poses and nominal geometry. Capture read-only; no silhouette, opening, lintel or furniture redesign in Render. Any edit after freeze invalidates geometry-dependent capture evidence until the relevant gates pass on the new revision.

## Independent companion HTML and shared source of truth (SSOT)

Use one canonical frozen `plan_manifest.json` conforming to [plan_manifest.v1.schema.json](plan_manifest.v1.schema.json), or compile an equivalent legacy SPEC through a validated v1 manifest before generating companions. Use the declared `m` or `mm` consistently, converting once to SI metres at the geometry boundary. Retain Y-up datum/north, level IDs and elevations, stable grids/columns, wall centerlines and dimensions, room polygons and hosted opening dimensions. Express each opening offset from the wall start toward its near edge. Preserve notch IDs, opening swings, verified lintel bounds, `walkableZones`, `interiorZones`, penetrations and site evidence through discipline-namespaced extensions or an exact-revision evidence sidecar, not unknown core fields. Validate structure plus geometry and references before freezing; where BIM tooling is available run `bim_static_audit.py --manifest-json <plan_manifest.json> --json --strict` from the BIM package. Shared builders read only this source; never recreate dimensions independently.

Never place nonzero CSS or JS-assigned `backdrop-filter` blur over the live WebGL canvas. Use solid HUD surfaces and keep existing interaction, accessibility and independent QA gates.

Compile an independent standalone HTML per requested skill (walkthrough, interior, BIM or future companions), embedding the same shared revision and nominal geometry with mode-specific builders and UI. Honor offline requirements independently; no sibling HTML or live manifest fetch required to run a compiled viewer. Keep native controls and existing gates; no combined monolithic viewer. When a shared edit is committed, validate and freeze one new manifest revision, rebuild every companion deterministically, compare stable IDs, nominal world coordinates, wall/opening/lintel/column/level dimensions and revision identity at millimeter precision, and rerun affected gates. Reject incomplete or mixed-revision sets; do not certify stale companions. Presentation and viewer-local edits do not silently mutate shared geometry. Preserve last valid revision on failed rebuild.

The interior studio retains drag/snap, prompts, contextual actions, four-direction clearances, Undo/Redo and JSON round-trips. Keep viewer-local layout edits independent; to promote a shared wall, opening or partition edit, commit through the canonical manifest, validate host/lintel/structural envelopes and rebuild companions atomically. Preserve the last valid layout and shared revision if rejected.
