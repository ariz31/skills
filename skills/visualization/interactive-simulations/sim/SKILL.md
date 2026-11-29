---
name: sim
description: Build source-grounded interactive simulation labs with deterministic solvers, live parameter sweeps, benchmark validation, numerical stability and a strict 95/100 audit.
---

# Sim

Build source-grounded interactive numerical labs, not static models or prescribed linear animation. Clarify missing physics, units, boundary conditions, parameter ranges and deliverable; never repeat confirmed intake. Prefer single HTML with deterministic reference solver when appropriate.

1. Lock equations, units, assumptions, inputs, sources and benchmark targets.
2. Separate solver, state and renderer; validate initial/boundary conditions, reject invalid parameters and singular states, use deterministic timestep, reset and convergence.
3. Verify independent analytical or numerical benchmarks, conservation/residuals and refinement convergence; document tolerances.
4. Render live plots and stability indicators, parameter controls, play/pause/reset, fullscreen and hideable navigation; inspect responsive runtime and numeric/visual parity.
5. Audit per [solver architecture](references/solver-architecture.md) and [telemetry UI](references/telemetry-ui.md): require 95/100 and no critical defect, disclose unrun checks rather than claim pass.

Compose Delegate when complex. 3d owns scene geometry, Animate prescribed timeline, Sim numerical evolution. With Structural, consume versioned model; Structural owns loads, member sizing and compliance; Sim owns modal/time-history dynamics and stability. Review only on explicit audit. Not for generic explanations, static illustration or simple playback.

- [Gemini Task adapter](adapters/gemini-task.md)

- [Antigravity adapter](adapters/antigravity.md)
- [Codex adapter](adapters/codex.md)
