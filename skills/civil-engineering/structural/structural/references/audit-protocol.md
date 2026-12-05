# Structural acceptance gate

Freeze code edition, design scope and exact model revision. Apply an evidence-backed 100-point rubric: input/load path/units 20, equilibrium and numerical benchmark 20, strength/detailing/serviceability 30, five-figure/model parity 20, provenance and takeoff 10. Require >=95/100 and no critical veto. Inapplicable items need explicit justification; renormalize remaining weights before scoring, not after observing failures.

## Numerical verification
Independently check reaction sum and global moment balance about a declared origin. For educational benchmarks require absolute force residual <=0.001 kN and moment residual <=0.001 kN·m; for large models also justify relative tolerance and solver conditioning. Inspect supports/releases, mechanism modes and units. Verify self-weight iteration, station arrays, governing combinations and demand/capacity. Check applicable flexure, shear, axial interaction, detailing, serviceability and drift. A schema-valid model is not engineering certification.

## Figure and quantities parity
Compare every rendered figure against the same model revision: framing grid, member IDs and section sizes; force/deflection signs and extrema; P-M curve and governing demands; story shear and drifts; reinforcement sizes/counts and cover. Mark inapplicable diagrams with reasons. Recompute concrete, bar lengths/mass and formwork; reconcile all IDs and measurement bases. Verify actual plots, not just arrays.

## Veto
Mechanism, wrong loads/units/factors, unsupported compliance, unverified essential check, concealed governing failure, invented quantities or stale results block PASS. DCR >1 fails applicable design. Report unsupported checks and independent verification limitations; label SELF-REVIEW when applicable. Educational partial designs remain incomplete, never certified for construction. Licensed project review required.
