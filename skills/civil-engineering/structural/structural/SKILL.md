---
name: structural
description: Structural analysis, code checks, design diagrams and model interchange.
---

# Structural

## 1. Activation and intake
Select for quantitative structural analysis, load combinations, member sizing, reinforcement and compliance checks; not conceptual sketches, cost-only work or definitions. Standalone first. Lock geometry, occupancy, materials, supports, loads, location, site/geotechnical parameters, code editions and deliverable. Ask at most two Structural-critical questions total; with Ask, finish Intent Check and reuse answers, leaving max(0, 2 - structural_questions_already_asked) follow-ups. Never guess essential safety-critical inputs; label assumptions and withhold design acceptance when blocked. Philippine defaults: NSCP 2015 with referenced ACI 318/ASCE 7 editions verified for the project; apply AISC where appropriate and confirm governing edition. Not a substitute for licensed project review.

## 2. Analysis and design
Use deterministic Python (NumPy/SciPy) with SI units, load paths, sign conventions, stiffness assembly, supports/releases, load cases and applicable combinations. Verify code provisions and applicability, including wind/seismic, strength and serviceability. Solve and independently check equilibrium, reactions, deflection, stability, governing combinations and demand/capacity. Recalculate self-weight and rerun when dead-load shift exceeds 5%; iterate to convergence and disclose residual. Check RC beam flexure/shear, column axial-flexural interaction, detailing, confinement, strong-column/weak-beam and drift as applicable. Never imply checks for unmodeled systems. Load [solver and design guide](references/solver-and-design-guide.md).

## 3. Outputs
Produce eight-section calculation report, member schedules and structural_model.v1.json from the same solver revision; follow the [interchange contract](references/interchange-contract.md). Mandatory five-figure suite: framing plan/elevation; internal-force and deflection diagrams; column P-M envelopes with demands; lateral story shear/drift; beam/column reinforcement sections. Use deterministic matplotlib PNG (>=200 DPI) or SVG for reports and interactive HTML/Canvas/SVG/Three.js where appropriate. Never use generative images for engineering plots. Mark inapplicable figures with reasons rather than fabricate values. Directly inspect every rendered figure for numeric parity, units, scale, overlap and legibility. Follow [code and report guide](references/code-and-report-guide.md).

## 4. Composition
Structural owns verified code calculations, sizes and load combinations. Sim consumes model for hypothetical parameter sweeps and dynamics; 3D consumes geometry and member designs; Estimate consumes verified quantity takeoff and owns pricing/VAT. Preserve semantic IDs, units and revision. Use Delegate for complex work (consider >=4 stories), with independent specialist checks where possible. Review does not modify source. No automatic downstream activation unless requested or needed.

## 5. Acceptance
Follow [audit protocol](references/audit-protocol.md) with >=95/100 and no critical vetoes. Require finite results, verified equilibrium, converged self-weight, applicable strength/serviceability/detailing checks, exact report/figure/JSON parity and direct visual inspection. DCR <=1.0 for accepted designs; failed designs must be labeled and remedied or delivered as nonpassing analysis. Disclose unsupported code checks, uncertainty, missing tools and audit independence. No invented compliance, figures or professional certification. Use [Gemini Task adapter](adapters/gemini-task.md) when supported. Honor explicit output format.

- [Antigravity adapter](adapters/antigravity.md)
- [Codex adapter](adapters/codex.md)

See [evaluation scenarios](evaluations/SCENARIOS.md).

Compose with `2d` for read-only planar rendering and shared presentation state.

Compose bim strictly for read-only discipline visualization of verified structural envelopes and render for downstream geometry-locked captures. Supply revision/hash, SI coordinate transform, stable member and host IDs, verified member sizes/axes, concrete faces, cover, reinforcement and approved openings from the same structural model. Hand off RC lintel bearing, stairwell landing notches and slab/wall penetration exclusions only where checked. Unknown geometry or reinforcement stays unresolved; BIM must not infer or alter it. BIM coordination findings return to Structural for deterministic reanalysis, not direct solver mutations. Neither BIM clash clearance nor render approval substitutes for DCR, detailing or serviceability checks.
