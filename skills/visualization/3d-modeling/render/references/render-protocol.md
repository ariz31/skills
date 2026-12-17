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
