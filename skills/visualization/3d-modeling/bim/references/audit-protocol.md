# BIM verification and release gates

## Static and clash checks

Run `python3 scripts/bim_static_audit.py --html viewer.html --json --strict --clash-json clash.json --clearance-json clearance.json`. The static checker reports structural hooks, script references and optional Node syntax results; it does not execute the viewer or certify interaction. A skipped syntax check is recorded; browser evidence is still required.

Export `clash.json` from the same world transforms as the delivered viewer:
```json
{
  "cylinders": [{"id":"pipe-1","start":[0,0,0],"end":[0,0,2],"radius":0.05}],
  "boxes": [{"id":"beam-1","center":[0,0,1],"axes":[[1,0,0],[0,1,0],[0,0,1]],"half_extents":[0.2,0.3,0.4]}]
}
```
Use one primitive per straight cylinder/box piece with unique IDs. Include insulation and required radial clearance in the radius where appropriate; add separate primitives for transition/fitting envelopes. Axes are unit, mutually orthogonal world vectors. Applicable geometry arrays must be nonempty; if physically inapplicable, document why with a manifest-linked scope review and do not report the omitted check as passed. Every supplied cylinder is tested against every supplied structural box. For non-round duct/tray equipment export oriented MEPF boxes and structural boxes as described below; decompose irregular solids into audited primitives.

The script checks finite flat-ended cylinders (not capsules): clip each OBB by the two cylinder cap planes, project resulting polytope vertices into the radial plane, compute the convex hull, and test origin-to-hull distance against radius. Boundary contact counts as a clash. This is a geometric intersection test on supplied primitives, within floating-point precision, not a proof that the export is complete. Cross-check manifest and primitive IDs and overlay detection results in the viewer. Document approved sleeves and openings using actual collision-free decomposed geometry; never skip a pair because the collision was expected.

## Runtime walkthrough

Record viewport, browser, run ID and outcomes. M1 boot and fit at 1440×900 and 375×812, zero console/WebGL errors; inspect and capture default closed HUD at both sizes (single-line title, accessible icon-only drawer toggle, no permanent telemetry/badges, clipped hints or obscured model silhouette), then open the drawer and verify all required BIM controls remain accessible; M2 datum/dimension/section checks against source; M3 cycle each layer and verify exclusive state; M4 test all X-ray modes, toggle out, check exact opacity/depth restoration and no key capture in inputs; M5 verify rebar filter, cover and runtime draw-call delta; M6 interrogate MEPF tags, validate routing and clearance including a deliberate failing clash fixture; M7 traverse entrance, floor links, service access and reset via pointer plus keyboard/touch. Capture representative views and check no clipping, Z-fighting or inaccessible controls. Runtime script is mandatory but its numerical evidence supplements rather than replaces M1–M7 and visual inspection.

## 95/100 gate and checkpoint

Use traceable evidence for each score: dimensions and ownership 25; physical detailing, cover, interfaces and scope 20; clash export completeness and resolution 20; layers, X-ray and safe interaction 15; browser reliability and measured draw calls 10; accessible UI and evidence handoff 10. Score only verified criteria and show deductions. Veto on detected unresolved clash, missing runtime or geometry evidence, console/WebGL errors, contradictory dimensions or absent required layer/rebar behavior independent of score. Never certify hardware, regulatory or as-built compliance from a viewer.

Checkpoint each stage with a JSON record containing stage, revision, timestamp, command exit status, explicit skipped checks, input/output relative names and SHA-256 (hash actual bytes). Record the parent checkpoint SHA-256. Recheck after any edit, then deliver the exact independently verified artifacts.


## Oriented-box intersections and positive clearances

Retain legacy cylinders and boxes. Supply `mep_boxes` and `struct_boxes` (or `boxes` as structural fallback) using the same ID, center, axes and half_extents convention. The 15-axis separating axis theorem tests the three axes of each box and all nine cross products; treat boundary contact as a clash. Verify real openings by decomposing concrete around the sleeve/lintel/slab void. A positive measured clearance is a minimum distance, not an overlap flag and not a centerline distance.

```json
{"checks":[{"id":"pipe-beam","min_clearance":0.05,
 "a":{"type":"cylinder","id":"pipe","start":[0,0,0],"end":[0,0,1],"radius":0.05},
 "b":{"type":"obb","id":"beam","center":[0.5,0,0.5],"axes":[[1,0,0],[0,1,0],[0,0,1]],"half_extents":[0.1,0.2,0.2]}}]}
```
Geometry-derived OBB/OBB or finite cylinder/OBB separation uses actual solids, not an AABB proxy. A supplied finite `measured_clearance` with no geometry is explicitly external measurement evidence: identify its provenance and match IDs; never label it independently computed. Reject malformed, nonfinite, missing or duplicate checks and nonpositive minima; numerical uncertainty at the threshold is not a PASS.

## Six-check 3D rebar audit

Run:
```bash
python3 scripts/bim_rebar_audit.py --rebar-json bars.json --max-batches 8 --anchor-tol 0.02 --cover-tol 0.002 --min-bar-clearance 0 --default-cover 0.02 --json --strict
```
Report all six named checks with id, name, status, checked count and violation count: degeneracy_and_batches (finite nonzero segments and <=8 normal InstancedMesh batches), primary_beam_column_continuity, secondary_column_pedestal_continuity, joint_crown_collision (physical bar radii plus specified clearance), slab_opening_and_lintel_exclusion (void tolerance 1 mm), concrete_envelope_and_cover (declared cover, substrate, tolerances). Anchor-tolerance is geometric continuity, not verified development length or bar design. Check unique IDs and coverage including multi-host junctions; test positive and deliberate failing fixtures, and disclose absent physical families. Geometry from structural engineering must remain read-only.

## Headless runtime QA

```bash
python3 scripts/bim_runtime_qa_template.py --html viewer.html --out-dir qa --max-draw-calls 850 --width 1440 --height 900 --timeout-ms 20000 --json --strict
```
Verify the actual `window.__BIM_QA__` contract and five camera views, positive visible geometry/draws, <=850 draw calls per active frame, zero console/page errors and `vis_after_none === 0`. Save real screenshots and `qa_metrics.json` with SHA-256 evidence (viewer and captured bytes). Repeat as needed at mobile widths and inspect captures independently. Missing Playwright/Chromium yields RUNTIME_UNAVAILABLE and **STATIC-CHECKED (RUNTIME UNVERIFIED)**; do not claim runtime PASS from static hooks or synthetic evidence. A synthetic fixture tests the tool, never a user's building. Full release requires successful static, rebar, positive clearance, runtime, M1–M7 and score gate; never substitute one for another.

### Rebar manifest example (SI metres)

```json
{"schema_version":1,"units":"m",
 "batches":[{"id":"straight","mesh_type":"InstancedMesh","normal_pass":true}],
 "hosts":[{"id":"beam","kind":"beam","center":[0,0,0],"half_extents":[1,0.2,0.2],"cover":0.025},
          {"id":"col-left","kind":"column","center":[-1,0,0],"half_extents":[0.3,0.3,0.3],"cover":0.025},
          {"id":"col-right","kind":"column","center":[1,0,0],"half_extents":[0.3,0.3,0.3],"cover":0.025}],
 "bars":[{"id":"beam-bar1","kind":"primary_beam","diameter":0.016,"host_ids":["beam","col-left","col-right"],
          "segments":[{"start":[-1.1,0,0],"end":[1.1,0,0],"batch_id":"straight"}]}],
 "continuity":[{"kind":"primary_beam_column","bar_id":"beam-bar1","endpoint":"start","target_host_id":"col-left","target":[-1.1,0,0]},
               {"kind":"primary_beam_column","bar_id":"beam-bar1","endpoint":"end","target_host_id":"col-right","target":[1.1,0,0]}],
 "voids":[]}
```
Each host/void is a world OBB (optional orthonormal axes, identity only if omitted). Report actual normal-pass batch IDs from the renderer. Primary beam bars require both endpoint anchors and secondary column bars require start-to-pedestal by default; alternative required_anchors lists require a nonempty anchor_scope_reason grounded in actual scope. Each link must belong to the corresponding concrete host; verify target and actual anchor geometry. For every segment test the cover-safe union of hosts and applicable voids. Joint collision uses physical radius/clearance, not merely centerline equality. Do not treat the numerical anchor tolerance as code-required development length. A one-member fixture is not a whole-building audit; tie all memberships to the manifest and independently confirm completeness.

### Tenazas coordination evidence

Resolve manifest ownership before rendering: omit superseded raw solids, retain active replacements, and flag missing or ambiguous ownership. Normal/Cutaway must hide rebar when `activeXray === 0 && isolatedLayer !== 'rebar'`; verify isolation separately.

Build a graph from intended MEPF connection points and segment edges, scoped by system and circuit. Coalesce compatible endpoints within 0.05 m (or the stricter project tolerance); proximity alone must never join independent systems or bypass a missing fitting. Check connected components against intended topology and report unexpected components, open endpoints and authorized exceptions. Capture the junction close-up with system, view, gap measurement and expected connection annotated.

For N declared copies of the same immutable deliverable, record each path or receipt, byte count and SHA-256, then verify equality against the frozen canonical bytes. Missing copies, differing hashes or unverified remote receipts fail parity; never compare independently encoded artifacts as if byte-identical. A seven-copy release requires all seven results.
