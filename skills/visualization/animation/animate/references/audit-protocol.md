# Animate strict audit (95/100)

Audit the exact final deliverable, user specification, shared board, phase schedule, source register and parameter contract. Use a real independent auditor via Delegate when available; otherwise label self-review. Score only evidence-supported behavior; do not award intended behavior or fabricate checks. Record artifact path/revision and audit mode.

| Criterion | Max | Evidence |
|---|---:|---|
| Scientific and technical accuracy | 30 | Source/equation checks, units, validation cases, numerical behavior, labeled assumptions and scales |
| Phase sequencing and continuity | 20 | Complete storyboard, boundary samples, deterministic replay/seek/loop, event and parameter revision checks |
| Visual fidelity and clarity | 20 | Actual rendered views/frames, accurate geometry, pill-free live/export editorial typography, scene-adaptive contrast, camera and legibility |
| Motion smoothness and rendering performance | 15 | Playback at representative rates, frame timing/responsiveness, no unintended jumps or leaks |
| UI and playback usability | 10 | Executed transport, controls hiding/recovery, fullscreen/fallback, desktop/mobile, movable sidebar, gesture isolation, typography controls, independent overlays, Export Studio and accessibility |
| Code correctness | 5 | Actual source review, valid dependencies, centralized state, robust error handling |
| Total | 100 | PASS only at >=95 and no veto |

## Minimum verification matrix

1. Open exact delivered file via documented launch method; inspect console, initialization, actual initial paused frame and full playback. Check default four-element shell (#floating-title, #btn-sidebar, #playback-bar, #step-caption-popup), sole hamburger, closed sidebar, steps/legend hidden, captions enabled; allow only documented explicit overrides or essential notices.
2. Compare scientific quantities to independent expected values and tolerances. Verify physical-time independence across speed settings. Check source and model limitations.
3. Inspect every required phase and both sides of boundaries, including intentional events. Verify direct seek versus continuous play, reverse seek, step forward/back, replay, loops and phase repetition.
4. Exercise play/pause, speed changes, timeline, phase navigation, annotations, optional holds, camera manual/resume and reset. Exercise SVG icon controls, S independent from K/L, pill-free CC lower-third and caption progress, legend G and × dismissal/recovery, C/A/I, and verify configuration revisions cannot display stale or mixed state. Drag #sidebar by handle using mouse/touch; verify capture cleanup, clamp on resize/orientation/fullscreen, double-click/double-tap and keyboard reset, keyboard movement, reopen position, focus and wheel/pointer isolation without scene orbit/zoom. Verify four-column secondary grid, no fixed toolbar or docked drawer, and native internal scrolling.
5. Verify controls auto-hide during play and reveal on mouse/touch/keyboard; pause/focus accessibility, clean mode, fullscreen entry/exit or honest supported fallback, responsive layouts and reduced-motion behavior. Verify H retains enabled captions at the clean-mode bottom position; E opens a usable 720p modal, supports Esc idle close, progress and cancel.
6. Inspect representative frames and actual playback for visual defects; observe performance and repeat interactions for resource issues. For default supported standalone export studio, exercise a short real export in 16:9 and 9:16; verify codec, decodability, frame count/timing, first/last frames and exact restoration after success/cancel/failure. Inspect pill-free masthead/caption on bright, dark and mixed scenes in live DOM and exported frames; check computed no background/border/box-shadow and no Canvas2D backing rectangle, readable halo and no clipping. Exercise S/M/L/XL (including exact 1.18) and slider endpoints/step; confirm shared --type-scale state, scaled title/caption/labels/card, exact export sc formula and normalized typography parity in 16:9 and 9:16, including clamp and safe areas. Record selected scale, effective sc, output resolution, measured text bounds, screenshots/decoded frames and restoration of sidebar/scale. Verify audio if applicable. If capability unavailable, disclose and do not certify requested export.
7. Review source for dead controls, invalid inputs, race conditions, clock duplication, incorrect dependencies and error states.

Critical vetoes: material technical error, missing essential phase, broken playback or seek restoration, unintended geometric discontinuity, unusable render, nonfunctional essential controls/fullscreen or promised fallback, missing essential icon-first controls or editorial captions, persistent unwanted toolbar, broken sidebar drag/clamp/reset or gesture leakage, pill/box title or caption without explicit override, illegible typography or broken live/export scale parity, coupled visibility toggles, non-removable legend, broken or falsely certified export, incomplete restoration, fabricated evidence, or unverified essential requirement. A score above threshold cannot override a veto. Apply Delegate's separate 9/10 rubric and 3D's 95/100 rubric when applicable. Do not average scores. Report user-excluded or unavailable checks, and do not certify unverified essentials.

## Audit report

ARTIFACT: exact file/revision
MODE: independent or self-review
SCORES: six criterion scores and total /100; applicable additional gates
VERDICT: PASS or FAIL
PROOF: executed checks with expected/observed values, tolerances, screenshots or logs when actually available
DEFECTS: severity, requirement ID, evidence, correction and retest
LIMITATIONS: missing tools, assumptions, unexecuted checks and outstanding defects

Use targeted remediation and re-audit the revised artifact. If blocked, return useful provisional output with actual score/verdict and limitations rather than false certification.

## Stage 2 WebGL phase profiling (mandatory for Three.js animations)

After Stage 1 static/contract checks, profile the exact saved final artifact in a real WebGL-capable browser with the documented launch method. node --check is not runtime evidence. Where authorized and available, use Playwright Chromium; if a local HTTP server cannot be reached and the file is genuinely self-contained, page.set_content(html, wait_until="networkidle") is a diagnostic fallback (not proof of the promised launch method, relative asset resolution or offline operation). For headless software rendering where supported, try --use-gl=angle --use-angle=swiftshader --enable-webgl --ignore-gpu-blocklist; do not disable sandboxing on ordinary hosts. Record actual browser/version, renderer/backend, viewport/DPR, scene complexity, device and timing method; software-rendering numbers are not hardware-GPU benchmarks.

Capture console.error, pageerror, shader compilation and asset errors from initialization through all phases; require zero application/runtime errors (document unrelated browser diagnostics separately). For every active phase, sample at least 10 consecutive distinct seekTo(t) steps strictly inside the phase (or all distinct samples for an extremely short/discrete phase, with reason). Measure update + render submission using a monotonic clock and separately observe actual requestAnimationFrame intervals during normal playback; CPU submission timing is not GPU completion or FPS. Include first entry into every phase and both sides of boundaries, ramp/morph/growth extremes, reverse seek and replay. Report raw samples or trace, median/max, missed frame budget, first-entry latency and timing scope. Default steady-state target is < 16.6 ms per sampled frame on the declared representative target environment for a 60 Hz lab; document any user-approved different target. Over-budget representative samples require remediation/retest or a failed/unverified performance gate; do not pass from averages alone or extrapolate headless software timing to target hardware.

Check stable geometry/material identities and renderer.info.memory/resource counts across repeated seek/replay; inspect that no hot-loop allocation/rebuild churn occurs. Confirm paused dirty-flag gating, controls/damping invalidation, hidden auxiliary canvas draw suppression and immediate redraw on opening. Verify shader pre-warming does not change initial visibility/state, and that first-time overlay appearance has no material hitch. Inspect portrait 390×844 (or user-specified smaller viewport), scientific symbol case and subscripts, toolbar scrolling, legend/telemetry overlap, plus existing 3D Z-fighting and live/export gates. Missing essential runtime proof remains unverified and vetoes PASS; do not bypass user test restrictions or invent browser evidence.
