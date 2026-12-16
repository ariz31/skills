---
name: sim
description: Interactive numerical simulations, validated equations, parameter sweeps and 95/100 audit.
---

# Sim

## 1. Activation and composition
Select for numerical behavior, parameter sweeps, time-history, modal dynamics or interactive experiments; not static 3D, linear illustrative playback, or explanations alone. Standalone by default. Structural owns code load combinations, member sizing and NSCP/ACI/AISC checks; Sim owns live recomputation, dynamics, plots and stability. Consume its interchange model without silently replacing design results. 3D owns spatial geometry; Animate owns playback/presentation (not integration); MSDeck owns the shell; Delegate/Max coordinate. Ask locks unresolved critical intent before implementation. Select Delegate for complex coupled simulations; respect Animate's mandatory conditions if composed. Review stays read-only.

## 2. Lock model and evidence
Establish objective, equations, valid domain, inputs/units, boundary/initial conditions, parameter limits, outputs, tolerances and reference cases. Distinguish analytical, numerical, empirical and illustrative behavior. Record sources and assumptions. Select the simplest adequate solver; document discretization, convergence, stability and limitations. Load [solver architecture](references/solver-architecture.md).

Pure keyframe motion without a numerical solver belongs to Animate.

## 3. Execute
Separate authoritative parameters, solver, immutable result revision, rendering and presentation clock. Use deterministic analytical solutions or appropriate numerical methods, fixed physical steps with stability checks, event handling and convergence as applicable. Validate dimensions, finite values, ranges, singularities and initial/boundary conditions before execution. Reject unsupported inputs visibly. Recompute on changes; cancel stale work and commit results atomically. Never substitute arbitrary motion for physics. Preserve semantic member IDs, SI units and conventions from structural_model.v1.json; distinguish original design from hypothetical sweeps.

## 4. Deliver and render
For every 3D WebGL viewport compose with the canonical 3d geometry, rendering and audit protocols (universal Z-fighting gate); verify parameter extremes without changing physical solver dimensions.

Default single HTML with responsive compact controls, instant feedback, units, numeric readouts, interactive plots, reset, pause/seek where applicable and fullscreen/clean mode. Plot computed samples; show assumptions, invalid states, warnings, scale factors and benchmarks. Support keyboard/touch and useful failure messages. Follow [telemetry UI](references/telemetry-ui.md). Pin dependencies and disclose offline/server requirements. Embedded components support mount, resize, activate, deactivate, reset and dispose; stop inactive work. Honor explicit output format.

## 5. Verify
Apply [audit protocol](references/audit-protocol.md) on exact candidate: >=95/100, no critical defects or unverified essentials. Independently recompute benchmarks, record errors/tolerances, equilibrium, refinement or convergence, extremes and invalid inputs. Run actual browser controls, playback and responsive checks when available; inspect plots directly. Separate numerical and runtime evidence. Fix and recheck within shared Delegate/Max limits. No fabricated evidence or averaged gates. If execution, references or rendering unavailable, disclose gaps and return verified partial results without certification. Use [Gemini Task adapter](adapters/gemini-task.md) only where supported.

- [Antigravity adapter](adapters/antigravity.md)
- [Codex adapter](adapters/codex.md)

When explicitly selected, `audio` adds natural narration, procedural SFX and synchronized export without changing this skill's domain or verification gates.

See [evaluation scenarios](evaluations/SCENARIOS.md).

Compose with `2d` for read-only planar rendering and shared presentation state.
