# BIM verification and release gates

## Static and clash checks

Run `python3 scripts/bim_static_audit.py --html viewer.html --json --strict --clash-json clash.json`. The static checker reports structural hooks, script references and optional Node syntax results; it does not execute the viewer or certify interaction. A skipped syntax check is recorded; browser evidence is still required.

Export `clash.json` from the same world transforms as the delivered viewer:
```json
{
  "cylinders": [{"id":"pipe-1","start":[0,0,0],"end":[0,0,2],"radius":0.05}],
  "boxes": [{"id":"beam-1","center":[0,0,1],"axes":[[1,0,0],[0,1,0],[0,0,1]],"half_extents":[0.2,0.3,0.4]}]
}
```
Use one primitive per straight cylinder/box piece with unique IDs. Include insulation and required radial clearance in the radius where appropriate; add separate primitives for transition/fitting envelopes. Axes are unit, mutually orthogonal world vectors. Both arrays must be nonempty; if physically inapplicable, document why with a manifest-linked scope review and do not report the clash tool as passed. Every supplied cylinder is tested against every supplied box. Add audited geometric decomposition and non-round duct/complex shape checks separately; a finite cylinder does not represent every MEPF solid.

The script checks finite flat-ended cylinders (not capsules): clip each OBB by the two cylinder cap planes, project resulting polytope vertices into the radial plane, compute the convex hull, and test origin-to-hull distance against radius. Boundary contact counts as a clash. This is a geometric intersection test on supplied primitives, within floating-point precision, not a proof that the export is complete. Cross-check manifest and primitive IDs and overlay detection results in the viewer. Document approved sleeves and openings using actual collision-free decomposed geometry; never skip a pair because the collision was expected.

## Runtime walkthrough

Record viewport, browser, run ID and outcomes. M1 boot and fit at two widths, zero console/WebGL errors; M2 datum/dimension/section checks against source; M3 cycle each layer and verify exclusive state; M4 test all X-ray modes, toggle out, check exact opacity/depth restoration and no key capture in inputs; M5 verify rebar filter, cover and runtime draw-call delta; M6 interrogate MEPF tags, validate routing and clearance including a deliberate failing clash fixture; M7 traverse entrance, floor links, service access and reset via pointer plus keyboard/touch. Capture representative views and check no clipping, Z-fighting or inaccessible controls.

## 95/100 gate and checkpoint

Use traceable evidence for each score: dimensions and ownership 25; physical detailing, cover, interfaces and scope 20; clash export completeness and resolution 20; layers, X-ray and safe interaction 15; browser reliability and measured draw calls 10; accessible UI and evidence handoff 10. Score only verified criteria and show deductions. Veto on detected unresolved clash, missing runtime or geometry evidence, console/WebGL errors, contradictory dimensions or absent required layer/rebar behavior independent of score. Never certify hardware, regulatory or as-built compliance from a viewer.

Checkpoint each stage with a JSON record containing stage, revision, timestamp, command exit status, explicit skipped checks, input/output relative names and SHA-256 (hash actual bytes). Record the parent checkpoint SHA-256. Recheck after any edit, then deliver the exact independently verified artifacts.
