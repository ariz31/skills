# Solver architecture

Separate model, solver, state, telemetry and renderer. Define SI units, sign conventions, equations, assumptions, boundaries and initial conditions. Choose deterministic analytical, ODE, linear algebra, finite difference or finite element method appropriate to model. Reject singular matrices, invalid parameters and unstable steps explicitly. Use independent benchmark, residual/conservation checks and refinement convergence. Structural owns code loads, sizing and compliance; Sim owns dynamics and sensitivity; preserve stable model IDs, units and provenance.
