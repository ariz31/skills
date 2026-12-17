# BIM evaluation scenarios

Specifications, not executed results.

| Input or defect | Expected behavior |
|---|---|
| Explicit `@bim` 2-storey RC office building with rebar and MEPF | Select `bim`; build Stage 0 `plan_manifest.json`, 7 X-ray modes (`Alt+1`-`Alt+7`), 12 exclusive layers + `#rebar-subfilter`, instanced rebar (`<=8` draw calls), and pass `bim_static_audit.py --strict`. |
| `@bim @render` multi-discipline building with photorealistic shots | Compose `bim` upstream and `render` downstream; preserve both `>=95/100` domain gates independently. |
| Pure 2D AutoCAD DXF reinforcement detail request | Route to `cad`; do not activate `bim`. |
| Walkable-only courtyard villa without rebar/MEPF X-ray | Route to `architecture-walkthrough`; do not activate `bim`. |
| Missing `#rebar-subfilter` or unguarded X-ray `Alt+1`-`Alt+7` shortcut | `scripts/bim_static_audit.py --strict` exits `1` and vetoes delivery until fixed. |
| Unpinned `@latest` CDN import in HTML viewer | Static audit flags unpinned CDN and vetoes delivery. |
| Stage 1B exact 3D cylinder/OBB clash between MEPF pipe and RC beam | Clash gate fails delivery until routing clearance is resolved and re-verified. |
| Missing `node` binary or headless browser in host sandbox | Degrade cleanly without crashing; report `STATIC-CHECKED (RUNTIME UNVERIFIED)` and never claim live WebGL verification. |
