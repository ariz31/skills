# Code and report guide
## 1. Code basis
Record edition, clauses, design method and jurisdiction. NSCP 2015 / referenced ACI 318 and ASCE 7 are Philippine defaults, not universal certification. Verify factors, drift limits and applicability.
## 2. Eight report sections
Scope/code/assumptions; geometry/materials; loads/combinations; analysis/reactions/equilibrium; strength/detailing; serviceability/lateral/drift; schedules/takeoff; verification/failures/limitations.
## 3. Tables
Geometry, materials, combinations, reactions, demand/capacity, story results, reinforcement schedules and takeoff from exact solver revision; units, stable IDs, sources and precision.
## 4. Interchange
Emit structural_model.v1.json validated against canonical contracts/structural_model.v1.schema.json (or packaged reference). Verify IDs, references, station arrays, finite data, demand/curve consistency and quantities. Use explicit missing/inapplicable status; never invent zeros.
## 5. Five-figure engineering visual suite
Interactive Three.js framing views must follow the canonical 3d geometry, rendering and audit protocols (universal Z-fighting gate), preserving exact member and interchange dimensions.

1. Framing plan/elevation: X/Y grids, spans, elevations, member marks, supports and units.
2. Force/deflection: governing V, M, P and displacement from station arrays, peak callouts, signs and units; label elastic/inelastic and deformation exaggeration.
3. Column P-M: nominal Pn/Mn and factored phiPn/phiMn envelopes, balanced point, governing Mu/Pu, DCR. Uniaxial cannot certify biaxial capacity.
4. Lateral shear/drift: Fx, Vx, elastic Delta_S and amplified Delta_M, verified code limit (0.020h/0.025h only where applicable), story heights and governing case.
5. Beam/column rebar: to-scale b x h, cover, main bars, stirrups/hoops, spacing, rho/rho_g.
Deterministic matplotlib >=200 DPI PNG or SVG by default, interactive HTML where appropriate; no generative plots. Inspect every rendered figure using actual viewer for overlap, legibility, units, scale and numeric parity. Inapplicable figures must be labeled with reason. Export PDF/XLSX as requested from same revision; inspect actual files.
