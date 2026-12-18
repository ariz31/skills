# Scene and UI protocol

## Canonical scene

Define SPEC in SI meters, right-handed Y-up with EL 0.000 m or documented datum. Record bounds, walkableZones (stable ID, footprint, elevation or slope evaluator, allowed level band), walkBounds and walkMinY/walkMaxY. Derive ground sampling, collision, Pegman and camera defaults from this source; distinguish roofs, pools, voids, non-walkable furniture and cliffs. For multiple floors use a selected/connected level and deterministic transitions; elevation alone never grants walkability. Use canonical nominal dimensions for measurements and any requested interchange. Register inspectable elements with IDs, source, material, dimensions and provenance. Escape text via DOM textContent.

Build modular buildArchitecture(THREE, SPEC, registerInspectable) and buildLandscape(THREE, SPEC, registerInspectable); use accurate extrusions/profiles/openings, material scale and procedurally generated PBR textures as appropriate. Provide day/dusk/night lighting with physically plausible shadows, animated water/fire/fixtures only when requested/relevant. For organic vegetation use tapered Catmull-Rom lofted trunks and branches, RGBA foliage/bark textures, instanced leaf clusters, varied seeded shapes and breeze; do not substitute identical primitive spheres/cones for realistic mature trees. Dispose resources on rebuild and avoid unbounded per-frame allocation.

Apply canonical 3d universal geometry/depth/audit protocols, not a conflicting duplicate rule. Use physical reveals or split solids first; render-only recesses and polygonOffset must preserve nominal geometry. Derive near/far from extents and use logarithmic depth according to 3d; inspect wall/coping, deck/terrain, thin overlays, windows and foliage at grazing angles. Run 3d Z-fighting auditor with actual scene evidence.

## Shell

Full-bleed responsive 3D viewport, no fixed top header or redundant viewport badge. Single-line non-interactive uppercase short title. Top-right icon-only walkthrough toggle (accessible name, keyboard activation) and Options button. Bottom-center compact camera presets (1-6 where useful). Movable floating bottom sidebar with Controls drag handle, double-click reset, lighting, perspective/orthographic, measure, animation pause, reset, fullscreen, keys, layers and inspector as relevant. Clamp panel to viewport and avoid occluding touch joystick; no hidden controls with intercepted input. Prevent gestures starting on UI from driving camera. Honor reduced motion and focus.

Required IDs: floating-overlay, floating-title (single .ft-main), btn-walkthrough, btn-sidebar, pane-3d, canvas-3d-wrap, walk-joystick (direct body child), walk-joy-knob, cam-presets-bar, sidebar. Joystick fixed, pointer-events:none, initially hidden. One renderer and camera owner; handle resize, context loss and error banner. Unified input, no manual mouse/touch switch. CAD pane/DXF payload/export controls absent by default; only add if explicitly requested, with cad owning output parity.

Pin one compatible Three.js core/addon version (0.160.0 is a baseline example, not a requirement to downgrade). Use verified same-version CDN fallback (jsDelivr to unpkg) if network is permitted; ensure module dependency resolution is consistent, avoid mixing CDN instances. Offline requires actual vendoring/embedding and offline verification, not a CDN fallback. Report failures visibly, never leave blank viewport.

## Complete Enclosed Interiors & Auto-Cutaway

Inherit canonical 3d rendering-delivery enclosure rule. Interior geometry includes every perimeter wall, ceiling (coved/finished when intended), visible MEP/lighting, entry door/hardware, media wall and relevant sanitary/furniture fixtures. Source or label illustrative detail. Keep ceiling and selected fourth/cutaway wall in independent groups; setShellVisibility(showCeiling,showCutawayWall) changes visibility only, never nominal geometry or collision model. Enter Walkthrough or interior presets 2–6: restore ceiling and cutaway wall. Preset 1 Cutaway/Iso: hide these groups and provide clear Pegman view. Explicit walkableTargets are floor surfaces only, filtered by level, SPEC footprint and upward normal; roof/ceiling and cutaway wall excluded. Verify 360° views, enclosure/cutaway transitions, no invisible collision leaks and correct floor placement. For nonrectangular interiors apply the same full-boundary rule.

## Scale-adaptive performance and GPU hygiene

Apply the required 3d skill’s rendering-delivery reference. Count meshes before batching and keep separate pick lists for walkable treads, floors and ramps. In large scenes retain stable inspect IDs across batches, cap active fills and use unlit discipline ghosts. Freeze shadows and invalidate them on committed scene changes. Prewarm changed material variants outside navigation, avoid per-frame material allocation, and dispose retired GPU resources after edits.

Expose a single `chooseWalkthroughPerformance({meshCount, near, far, span})` function in the trusted controller script. Renderer setup must call it directly and use its returned `{tier, logarithmicDepthBuffer, dprCap, textureSize}`. Tier values are "compact" and "large". For this viewer enable logarithmic depth outside the Early-Z envelope only after checking clipping and shader support. The Node verifier checks the boundary policy. Browser evidence must confirm actual renderer settings, shadow invalidation and retained interactivity.


## BIM architectural coordination

In composed viewers use the shared plan_manifest, canonical SI dimensions and stable structural/architectural/MEPF IDs. Build actual wall-local masonry segments around RC lintel head cutouts; preserve source-grounded jamb bearing, lintel soffit and reveal, opening clearance, and non-overlapping geometry. For stairwells remove the exact verified slab/landing notch footprint instead of layering a staircase through a solid floor. Align physical treads, landings, supports and rail clearances to their connected levels. Validate headroom and movement/collision geometry against physical openings and the structural/MEPF envelopes; a visual X-ray or cutaway never changes nominal model, walkable zones or collision.

Use BIM's canonical discipline ownership and X-ray controls as one integrated shell. All-layer-off must satisfy actual effective mesh visibility `vis_after_none === 0`, with normal state restored after testing; include children, fasteners and instanced rebar. BIM owns coordination, rebar, clash/clearance and runtime evidence, while walkthrough retains original M1–M7, PERF and 3D domain gates. Render may capture only the frozen audited viewer and camera presets; preserve nominal model and read-only exact HTML.
