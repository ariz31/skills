# Geometry-locked render protocol

Use a trusted local HTML viewer and vendor its assets under the selected asset root. Supply a narrow root containing no unrelated private files. The capture utility runs a fresh Chromium profile, serves files on loopback and permits only that origin. Use an isolated host when handling externally authored code; browser filtering is not a substitute for host isolation.

## Viewer bridge

On a disposable copy, expose `window.__renderCapture = {camera, controls, ready, render}`. Use the actual Three.js camera and controls; `ready` becomes true only after assets compile and the first verified WebGL frame renders; `render()` synchronously draws the current scene. With no controls, the utility calls `camera.lookAt(...target)`. Mark all UI overlays `data-render-hud`; hide overlays without removing canvas ancestors or changing its dimensions. A scene intended to remain visible should not carry this marker. Preserve the aspect ratio; disable camera animation, damping-driven drift, and auto-rotation for the capture copy.

```sh
python3 scripts/capture_html_views.py --check-only
python3 scripts/capture_html_views.py --html viewer.html --views-json views.json --output-dir capture
```

Use a fresh, nonexisting output directory. `--asset-root` optionally allows viewer assets below an ancestor instead of the entry file's parent. `--width`, `--height` and `--timeout` govern the viewport and wait; use `--chromium` to supply an installed executable. The CLI returns nonzero for dependency, viewer, console, network, blank/invalid PNG or output failures. A successful capture still requires visual review and cannot prove photorealism or geometry fidelity.

```json
[
  {"name":"front-three-quarter","position":[8,4,9],"target":[0,1.5,0]},
  {"name":"rear-three-quarter","position":[-8,4,-9],"target":[0,1.5,0]},
  {"name":"entry-eye-level","position":[1,1.6,7],"target":[0,1.5,0]},
  {"name":"interior-wide","position":[-2,1.6,2],"target":[2,1.5,-2]},
  {"name":"detail","position":[2,1.6,3],"target":[1,1.5,2]}
]
```

Coordinates are finite XYZ world units. Scale presets to the inspected model; numbers above are illustrative only. Four presets: exterior paired corners plus entry/wide/detail; interior living/dining/kitchen/bed/detail; site entry/corner/street/elevated/detail; BIM facade/entry/interior/exposed assembly/detail. Choose camera points that do not clip intervening geometry. Match screenshot boundaries, focal length, horizon and vanishing points across the generated shot.

## Prompt and preferences

Maintain a record per shot: source name/hash, fragment or layer selection, camera/target, view file, desired light/time, materials, context, prohibited changes. Prompt: “Use the attached viewport as the exact composition and geometry. Keep all projected edges, count and placement of openings, structure, furniture, grading and crop. Apply [approved finish/light]. Do not add, move, resize, occlude or erase built features.” If supported, use an edge/depth control from the same camera. Retain user-supplied materials as constraints, not unverified product claims. Report Active Render Preferences before generation, including source and whether preferences are session-only.

## BIM-frozen handoff

Before capture, finish the upstream BIM source, rebar continuity/envelope, cross-discipline clash and positive-clearance gates and runtime audit. Preserve `plan_manifest.json` revision/hash, verified structural envelope/MEPF alignment, all authored layer selections and visible elements. Prepare the disposable viewer copy with both actual `__renderCapture` and `__BIM_QA__` bridges and vendored dependencies **before** auditing and freezing that exact copy; never patch its bytes after the audit. Resolve all gate failures before rendering. A structural viewer, coordinated clash clearance or screenshot cannot substitute for an unexecuted upstream domain gate.

```sh
python3 scripts/capture_html_views.py --html frozen-viewer.html --views-json views.json \
  --bim-qa qa/qa_metrics.json --output-dir capture
```

The optional `--bim-qa` flag is required for the BIM-composed workflow. It consumes BIM runtime QA v1 evidence: status PASS, exact `html_sha256`, `vis_after_none` equal to integer zero, no browser errors or violations, a draw-call cap <=850, all five named standard views, before/after capture metrics and matching screenshot hashes/dimensions from the report's directory. It rejects stale, missing, malformed or RUNTIME_UNAVAILABLE evidence. During capture, the actual BIM metrics must remain finite nonnegative integers, show positive draw calls/triangles/visible meshes and satisfy the cap, with unchanged visible mesh count before and after each camera shot and across the selected layer state. The utility records the HTML/report hashes and measured per-shot BIM metrics in `capture.json` and refuses publication if the frozen source or QA report changed. It never switches BIM layers or reauthors geometry: choose the audited layer state in the frozen viewer before capture. Count/hash checks are not proof of geometry equality or independently authenticated evidence; visually compare every shot against the audited viewer and retain verified upstream artifacts, including frozen vendored assets.

A capture without BIM composition retains the existing explicit-camera CLI and checks. If the audited BIM viewer needs a camera/layer/geometry edit or a new capture bridge, treat it as a new revision and rerun the upstream gates before any synthesis. No render review authorizes new placement of structure, reinforcement, lintels, stairs, openings, MEPF or furniture.
