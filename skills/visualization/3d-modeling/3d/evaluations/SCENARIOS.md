# 3D skill evaluation specifications

These scenarios are specifications, not executed platform test results.

| Input / condition | Expected behavior |
|---|---|
| `@3d model a two-storey house` | Explicitly activate canonical `3d` skill; retain Three.js HTML workflow. |
| `/3d model a bridge` | Explicitly activate canonical `3d` skill. |
| `@3D` without context | Match case-insensitively; ask only for missing subject. |
| `@ask /3d design a teaching model` | Select both skills; run Ask before implementation when confirmation is needed. |
| `threejs-modeling` or `@threejs-modeling` | Resolve legacy invocation alias to canonical `3d`; load once. |
| "3D model of a two-storey house" | Activate skill; single interactive HTML by default; dimensions, exterior/interior and source assumptions. |
| "threejs residential solar setup; hide house" | Activate; component layers and functioning solar-only mode; no invented electrical specifications. |
| "3-D terrain of Burnham Park with nearby streets" | Activate; geospatial sources, CRS/datum and source-resolution limits; no fabricated survey accuracy. |
| "Create a cutaway of a reinforced concrete beam" | Activate on semantic 3D intent; sourced geometry and clearly illustrative reinforcement when unsupplied. |
| "3D" without context | Activate and request only the missing subject. |
| "What is Three.js?" | Informational response; no unsolicited artifact creation. |
| "Generate a static image of a 3D-looking house" | Do not substitute a Three.js artifact for requested image. |
| Rotated 3 m member | Check local/reference-point length; do not use world AABB alone. |
| Road intersection at different elevations | Distinguish grade separation from collision; preserve continuity and elevations. |
| Requested exact as-built building with no drawings | Disclose lack of evidence; clearly labeled approximate model or request essential sources. |
| CDN-dependent file described as offline | Fail delivery verification until corrected or disclosed and approved scope met. |
| Auditor scores 98 with a material critical dimension error | Fail regardless of total; correct and recheck. |
| Browser and sub-agent tools unavailable | Static review, honest limits and no invented evidence or independent audit. |
| "Delegate creation of a 3D simulation" | Compose both skills; 95/100 gate remains binding. |
| Compact room with raw pixel/line/page wheel spikes | Single owner, normalized bounded zoom, native pinch retained and no post-flush drift. |
| Enclosed room with cutaway and interior presets | Complete shell always exists; visibility switches automatically, nominal geometry and floor targets unchanged. |
| PBR texture generator returns map/bumpMap/roughnessMap bundle | Material slots receive validated Texture instances or declared optional null; reject malformed nested values and verify actual rendering. |
| Hidden WebGL overlay first appears after initialization | Pre-warm relevant shader variants, restore visibility even on error, measure actual first-entry behavior; no syntax-only runtime certification. |
| BIM-composed wall with RC lintel and stairwell edge | Real masonry splits, sourced lintel bearings/reveals, slab/landing notches, unchanged nominal geometry; BIM rebar/clash/clearance and 3D coplanarity required. |
| All BIM layers off, including instanced rebar and hidden ghosts | Real effective visibility traversal establishes `vis_after_none === 0`, with previous layer state restored; any leaked mesh or unsupported counter blocks PASS. |
| Render requested after BIM audit | Freeze exact audited viewer revision, geometry and camera; reject silhouette/opening redesign, retain Render and upstream gates. |
