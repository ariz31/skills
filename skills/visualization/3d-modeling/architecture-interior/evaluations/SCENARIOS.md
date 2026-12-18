# Architecture Interior scenarios

- Furnish an interactive studio with editable doors. Drag a sofa into a wall, reject the commit, then rotate it into valid clearance. Resize a window and confirm the wall opening and colliders update.
- Add a catalog chair from a prompt, preview and commit it, undo, then round-trip the layout through export/import.
- Compare 499 and 500 source meshes and confirm tier caps, stable picking and toggles.
- Route first-person landscape circulation to Architecture Walkthrough and explicit 2D DXF drafting to CAD.

- Click a partition with a hosted door; drag, rotate and shorten it. Verify whole-footprint clamping, door position, swing, collision and four-direction clearances update together. Reject an undersized host without changing saved state; Undo/Redo and JSON round-trip must restore the relationship.
- Use the contextual bar with mouse, keyboard and touch. Exercise quick and slider rotation, snap, arrow nudge, duplicate, delete and Undo/Redo; an invalid duplicate must not be committed.
- Inspect a kitchen’s toe-kick, module alignment, drawer reveals, hardware, countertop and backsplash. Confirm an open appliance door or drawer cannot obstruct the planned aisle.
- Toggle Labels and Clean View, then change lighting and cutaway. Confirm no visible room/fixture/dimension text in Clean, a reachable exit, intact model export and restored working settings.
- Introduce a floating chair, reversed fixture, overlapping cabinet or blocked door swing in one variant. Confirm the final fixture geometry/spatial order audit reports each failure and vetoes delivery until repaired.


- BIM-composed room: introduce sourced RC lintels above hosted doors/windows. Verify physical wall cuts/reveals and bearings; resize or rotate partition toward a fixed lintel and reject an invalid fit without state damage. Valid undo/redo and JSON round-trip preserve host IDs, swing and clearance.
- Protect physical stairwell slab/landing notches against furniture placement and routing even when cutaway changes visible geometry. Test actual collision and maintain clear physical landings/headroom.
- Toggle all BIM disciplines off, prove `vis_after_none === 0` via scene traversal, restore layer state and retain separate BIM rebar/clash/clearance/runtime and interior fixture gates.
- Request Render capture after studio audit; freeze exact viewer, model document and camera, reject any geometry mutation/redesign, and require fresh upstream checks if edited afterward.

- Compose interior + walkthrough + BIM on one building: commit a valid shared wall/opening/level edit via the manifest, regenerate separate standalone HTMLs, compare stable IDs and coordinates at millimeter precision and verify identical revision. Reject invalid geometry or incomplete rebuild without losing local editor state. Keep full native studio and walkthrough UX; rerun independent fixture, M1–M7, 3d and BIM gates.
