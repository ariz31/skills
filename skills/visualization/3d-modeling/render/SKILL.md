---
name: render
description: Capture 3D HTML views into geometry-locked photoreal renders.
---

# Render

Use for architectural rendering from a working 3D HTML viewer. This skill captures the authored geometry and turns it into reference-locked visualization; it does not create or redesign the model. Compose bim, 3d, architecture-walkthrough, or architecture-interior upstream only when requested; capture only after freezing the upstream audited viewer, including BIM clash, rebar, clearance and runtime gates. Use ask for unresolved shot/finish choices.

## Workflow

1. **Inspect and confirm.** Identify scene origin, units, bounding box, active layer, camera/controls and required output views. Confirm lighting, materials, context, aspect ratio and release audience. Show **Active Render Preferences**: values, origin (current request, confirmed saved preference, or default) and any unresolved choices. With authorized host memory, save only values the user explicitly confirms for reuse; otherwise use session defaults. Never save paths, images or project details as preferences.
2. **Set up capture.** Follow the [render protocol](references/render-protocol.md). Keep the source read-only; use a disposable copy for a small camera/readiness bridge where needed. Wait for assets, fonts, and settled frames; keep camera projection, geometry and intentional annotation layers unchanged. Supply five distinct shot names/positions/targets unless the user asks for another count.
3. **Capture and inspect.** Check the environment with [capture_html_views.py](scripts/capture_html_views.py) `--check-only`, then use explicit view JSON and a fresh output folder. Hide HUD, update both camera and orbit target, and inspect all PNGs. Blank frames, context loss, console errors, missing assets, and inaccessible WebGL block synthesis. Record source and PNG hashes and exact camera/target settings. For BIM use `--bim-qa` with matching passing runtime evidence; preserve the audited source and layer selection. No BIM gate or render veto is waived by composition. If unavailable, accept clearly labeled user-supplied screenshots and do not claim capture verification.
4. **Render.** Use each accepted viewport as the primary visual reference for the same projection. Request photorealistic materials, light and environment only within the approved brief. Freeze camera, silhouette, openings, floor count, wall/roof edges, structure, furniture and visible MEP alignment. Reject any invented, moved or removed component. When no authorized image generator is available, deliver view captures and one geometry-locked prompt per view; label these as captures and prompts, not rendered images.
5. **Audit and deliver.** Follow the [audit protocol](references/audit-protocol.md). Compare each result to its source at equivalent crop; repair only within the requested budget. Under `max` or `ultra`, share the unified 3-round remediation cap without nesting. Require 95/100 per shot and no veto; Delegate's 9/10 cannot override either. Deliver images with shot mapping, capture/inference limitations, and optional preference recap; no invented geometric certainty or approval.

## Constraints

Use host adapters for tool names. Do not upload anything to outside services without authorization. Require a trusted local viewer, never disable browser sandboxing, and use vendored viewer dependencies. If any shot is blocked, distinguish verified partial evidence from unverified outputs.

- [Antigravity adapter](adapters/antigravity.md)
- [Codex adapter](adapters/codex.md)
- [Gemini Task adapter](adapters/gemini-task.md)
- [Evaluation scenarios](evaluations/SCENARIOS.md)
