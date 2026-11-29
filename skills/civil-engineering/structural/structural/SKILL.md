---
name: structural
description: Perform deterministic structural analysis, member sizing and code checks with equilibrium, self-weight convergence, engineering diagrams and source-traceable reports.
---

# Structural

Perform deterministic structural analysis and member sizing with source-traceable code checks. Not for generic definitions, conceptual sketches or cost estimates alone. Confirm geometry, loads, materials, supports, jurisdiction and deliverable. At most two clarification questions, subtract already asked structural questions; disclose unresolved assumptions.

1. Establish applicable code/edition (Philippine defaults NSCP 2015, ACI 318, ASCE 7 subject to verification), SI units, geometry, material properties, load cases/combinations.
2. Use deterministic Python (NumPy/SciPy when available), stiffness or analytical solver. Verify constraints, rank/conditioning, reactions, force and moment equilibrium against independent benchmark. Iterate self-weight if dead load shifts >5%; report non-convergence.
3. Compute governing forces, deflection, drift, stability and demand/capacity. Cite verified code provisions, do not invent limits or compliance.
4. Deliver report/schedules and five figure classes per [report guide](references/code-and-report-guide.md). Deterministic PNG/SVG >=200 DPI raster; inspect every figure and reconcile table parity. Mark non-applicable figures. Never use generative engineering imagery.
5. Emit structural_model.v1.json per [interchange contract](references/interchange-contract.md); reuse canonical IDs, loads and quantities downstream.
6. Audit units, equilibrium, convergence, benchmark, governing DCR, drift, figures and completeness. Disclose critical unverified checks; withhold compliance certification.

Standalone first; consider Delegate for >=4 stories or complex work. Structural owns load combinations, analysis and sizing; Sim dynamics; 3D geometry; Estimate pricing. Licensed engineer review required for real-world construction.

- [Gemini Task adapter](adapters/gemini-task.md)

- [Antigravity adapter](adapters/antigravity.md)
- [Codex adapter](adapters/codex.md)
