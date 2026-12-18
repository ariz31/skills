# Geometry and source fidelity protocol

## Model register

For each critical dimension/component retain: stable ID, source identifier and revision/page/location, provenance class, value and unit, datum/frame, tolerance and uncertainty if known, and independent verification method. Track nominal design dimensions separately from measured as-built values. If a detail has no authoritative source, mark it estimated or illustrative in the UI or model metadata. Do not use false precision.

## Coordinate conventions

Default meters, right-handed Y-up, local origin near model. Define conversion for each drawing/GIS input (e.g., easting/northing/elevation), orientation and vertical datum. For geospatial data, record CRS, transformation, data date, vertical reference and resolution; use an appropriate projected metric CRS or local tangent frame rather than treating degrees as meters. Preserve geospatial offsets outside mesh coordinates to reduce floating-point errors. Verify at known control points when supplied.

## Domain-specific requirements

| Domain | Required checks where applicable |
|---|---|
| Architecture | Room/wall dimensions, thicknesses, levels, roof slopes, actual openings and frames, stairs, floor clearances, interior/exterior continuity. |
| Structural | Gridlines, member centerlines and faces, spans, section dimensions, offsets, bearings, support interfaces, foundation elevations, explicitly sourced reinforcement/connection details. |
| Roads/infrastructure | Horizontal and vertical alignment, stationing, centerlines, lane/shoulder widths, grades, crossfall/superelevation, curve radii, junctions, cross-section continuity and grade separation. |
| Terrain/site/vicinity | Survey/DEM resolution, elevations, contour intervals, terrain triangulation, slope continuity, building footprints, road topology and georeferencing; distinguish approximate footprints and building heights from verified geometry. |
| Mechanical/equipment | Manufacturer dimensions, interface/fastener positions, operating envelopes, assembly sequence, rotation axes, clearance and meaningful exploded views. |
| Hydraulics/utilities | Pipe diameters, invert/centerline elevations, slope, flow direction, junctions, fittings and interfaces; do not infer inaccessible services as fact. |
| Educational models | Correct governing relationships and units; visually distinguish schematic, exaggerated and physical scale; identify learning objectives and enable meaningful manipulation where appropriate. |

Use domain-specific skills when registered and relevant. Do not infer structural capacity, code compliance or surveyed accuracy from visual resemblance.

## Geometry verification

- Compare independently sourced critical dimensions to actual mesh extents in the proper local basis, or measure between transformed reference points.
- Validate mesh buffers, index ranges, finite transforms, appropriate normals, topology/watertightness when required, and unintended degenerate or inverted geometry.
- Test required interfaces, clearances and expected contacts using suitable geometric tests. A broad-phase AABB overlap is only a candidate, not proof of interference; distinguish intentional contact/overlap.
- Verify openings through actual geometry rather than painted rectangles where the opening is required.
- For parameterized inputs, test nominal, boundary and invalid values; verify dependent geometry after changes.
- For real-world models, report source uncertainty separately from computational/mesh tolerance. Only claim the accuracy demonstrable from both.

## Construction
Build a semantic assembly tree and stable component inventory. Derive placements from a single canonical dimension source and constraints. Use extrusions, sweeps, curves, indexed meshes, terrain triangulation and validated imports as appropriate; generic primitives only for genuine shapes or labeled abstractions. Separate reversible exploded/cutaway/presentation transforms from original measured geometry. Allocate detail by technical significance and viewing distance. Prioritize supplied approved drawings, authoritative data and identified secondary sources; disclose discrepancies.

## Universal Z-fighting prevention (all domains)

No distinct opaque depth-writing surfaces may overlap in the same plane over positive area. At building scale flag near-coplanar faces within 1 mm with overlap above 0.0001 m²; use 0.1 mm as a minimum separation target only when justified by scale and depth precision, not a waiver of the 1 mm audit band. For micro/macro scenes derive and record scale-appropriate plane and area tolerances (starting at 0.0001 times characteristic length and its squared area scale). Exact coplanar positive-area overlap remains a defect even below the numerical screening threshold; inspect small features and grazing views. World AABB overlap alone is not proof: compare transformed normals, plane distances and projected polygon overlap, including rotated and instanced meshes.

Resolve in order:
1. Model actual physical reveals (e.g. sourced pilasters 10–25 mm proud of walls, overhanging coping, projecting frames). Do not invent physical dimensions.
2. Split solids at interfaces; remove redundant hidden/internal faces where possible while preserving topology, IDs and nominal dimensions.
3. For truly flush interfaces use a documented render-only 2–6 mm recess/stagger at building scale or 0.1–0.5% of feature thickness, adjusted to the precision budget. Check both sides, edges and grazing views.

Check walls/pilasters, slab/beam/column joints, decks/terrain, caps, window frames, cladding, baseboards, mechanical mating surfaces, layered utilities, decals, road markings and animated/simulated motion extremes. Keep nominal geometry, BOM, DXF, structural interchange and measurements exact: store SI nominal dimensions in mesh.userData.nominalDimensions and use canonical geometry/transforms for export and measurement, never offset render bounds.

For intentional visual layers only, use this fallback tier convention (factor, units), with geometry separation preferred:
| Tier | Surface | polygonOffset factor, units |
|---|---|---|
| 0 | Ground/terrain | 0, 0 |
| 1 | Primary slabs/decks/walls | -0.5, -0.5 (or 0, 0 if split) |
| 2 | Frames/beams/columns/pilasters | -1, -1 |
| 3 | Trim/caps/frames/cladding | -2, -2 |
| 4 | Markings/decals/overlays | -3, -3 plus 2–5 mm normal separation at building scale |

Do not use distinct tiers to excuse duplicate primary solids or guarantee correctness across GPUs. An intentional non-primary overlay exemption requires an explicit reason, distinct effective material offset tiers, and visual verification; use userData.allowCoplanar and userData.coplanarReason only on that overlay. Transparent/non-depth-writing layers require separate visual depth/sorting checks. Preserve metadata and rerun after geometry, camera or animation changes.

## Realism floor and close-up clearance

Use a recognizable sculpted hero mesh (bespoke curves/profiles, modeled detail or verified Blender bpy/GLB) whenever generic primitives fail the required close-up silhouette. Inspect body profiles, windshield sit (flush/proud as sourced), layered rims/brake dishes and analogous mechanical details against the reference. Preserve physical/nominal measurements and stable IDs; do not invent dimensions for realism. Validate imported GLB transforms, normals, materials, triangle evidence, licenses and offline decoding (embed base64 and any Draco decoder locally, or use uncompressed GLB).

Confirm every assembly is physically grounded: source-appropriate retaining profiles with supported horizontal bases when applicable; embed riprap/supports into substrate rather than float at the surface; model pile-cap wet waterline bands and continuous bedrock/subsurface material when relevant. Distinguish render-only stylistic offsets from measured geometry; report section/datum depths. Verify cable/rail clearances and outboard positions against source or stated assumptions using local-axis sections; inspect joints, windshields, rims and interfaces from grazing angles and close range.

For reversible cutaways use a solid closed shell and correctly capped section edges; inspect missing faces, gaps, bleed-through, Z-fighting and transparent sorting. Never omit required enclosure geometry. Offset micro-loupes away from the central hero and bottom HUD, anchor to the detail and check both aspect ratios; a loupe cannot conceal a defective or essential component.

## Owning-layer fastener and sub-component parenting

Parent fasteners and secondary connection hardware (bolts, nuts, washers, anchor rods, pins, rivets, clip angles, and trim hardware) directly to their owning structural/mechanical assembly or flange group—never to a detached global bucket with mismatched visibility or explode vectors.
- Hiding an owning layer must hide its attached fasteners automatically (zero floating bolts or orphan hardware).
- Exploding along any axis must apply matched axial/radial explode vectors so fasteners separate cleanly along their installation axis without pulling sideways through housings, webs, or flanges.
- Preserve exact nominal fastener IDs and counts in `userData` without mutating canonical local transforms.


## BIM-composed architectural geometry

When composing BIM, keep one SI plan_manifest and stable opening, host, lintel, slab, stair and discipline IDs; consume verified structural/MEPF envelopes and source dimensions without redesign. Generate actual RC lintel cutouts over masonry door/window heads in wall-local coordinates. Given verified lintel length, depth, elevation and jamb-bearing intervals, split masonry at both lintel ends and head/soffit elevations; insert the separate structural envelope with physically sourced reveals. Preserve clear opening width/height, frame clearances and nominal bearing lengths. Avoid overlapping wall/lintel volumes and positive-area coplanar depth-writing faces; remove redundant internal faces or use a documented render-only recess only for genuinely flush presentation. Never guess reinforcement, lintel capacity, or bearing dimensions; absent verified inputs require an explicitly provisional detail.

Use the actual stair and landing envelopes to notch the slab and landing edges along the verified stairwell footprint. Verify connected lower/upper surfaces, slab aperture, tread nosings, landing support/junction geometry, walking clearance and headroom. A visual cutaway cannot stand in for a physical notch or opening. Compare clean and X-ray presets against unchanged nominal geometry, and run the source-grounded structural, BIM rebar/clash/positive-clearance and walkway gates when applicable. Do not label model coordination as a structural design certification.
