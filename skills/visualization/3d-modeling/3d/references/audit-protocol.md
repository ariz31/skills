# Strict Three.js audit (95/100)

Audit the exact HTML and model data, original request, source register and component inventory. Use an independent reviewer if genuinely available; otherwise label self-review. Score each category based on documented verification, deduct for gaps, and do not grant points merely for intended behavior.

| Criterion | Maximum | Evidence |
|---|---:|---|
| Geometric/dimensional accuracy | 30 | Source-to-geometry comparisons, critical dimensions, coordinate/datum/unit checks, tolerance results |
| Component completeness | 20 | Requirement-to-component inventory, essential interfaces and source-driven details |
| Spatial/technical correctness | 15 | Actual placements, orientations, clearances, connectivity and engineering relationships |
| Visual fidelity | 15 | Rendered view inspection, materials, lighting, detail, artifact checks |
| Interaction/usability | 10 | Executed controls, relevant views, measurement, responsive behavior |
| Rendering performance | 5 | Actual runtime observation or measurements, resource use and relevant optimization |
| Code quality | 5 | Source review, modular responsibilities, validated inputs, dependency and error handling |

Critical veto: fail irrespective of total if any essential requirement is omitted or unverified, critical geometry is incorrect, technical relationships are materially false, source facts or evidence are fabricated, the artifact cannot render/use required controls, or a critical safety/security defect exists. No runtime proof means do not certify an essential runtime requirement. User-excluded checks must not be performed; disclose resulting verification gaps. Score unknown criteria only for substantiated partial evidence.

Report:
- ARTIFACT: exact file/revision
- AUDIT MODE: independent or self-review
- SOURCE COVERAGE: measured/specified/derived/estimated/illustrative and key gaps
- SCORES: seven category scores and total /100
- VERDICT: PASS only at >=95 with no veto; otherwise FAIL
- PROOF: actual checks, expected vs observed, tolerance and result
- DEFECTS: severity, evidence, correction and retest
- LIMITATIONS: unavailable checks, assumptions, unresolved issues

Re-audit revised artifact after corrections. Stop blind retries when blocked by missing evidence or tools; do not label provisional output as certified. If composing with Delegate, both applicable gates must pass; map its audit requirements to this stricter rubric without averaging away defects.

Use local-axis measurements, reference points, analytical comparisons and section sampling when appropriate; world-axis bounds alone cannot verify rotated geometry. Inspect floating elements, clipping, z-fighting, normals and UI overlap on the actual artifact. Record tolerances and expected versus observed values.

## Interaction/usability: default viewport HUD

Inspect the exact artifact at 1440×900 and 375×812 CSS pixels with the drawer initially closed. Capture the default view and opened drawer; verify the single-line short title, icon-only `#btn-sidebar`, 40–44 px target, accessible name/state, keyboard open/close and restored focus. No tall summary cards, debug counters/status pills, clipped mouse hints, overlaps, horizontal page overflow or obscured model silhouette. Verify optional camera presets remain usable with safe-area/host clearance and that collapsed controls intercept neither focus nor pointer input. Respect explicitly selected Minimalist UI's pill-free override. Essential unusable controls or unverified required runtime evidence veto PASS.

## Mandatory Z-fighting gate

Run the stdlib auditor linked from the canonical 3d SKILL.md against the exact artifact: python3 scripts/zfighting_audit.py --html viewer.html --strict --json-out audit.json. See the script help for the static evidence format and optional --runtime browser probe. Static checks cannot certify actual rendered geometry or GPU behavior; missing evidence, unsupported geometry and resource limits must remain explicitly unverified, not silently pass. Inspect all relevant cameras, grazing orbits, zoom, mobile and animated/parameter extremes. Unresolved visible Z-fighting or unmitigated coplanar overlap on primary geometry is a Visual Fidelity defect and critical veto regardless of total score. Record exact scene/revision, camera ratio, coplanar pairs, exemptions/reasons, tolerances, coverage and remediation. Re-run after changes.

## Wheel zoom and interior enclosure gate

For orbit-enabled viewers test pixel/line/page wheel spikes and high-frequency bursts; from rest and away from clamps each clamped notch changes distance by at most 10%, with smooth response, both directions and bounded zoom. Verify capture-phase single owner, native pinch still works, orthographic projection updates, disabled/walkthrough wheel isolation and zero motion after flush/mode changes. For enclosed interior scope inspect complete wall/ceiling/fixtures and visible MEP; verify automatic cutaway and restoration in actual presets, unchanged nominal geometry and valid floor ray targets. Runaway zoom, residual drift, missing required enclosure or a cutaway-only room misrepresented as complete are critical Interaction/Visual defects; fail essential unverified requirements. Existing universal Z-fighting gate remains mandatory.

## Texture and first-render runtime gate

For textured scenes inspect every material texture slot (including nested bundle consumers); require compatible isTexture values or allowed null, correct UV/channel/color-space assumptions and actual rendering without shader errors such as uvundefined or matrix.elements TypeErrors. Exercise initially hidden textured overlays and material variants. Where pre-warming is used, verify visibility restoration on success/failure and first meaningful frame; for animated scenes apply Animate's Stage 2 WebGL phase profiling, not syntax-only validation. Preserve the universal Z-fighting gate. Essential texture/render/runtime defects or absent essential evidence veto PASS.

## Rendered realism and orthographic acceptance

Before scoring the exact artifact, capture full-size rendered views for every required preset/beat and relevant light/theme, including close-ups and grazing views. Check recognizable hero silhouettes, imported GLB materials and units, closed section shells, physical grounding, waterline/bedrock continuity, outboard cable/rail clearance, windshield and rim details, and non-obstructing offset micro-loupes. Compare source/assumed dimensions using sections and local axes; do not infer clearance from perspective alone. Check water normal tiling/specular bands, light-theme material brightness, terrain acne and subpixel cable shadows under multiple lights. Use calibrated values, not blind numeric constants.

Compare dedicated actual orthographic profile/section against source datum and required submerged/subsurface bounds; verify full water column, clipping and reset. Measure zero active-loop compiles and zero settled idle frames, draw calls and first-entry latency. Fix loud defects first, then repeat the complete rendered matrix; a favorable default screenshot is insufficient. Dense evidence uses automatic overlapping-AABB spatial chunks above 512 triangles (or explicit --chunk-size). Cross-chunk comparisons are required: median spatial leaves have disjoint triangle membership and overlapping whole-triangle bounds tested with the same epsilon, including cross-boundary pairs exactly once. The --chunk-size option sets max triangles per leaf (1-20,000, default 32 for dense scenes); resource exhaustion fails closed at 250,000 total triangles, 10,000,000 broad-phase checks or 3,000,000 cross-mesh AABB-overlapping candidate comparisons (safety limits), never partial PASS. Preserve the existing 95/100 and critical-veto rules.

## Interactive drag & single-flight rAF performance gate

Do not rely solely on isolated synthetic `renderer.render()` micro-benchmarks to certify interactive responsiveness—a `2^N` `requestAnimationFrame` fork bomb can freeze real dragging while single-frame render time reads `< 5 ms`. When a browser is available, instrument `renderer.render` during a real multi-step pointer drag (`mousePressed` -> `mouseMoved` -> `mouseReleased`) and verify:
- Total `renderer.render` calls stay linear (`<= 1` per animation frame, never exponentially multiplying during drag).
- `shadowMap.needsUpdate` stays `0` during pure camera orbit/zoom.
- `activeLoopCompiles === 0` and settled `idle_frames_1s === 0` after interaction ends.
- Any runaway rAF multiplication or mid-drag freeze is a critical Performance/Interaction defect that vetoes PASS until fixed and re-profiled.

## Multi-frame damped-orbit RAF-count, IBL, and underside-pitch gate

During headless/runtime browser verification of damped orbit viewers, run three deterministic checks alongside Z-fighting and wheel-zoom gates:
1. **Multi-frame damped-orbit RAF-count gate:** Instrument the viewer-owned `window.requestAnimationFrame` callbacks, cancellation, and `renderer.render` across a multi-frame damped orbit drag (10–15 drag frames + 10 settle frames). Assert `pendingRaf <= 1` at all times and `renderCalls <= rafFrames` (zero exponential RAF multiplication). Count executed viewer frame callbacks, not unrelated page callbacks or scheduled-but-canceled work; use actual pointer drag and settled frames, including hide/restore and reset. An unguarded damped-orbit fork bomb is a critical Performance/Interaction defect that vetoes PASS.
2. **IBL presence gate:** For scenes containing visible materials with `metalness >= 0.3` or `isMeshPhysicalMaterial`, assert `Boolean(scene.environment && scene.environment.isTexture)` at runtime (unless an explicit non-PBR/unlit aesthetic is documented).
3. **Underside preset reachability gate:** Whenever the UI exposes an underside, soffit, bearing, or bottom-detail preset, trigger it at runtime and verify `controls.maxPolarAngle >= Math.PI * 0.9` when unrestricted underside orbit is required, and independently verify that the settled camera polar angle matches the requested below-horizon pitch without clamping back above grade.


## BIM-composition gate

With BIM, explicitly audit physical RC lintel splits and reveals (not overlaid wall solids), jamb bearings, actual stairwell/landing notches and source parity; inspect section/grazing views and actual clearance. Retain BIM's rebar, SAT/clash, clearance and runtime gates on the same revision plus every applicable 3D gate. Toggle all twelve BIM layers off and count effectively visible meshes via real scene traversal: `vis_after_none === 0`; restore and retest visibility modes. Missing or leaked essential geometry, false zero counters, or unverified required runtime evidence veto PASS. When composing Render, preserve the exact audited source and geometry-locked camera/capture record; reject a changed silhouette/opening or unapproved redesign rather than averaging scores across skills.
