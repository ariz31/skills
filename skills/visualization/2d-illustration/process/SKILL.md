---
name: process
description: "Map end-to-end system lifecycles into single-file interactive ISO/ANSI SVG flowcharts with clickable step specs, orthogonal routing and progress tracking. Use @process or /process."
---

# Process

Create an end-to-end, source-grounded lifecycle map. Default to a self-contained interactive SVG HTML artifact. Use explicit commands or substantive process/phase-gate workflow mapping, not motion playback (Animate), geometry (3D), numerical solvers (Sim) or a slide-only request (MSDeck). With Ask, complete intent confirmation before building; Delegate only for multi-system/complex workflows, Review keeps source read-only.

## Workflow
1. Establish scope, actors, start/end, inputs, outputs, evidence and unknowns; distinguish actual behavior from proposed architecture.
2. Build a canonical directed graph with stable IDs, six ISO/ANSI symbol types (terminator, data, process, subprocess, decision, document), labeled branches and explicit exception/recovery paths. Validate references and reachability.
3. Define six-field step specifications: purpose, inputs, outputs, owner, acceptance criteria and failure/recovery. Unknowns remain labeled, never invented.
4. Build one SVG layout, with orthogonal edges and no crossings through nodes; provide pan/zoom/reset, modal, keyboard navigation and progress tracking. Follow the [HTML blueprint](references/html-blueprint.md).
5. Reconcile source steps and graph; exercise decision branches, drag versus tap, modal keyboard/focus, progress and viewport resizing. No decorative nodes that imply extra steps.

## Gate
Accept only if graph completeness, symbol semantics, routing and interaction match the evidence, all essential controls operate and source/assumptions are explicit. If runtime is unavailable, provide HTML with STATIC-CHECKED (RUNTIME UNVERIFIED), not a runtime PASS.

See [evaluation scenarios](evaluations/SCENARIOS.md).

- [antigravity adapter](adapters/antigravity.md)
- [codex adapter](adapters/codex.md)
- [gemini-task adapter](adapters/gemini-task.md)
