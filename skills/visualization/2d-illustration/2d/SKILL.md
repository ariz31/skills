---
name: 2d
description: Interactive parametric SVG/Canvas models, schematics and plans with a 95/100 gate.
---

# 2D

Create source-grounded interactive parametric 2D models, cross-sections, schematics and plans as one HTML file by default. Activate for @2d, /2d, $2d or explicit interactive 2D modeling; not ordinary dimensional questions or CAD drafting. Confirm geometry, units, scope, scale and unknowns; distinguish schematic from dimensionally exact geometry.

## Workflow

1. Establish one right-handed Y-up SI world frame, stable component IDs and canonical geometry/dimensions. Use pure inverse worldToScreen/screenToWorld transforms; verify round trips and scale bar within 2%. Follow [geometry protocol](references/geometry-protocol.md).
2. Choose SVG for crisp vectors, Canvas 2D for over 1500 dynamic primitives or high frame rate, hybrid Canvas plus SVG HUD for dense fields with precise labels. Enforce eight deterministic layers, readable labels, collision-free dimensions and safe viewport insets.
3. Implement pan, pointer-centered zoom with bounded deltas, reset, parameter validation, resize, accessible touch/keyboard controls and single-file inline assets. Follow [rendering and delivery](references/rendering-delivery.md).
4. Compose with structural for validated design snapshots, sim for numerical state, animate for the timeline and audio for authorized narration. Never duplicate solvers or clocks. Implement mount, resize, activate, deactivate, reset, dispose, renderAt(state,t) and drawFrameToCanvas(ctx,w,h,state,t).
5. Generate the layout manifest, run the [layout auditor](scripts/layout_2d_audit.py), verify browser interactions and exported frames, and apply the [audit protocol](references/audit-protocol.md).

## Gate

Require 95/100 plus no critical veto: incorrect geometry or scale, wrong units, missing components, label overlap, out-of-bounds content, layer inversion, broken controls or export, fabricated evidence. Missing runtime evidence is not a pass. Check desktop/mobile, resize and parameter changes. Report STATIC ONLY when browser verification is unavailable.

See [evaluation scenarios](evaluations/SCENARIOS.md).

- [Gemini Task adapter](adapters/gemini-task.md)
- [Codex adapter](adapters/codex.md)
- [Antigravity adapter](adapters/antigravity.md)
