# Architecture walkthrough audit (95/100)

Audit exact final HTML and source/nominal model. Score only observed evidence, with independent auditor when genuinely available; otherwise SELF-REVIEW.

| Criterion | Points | Evidence |
|---|---:|---|
| Scene geometry | 25 | Source register, finite buffers, exact nominal dimensions, actual clearances, walkability, canonical 3d Z-fighting gate |
| Visual/UI polish | 20 | Real hero/detail/grazing views, materials, vegetation, minimal responsive shell, controls and accessibility |
| Walkthrough/input M1-M6 | 30 | Node behavioral checks, real pointer capture/release, keyboard, multi-touch, Pegman and orbit handoff |
| Performance/resilience | 15 | Bounded resources, DPR, resize, animation pause, error/offline behavior, device testing |
| Code/verification | 10 | Exact artifact, shared controller, reproducible checks, clear assumptions and limits |

Critical veto: unresolved Z-fighting on primary geometry, nonfinite critical scene, phantom motion or lingering velocity, broken input/camera mode, stale/out-of-bounds/roof/basin drops, missing essential controls, unrequested CAD/DXF, fabricated evidence, broken essential rendering or materially false geometry. Any M1-M6 defect vetoes PASS irrespective of score. No essential unverified requirement can be certified. Both 3d and walkthrough gates must pass, not averaged.

Run node --check on the verifier; run node verify_walkthrough_template.mjs viewer.html against the exact generated controller; record per-case results and exit status. The verifier executes trusted artifact JS in a bounded Node VM with deterministic injected scene/camera/input mocks; it is not a security sandbox and must not be used on untrusted HTML. Missing controller contract fails, not a skipped PASS. Mock tests establish limited controller behavior, not actual DOM wiring, Three.js transforms, raycaster, WebGL or graphics. Run source/scene finite checks and the canonical 3d auditor on actual world geometry. Inspect real browser at desktop/mobile, touch and pointer devices; test M1-M6 on actual wiring, verify quaternion handoff and pointer capture, orbit at grazing angles, zoom, resize, contrast and inspector. Test offline if promised. Mark unavailable checks explicitly and use PROVISIONAL/FAIL if essential. Record exact hash, source coverage, 100-point score, defects, retests and limits. Do not report the historical reference harness 20/20 as a run of this new verifier.
