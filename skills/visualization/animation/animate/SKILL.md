---
name: animate
description: Deterministic technical animations with dual framing, Dark/Light themes, leader labels, focus dimming, export and a 95/100 gate.
---

# Animate

Create working phase-based animation, default one interactive HTML file paused on the first meaningful frame. Honor explicit formats. Activate for @animate, /animate or contextual creation/refinement of motion, mechanism, process, time-lapse and simulations, not informational or incidental mentions.

## 1. Preflight and composition
Delegate is required for ≥5 phases, any 3D/Three.js animation, physics/data-driven simulation or parameter recomputation, custom multi-panel UI, audio synchronization, video/GIF export, or explicit `@delegate`/`@max` composition. For simple single-component illustrative 2D CSS/SVG/Canvas with ≤4 phases and no solver, Delegate is optional; a single-agent fast path is allowed. Select `3d` whenever 3D modeling/rendering is required.
Finish Ask's Intent Check first if selected. Detect actual workspace, worker, browser, file and export tools. Use [Gemini Task adapter](adapters/gemini-task.md) when applicable; unavailable required dependencies block certification.

## 2. Technical contract
Identify subject, audience, source evidence, units, dimensions, equations, scope, interactions, duration and phases. Distinguish physics-based, data-driven and illustrative motion; label assumptions, schematic/exaggerated behavior. Choose Three.js for 3D, 2d for SVG/Canvas, CSS for simple motion. Define storyboard with stable IDs, phase boundaries, initial/final states, rationale, events, camera, annotations, transitions, duration and criteria. Separate physical and presentation time; adapt durations without filler. Load [motion physics](references/motion-physics.md).

Sim owns physical state and numerical integration when coupled; Animate owns playback and annotations without re-integrating physics.

## 3. Execution mode and delegation
Apply the conditional criteria in §1. When Delegate is active, use its worker contracts and shared board; freeze units, geometry IDs, interfaces, phase boundaries, state model, sources, output and gates. Partition 2-6 roles; use Builder → Challenger → Fixer for coupled work; preserve verified slices.

## 4. Deterministic architecture
Separate simulation, timeline, geometry, rendering, presentation, playback and configuration. Use one canonical state and timeline per immutable revision. Seek/replay/reverse/loop must reproduce state. Keep physical time independent of playback/render cadence, forbid cinematic easing of equations, and follow [timeline engine](references/timeline-engine.md) for continuity, sampling and revision handling.

## 5. Presentation and playback
Use the [presentation UI](references/presentation-ui.md) and [rendering/performance](references/rendering-performance.md) contracts. Default full-bleed shell, pill-free title/captions, icon-first transport, movable sidebar, --type-scale parity and Video Export Studio where capable. Verify drag/camera/sidebar isolation, paused labels, snap updates, zero idle frames and responsive accessible playback, starting paused/silent. Keep annotations, frame/theme, solveLeaderLabels, phaseFocusEnabled and typography synchronized with export; preserve camera override/reset and honor reduced motion.

## 6. Deliver
One verified HTML file by default; disclose pinned dependencies and offline/server needs. No dead controls. Built-in export capability by default where supported, but generate a separate video/GIF only when requested; verify real codec, timing, playability and full state restoration. Disclose unavailable export. Audio opt-in, synchronized. Report instructions, assumptions, verdict and gaps.

## 7. Audit
Mandatory [audit protocol](references/audit-protocol.md): Animate ≥95/100; Delegate ≥9/10 only when active; 3D ≥95/100 when active. No averaging. Verify equations, phase coverage/continuity, reproducible state, rendered playback, parameter revisions, speed independence, controls, fullscreen, mobile and performance. Veto incorrect physics, missing phases, broken seek/restoration, discontinuities, inaccessible controls, missing minimalist shell, nonfunctional movable sidebar, pill/box captions, unreadable text, broken typography/overlay/layout/theme/labels/focus/export parity or fabricated proof. When composed under `max`, share its unified 3-round outer remediation cap (no separate nested retry budget); at exhaustion or a hard blocker, deliver verified partial results with a Gap Report.

## Embedded/audit-only
Shell owns stage/navigation/global fullscreen/focus; Animate owns local timeline/playback. Implement mount/resize/activate/deactivate/reset/dispose, pause inactive rendering, synchronize shell steps and avoid competing handlers. Verify integrated candidate. Audit-only is read-only.


- [Antigravity adapter](adapters/antigravity.md)
- [Codex adapter](adapters/codex.md)

When explicitly selected, `audio` adds natural narration, procedural SFX and synchronized export without changing this skill's domain or verification gates.

See [evaluation scenarios](evaluations/SCENARIOS.md).
