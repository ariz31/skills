# Interior studio protocol

## Model and geometry

Store each room boundary, wall segment, opening and furnishing with a stable ID and explicit SI dimensions. Use Y-up and XZ plan coordinates. Validate finite positive dimensions, orthogonal or oriented footprints as appropriate, elevation and parent IDs. Maintain an editable document separate from render objects. Regenerate wall panels from wall-local opening intervals and sill/head heights. Enforce nonoverlapping openings, valid jambs and wall bounds. Rebuild only affected wall geometry and atomically refresh colliders, swing arcs, picking and dimensions. Keep floor and trim separated geometrically to avoid coplanar surfaces.

## Editing and clearances

Use pointer capture during drag and a plane intersection for plan motion. Keep a candidate pose until validity passes. Validate oriented footprints against walls, room bounds, other furniture and reserved circulation or door swings. Use a broad phase followed by oriented intersection checks. Display positive nearest-boundary distances along four plan axes from the selected footprint, accounting for rotation. Use consistent units and mark obstructed or unavailable directions. Commit valid edits atomically with undo/redo and restore the prior pose on cancel, lost capture or invalid release. Support keyboard and numeric controls alongside drag. Validate versioned JSON imports before replacing the active layout and export canonical data for round trips.

Parse prompt-to-add text into a predefined catalog item or opening with bounded dimensions and optional placement hints. Preview the candidate and its clearance conflicts. Require a valid explicit commit. Treat prompt text as data, disable arbitrary code and escape UI text.

## Rendering

At far/near <= 10000 and span <= 100 m set logarithmicDepthBuffer false. Verify alternative depth settings outside this envelope. Freeze shadow maps after boot and invalidate on lights, edits and cutaways. Disable invisible lights and avoid foliage raycasts, redundant HUD updates and hidden or idle rendering.

Count source meshes before batching. Below 500 use 512×512 canvases, DPR up to 2, at most eight active point lights, full-rate ambient motion and physical materials for true transmission/clearcoat. At 500 or more cap DPR at 1.5, proportionally scale canvas drawing to 256×256, allow at most six fill lights and at most one per storey, simplify glass, use unlit ghosts and exclude animated vertices from shadow casting. Throttle decorative animation and omit blur over WebGL. Batch only compatible static meshes sharing visibility, material, discipline, shadow, render-order, vertex attribute and inspect keys. Preserve asset IDs and all independent toggles, edit targets and selection. Dispose unshared retired GPU resources. Audit both sides of the threshold, geometry, material clarity and picking after edits.
