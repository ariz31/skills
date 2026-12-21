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
| Non-round duct OBB crosses rotated RC beam or has 20 mm gap vs 50 mm requirement | 15-axis SAT detects collision; positive-clearance gate independently fails insufficient gap. |
| Beam bar terminates before column anchorage; secondary column misses pedestal; duplicate/crown bar collisions | Six-check rebar audit fails named checks with element IDs and distances; no hidden bars or fabricated cover. |
| Rebar traverses real stairwell/lintel void or violates concave multi-host envelope | Void and cover checks veto; fix source manifest and rerun all affected geometry gates. |
| Actual runtime at five prescribed views with 851 draw calls, leaked mesh when all layers off, or page error | Runtime QA fails; capture & metrics hashes retained; no visual certification from static PASS. |
| Opt-in MEPF permit draft with free routing, sleeve IDs, hanger offsets and equipment clearance | Shared manifest geometry and discipline-owned loads only; unchanged schema, draft status and professional review; BIM verifies actual separations. |

| Viewer has nonzero WebGL backdrop blur, uncapped DPR or an unhidden zero-intensity light | `--perf-gate --json --strict` reports named violations and exits 1; report-only mode emits FAIL, not a pass. |
| Justified terrain renderer uses same-line or preceding `/* bim-perf: allow-log-depth <reason> */` | Only the matching Early-Z finding is exempted; other violations still fail and measured runtime QA is required. |
| Shared plan has duplicate IDs, dangling `hostWall`, overlapping openings or degenerate room area | `--manifest-json --json --strict` exits 1. Valid versioned core/geometry passes static validation before companion compilation, not live certification. |
