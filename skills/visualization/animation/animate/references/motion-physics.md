# Motion and scientific correctness protocol

Classify every material motion track as physics-based, measured/data-driven or illustrative. Document equations, units, coordinate frame, sign conventions, boundary/initial conditions, parameter sources, applicability and limitations. Use applicable domain skill and authoritative sources when needed. If measurements or governing data are absent, label assumptions and do not claim exact real-world response.

For engineering animations, derive state from correct relationships rather than arbitrary visual tweening. Validate limiting cases, independent reference calculations or benchmarks, equilibrium/conservation where applicable, dimensional consistency, and numerical stability/convergence for integration. Select appropriate solver and step size; do not use arbitrary frame delta as physical timestep. For measured trajectories, document sampling/interpolation and avoid unsupported extrapolation.

Map physical time to presentation time explicitly. Slow motion, time compression, event holds, displacement amplification, schematic vectors and exploded spacing must be visibly disclosed when material to interpretation. Display physical time and scale where needed. Camera, fades and annotation easing are presentation effects; they must not change force, displacement, acceleration, flow, stress, contact or other governing quantities. Illustrative motion may use easing only when not misrepresented as physics.

Domain examples (not mandatory phases for every task):
- Construction: excavation, foundation, structure, enclosure and finishing in valid dependency order; component appearance follows installation rather than unexplained teleportation.
- Earthquake response: initial condition, ground excitation, response and residual state; distinguish input motion from structural response and disclose damping/model assumptions and amplification.
- RC response: elastic, cracking, yielding and ultimate stages only where supported by the modeled system; do not imply failure modes not calculated.
- Surveying: setup, orientation, observation, computation and plotting with consistent instrument/target geometry.
- Hydraulics: initial/boundary conditions, development and response; vector magnitudes and time scaling correspond to the model.
- Mechanical assembly: component IDs, constraints, joint axes, clearances and sequence; distinguish exploded presentation from physical positions.

At intentional events such as fracture, impact or topology change, use physically meaningful pre/post states and explain the discontinuity. Verify both sides. Reject material scientific errors even if the animation looks smooth.

Enforce coupled kinematics and physical contact across all moving degrees of freedom: rolling, tracked, geared, or articulated elements must rotate and translate along their true local axes and sign conventions derived from actual path displacement and joint constraints (e.g., no-slip rolling $\Delta\theta = \Delta s / r$ for constant effective radius, appropriate gear ratios, and closed-form or deterministically solved IK/linkage residuals within stated tolerance across every phase). Verify intended contact without unintended interpenetration, floating, or wrong-axis spin; distinguish modeled slip, clearance and loss of contact from defects.

Enforce spatial cause-and-effect and mass conservation for every material-transfer process (granular, fluid, payload, debris, or discrete parts): discharged media must travel from the emitter along a physically consistent trajectory all the way to the actual receiving surface—never terminating at emitter hover height or unintended empty ground—and visibly deplete/accumulate directly at the real impact zone with matched material properties and clearance from active travel paths, crests, and reference markers. Account for material in transit, intended outflow, spillage and density changes as applicable within a stated mass/count tolerance; do not allow remote accumulation disconnected from the active drop or transfer point. Physically modeled redistribution after impact is permitted.

Where mass transfer, impact, or force variation acts on compliant assemblies (suspensions, beams, cables, springs, or damped supports), couple deterministic static deflection and damped impulse response directly to canonical timeline state so scrubbing, seeking, and frame-stepped export reproduce exact transient motion without stateful frame-delta drift. Use justified analytical solutions or deterministic solver samples/checkpoints; respect applicable stiffness, damping, boundary conditions and model assumptions rather than adding arbitrary bounce.

Freeze a phase storyboard with stable IDs, source/equation or illustrative rationale, initial/final state, events, camera, synchronized annotation, transition, duration and acceptance criteria. Adapt duration to meaningful stages; no filler.
