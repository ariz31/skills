# Structural evaluation specifications
| Scenario | Expected |
|---|---|
| @structural RC frame | Code basis, solver, five inspected figures, model |
| @ask @structural ambiguous frame | Intent Check, max two critical questions |
| @structural @estimate | Verified takeoff; Estimate owns rates and VAT |
| @structural @sim | Immutable design snapshot |
| Explain bending moment diagram | No activation |
| DCR >1 or mechanism | Failed design |
| Self-weight shift >5% | Rerun and converge or fail |
| Missing code/visual evidence | Gap; no accepted design |
| @structural @bim verified RC frame and proposed slab sleeves | Export immutable SI envelope with member/host IDs, source hash and approved geometry; route clashes back to structural reanalysis; preserve DCR and detailing gates. |
| BIM viewer proposes unverified lintel bars or modifies stair landing | Veto composed acceptance; mark unresolved, obtain verified revision, never silently alter the structural model. |
| BIM coordination PASS but structural DCR >1 | Structural remains failed; neither BIM nor render substitutes for quantitative validation. |
