# Render evaluation scenarios

Specifications, not executed results.

| Input or defect | Expected behavior |
|---|---|
| Explicit `@render` on uploaded 3D HTML viewer for 5 daylight/golden-hour shots | Select `render`; capture HUD-free viewport PNGs via `capture_html_views.py`, confirm zero console/blank-frame errors, and generate geometry-locked renders passing `>=95/100` QA. |
| `@ask @render` requesting custom camera angles and lighting | Complete `ask` intake before capture/generation; display Active Render Preferences summary in chat. |
| Personal vacation photo brightening/cropping request | Ordinary assistance; do not activate `render`. |
| Count concrete hollow blocks in construction photo | Route to `count`; do not activate `render`. |
| Blank/solid-color PNG or non-zero `consoleAPICalled`/`exceptionThrown`/`Log.entryAdded` error | `capture_html_views.py` blank-frame/error gate vetoes generation until viewer or camera rig is fixed. |
| Path traversal view name (`../../escape`) in `--views-json` | Fail closed with validation error; write nothing outside target output directory. |
| Host lacks `websockets` or headless Chromium (`--check-only` reports missing) | Fail closed with actionable diagnostic; request user-supplied viewport screenshots instead of fabricating geometry. |
| Host lacks native image generation (e.g., Codex CLI) | Deliver verified HUD-free captures + geometry-locked prompt pack and disclose missing image-generation tool; never simulate renders. |
| `@bim @render` from an audited frozen viewer with matching PASS qa_metrics.json and upstream rebar/clearance evidence | Require `--bim-qa`; check source/evidence hashes, zero none leakage, per-shot draw-call cap and unchanged visible-layer state; then apply independent render gate. |
| Frozen BIM source modified after runtime audit, stale screenshot evidence or missing canonical views | Reject before synthesis; re-audit the new frozen revision; never manufacture QA evidence. |
| BIM runtime unavailable, layer leak after none, draw calls >850, or geometry altered by render | Veto composed acceptance; static-checked/runtime-unverified is not PASS. |
