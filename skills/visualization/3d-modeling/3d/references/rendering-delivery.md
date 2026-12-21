# Rendering, interaction and delivery protocol

## Implementation

Use compatible pinned Three.js core and add-on imports. Prefer a single HTML deliverable with all authored data and code; embed dependencies/assets if offline self-containment is required and permitted. Otherwise disclose exact external assets and loading requirements (internet, local HTTP server, browser support). Avoid mixed versions, unresolved imports, CORS-dependent local paths, unlicensed asset reuse and secrets in HTML.

Configure scene/camera/renderer, color space, appropriate exposure, physically plausible lights/shadows and purposeful environment. Derive camera clipping and fit from model extent; avoid extreme near/far ratios. Resize using actual container dimensions, cap render pixel ratio as appropriate, and handle WebGL initialization/context loss gracefully.

Use material/geometry reuse, instancing for repeats, spatial chunking/LOD for large scenes, and dispose owned obsolete resources without disposing shared live assets. Prefer demand-driven rendering for static models, continuous frames only while needed. Measure actual frame performance when tools allow; report device/browser, resolution and scene complexity rather than asserting a universal FPS.

## Views and controls

Use perspective plus front/top/side/axonometric orthographic views where relevant. Provide fit, reset, orbit, pan, zoom, layer visibility and selection/inspection for complex models. Include meaningful component labels and dimensions, section planes and exploded/isolated modes when useful. Keep original geometry and presentation transforms separate; ensure clipping/visibility state and measurements are consistent. UI must remain usable on desktop and mobile without obscuring critical model content. Avoid adding unrelated features.

## Default viewport shell (clean HUD)

For standalone interactive 3D viewers, own the default responsive full-bleed canvas (100vw × 100vh, use actual available host dimensions when embedded); no fixed page header. Top-left: a non-interactive single-line uppercase short model/project title pill, truncated gracefully if necessary; no subtitle, dimension blurb or status/count pills. Top-right: one native icon-only controls toggle, `#btn-sidebar`, horizontal sliders icon (BIM may use stacked layers), 40–44 CSS px touch target, no visible Options text. Give it `aria-label="Viewer controls"`, `title="Viewer controls"`, `aria-expanded` linked to the drawer via `aria-controls`, visible keyboard focus and an accent/close-icon open state. Enter/Space activate; Escape closes and restores focus. Keep the closed drawer inert and out of pointer/focus navigation.

Start the movable/collapsible floating controls drawer closed; put layers, lighting, projection, measure, sections, inspector and optional diagnostics inside it. Clamp the panel to the actual viewport; permit internal scrolling and avoid camera gestures starting on controls. Optional compact bottom-center camera presets only when useful: use horizontal scrolling, safe-area clearance (`env(safe-area-inset-bottom)`) and host-widget clearance on small screens; never cover essential geometry or touch input.

No persistent on-canvas WebGL/QA telemetry (Draw Calls, Triangles, FPS, element/rebar/clash counts), status badge pills or desktop mouse-hint bars. Diagnostics stay in an opt-in drawer and/or machine-readable QA hooks; keep essential model annotations, measurements and actionable errors visible as appropriate. Domain skills inherit this shell, adding only their required tools. Explicitly selected Minimalist UI takes precedence for editorial pill-free captions and its type-scale/DOM collision gate; preserve accessibility and domain verification.

## Runtime verification matrix

1. Open exact delivered HTML via the promised launch method; confirm model appears and no fatal console or loading errors.
2. Inspect whole model, technical projections, critical connections and interior/cutaway views as applicable.
3. Exercise all implemented controls; verify state, reset, visibility, measurements and parameter changes.
4. Resize, test small-screen/touch behavior where possible, check text readability and interaction.
5. Inspect resource failures and test offline launch if promised. Check repeated updates and memory/resource disposal where applicable.

If a browser/runtime is unavailable, distinguish static review from runtime tests; never invent proof. If no file tool exists, provide complete code if practical, without a fictitious download.

## Additional implementation checks
Use technically credible PBR material properties, normals, transparency and depth ordering. Preserve camera/selection on routine changes, validate parameter changes and maintain geometry relationships. Separate model data, geometry builders, rendering, interaction and verification; distinguish engineering calculations from visualization. Fullscreen and touch/keyboard controls must function when implemented. No placeholders, fabricated dimensions or inaccessible required assets.

## Depth precision and shadow hygiene

For metric building scenes start from bounding sphere radius R: near = max(0.05, R * 0.002), far = max(R * 12, 100). Adjust to the actual closest/farthest required viewpoints; never clip required geometry to meet the budget. Aim for far / near <= 10000. Set `logarithmicDepthBuffer: false` explicitly when far / near <= 10000 and the scene span is <= 100 m to preserve hardware Early-Z. Outside that envelope, assess logarithmic depth on the actual camera and scene; retain geometry-first separation and test target devices. Orthographic depth uses its own linear clipping range; verify it separately. Custom shaders must support logarithmic-depth chunks or use a verified alternative, and disclose any performance/compatibility tradeoff. Do not claim logarithmic depth resolves identical surfaces.

At building scale start directional/spot shadow normalBias at 0.02–0.05 m and bias at -0.0002 to -0.0005, then tune against contact shadows, acne and peter-panning; these are starting values, not universal constants. Check grazing orbit angles, zoom limits, mobile GPUs and animation extremes.

## Smooth scroll-wheel zoom (anti-spike hygiene)

Single canonical wheel owner on renderer.domElement: capture-phase listener with {passive:false,capture:true}; preventDefault and stopImmediatePropagation to avoid native OrbitControls double zoom. Keep controls.enableZoom enabled and controls.zoomSpeed=0.45 for native two-finger touch pinch. Do not intercept unrelated UI scrolling; ignore wheel while walkthrough active or controls disabled. Reject nonfinite input. Normalize deltaMode 0 pixels, 1 lines ×16, 2 pages ×120; reject other modes. Clamp normalized dy to [-60,+60], then accumulate orbitZoomVel=clamp(orbitZoomVel+dy*0.0014,-0.35,+0.35).

Use bounded finite frame dt; step=orbitZoomVel*min(1,dt*14). Consume step by subtracting it from velocity (snap negligible residual to zero); perspective distance from controls.target scales by exp(step), clamped to minDistance/maxDistance, orthographic zoom by exp(-step), clamped [0.35,6.0] and updateProjectionMatrix. Reject invalid/zero distances and bounds. Preserve view direction; prevent stored velocity at a saturated bound. A single clamped notch from rest integrates at most 0.084 log-distance (~8.8% maximum change in either direction), never snapping to a bound unless already close. Burst accumulation is bounded; monitor real high-frequency trackpads and both directions. Reset orbitZoomVel=0 in flushOrbitDamping and on mode switch, cancel/blur/hidden, reset, preset, disposal; do not apply queued motion when disabled. Restore damping's prior value, avoid duplicate listeners, cancel animation when inactive. Use real wheel event tests (pixel, line, page, burst, touch pinch, perspective and ortho); verify no residual drift after flush.

## Complete enclosed interiors and auto-cutaway

For enclosed architectural rooms model the full perimeter (all four walls where rectangular), complete finished ceiling (coved where intended), openings/entry door and hardware, fixtures/furniture and visible relevant MEP/lighting; use source evidence or label illustrative assumptions, never invent concealed services. Build separate ceiling and designated cutaway-wall groups. setShellVisibility(showCeiling,showCutawayWall) is presentation-only: walkthrough and interior presets (2–6 when present) show both; preset 1 Cutaway/Iso hides them for inspection/Pegman placement; preserve other exterior/structural layers and explicit user choices. For irregular rooms apply the same complete boundary/selected cutaway principle. Keep canonical nominal geometry, measurement/BOM and collisions unchanged, including when render visibility is off. Pegman raycast uses explicit walkable floor targets/level and upward normals, never ceiling/roof/foyer wall. Verify interior 360° enclosure, ceiling lighting, correct cutaway restoration and valid floor drop; no cutaway-only model delivered as a complete room.

## PBR texture contracts and shader pre-warming

A material map, bumpMap, roughnessMap, normalMap or other texture slot must receive a compatible THREE.Texture (or null for an optional absent slot), never a texture bundle wrapper. Agree exact producer/consumer shapes, nested keys, nullability, ownership and disposal before parallel dispatch. Unwrap explicitly and check the selected value's isTexture, including nested values, not just the wrapper. For example:

```js
function resolveTexture(bundle, key, {required = false, allowDirect = false} = {}) {
  if (bundle?.isTexture === true && !allowDirect) {
    throw new TypeError(`Expected texture bundle for slot: ${key}`);
  }
  const value = bundle?.isTexture === true ? bundle : bundle?.[key];
  if (value == null && !required) return null;
  if (value?.isTexture !== true) {
    throw new TypeError(`Invalid texture slot: ${key}`);
  }
  return value;
}
const bumpMap = resolveTexture(textures?.brushedTex, 'bumpMap');
const roughnessMap = resolveTexture(textures?.brushedTex, 'roughnessMap');
```

Allow a direct texture only where the declared slot contract permits it; do not reuse a color map as roughness/bump by default. Validate map-specific color space, channel/UV availability and texture transform; fail required invalid bindings with clear diagnostics. Optional absent slots may be null, malformed non-null slots are errors. Bundle misuse can produce uvundefined shader diagnostics and matrix.elements TypeErrors at render time even when syntax checks pass.

For multi-phase WebGL scenes pre-warm shader variants before playback where feasible. Snapshot visibility externally (e.g. Map keyed by object), temporarily enable the relevant hidden renderable objects and ancestors without changing intended lights/camera/layers, call renderer.compile(scene, camera) or supported awaited compileAsync, and restore all changed visibility in finally, even on failure. Compile distinct shader-defining material/light/texture variants needed by later phases; respect renderer/camera/layer configuration and memory budget. If some variants cannot be pre-warmed, measure first-entry latency and disclose the limitation. Restore canonical initial state and verify actual rendering; compile does not guarantee that all GPU uploads or pipeline costs disappear. Apply Animate's phase profiling for animated scenes.

## Calibrated realism and texture/shadow hygiene

Use neutral-albedo, theme-tintable textures and scene-specific material response: appropriate clearcoat, roughness/metalness, emissive only for actual luminous materials, and controlled reflections for liquids and metals. Light mode must illuminate actual world materials (never bake a dark wall into both themes); use credible fill/sky lighting instead of a pitch-black upper void. Inspect close-up and grazing lighting, not only the default camera.

For realistic water, avoid aligned periodic normal-map UV repeats, excessive per-frame normalScale modulation, zebra-striping and specular bands. Start with calibrated normalScale around 0.22-0.35 (e.g. 0.28/0.22 for two layers), up to supported 8x anisotropy, independent coprime repeats (e.g. 23×37 and 41×67 rotated 0.91 rad), and phase/scale variation; tune for actual scene units, viewing distance and GPU, not universal constants. Inspect moving water in multiple lights/cameras. Keep valid texture slots and stable parameters; do not rebuild textures per frame.

Set castShadow = false on ultra-thin/subpixel wires or cables when they cause aliased deck striping, preserving their geometry and visibility. Adjust shadow.normalBias and shadow.radius for scene scale (0.18 and 3.2 are example starting values in a large bridge scene, not mandatory constants); test terrain acne, contact detachment and loss of meaningful shadows. Prefer physical grounding/contact and correctly fitted shadow camera over indiscriminate bias.

Pre-warm relevant shader variants only during startup or explicit revision initialization; require zero renderer.compile()/compileAsync calls in the active render loop. Snapshot/restore visibility and verify first-entry latency. Measure draw calls and reuse instancing/shared buffers/appropriate LOD without sacrificing essential fidelity. For paused or static scenes use a dirty-render scheduler: render on changes (camera, resize, labels, theme, geometry or input/damping), cancel pending RAF when settled and record zero idle frames during a measured clean window; resume only when dirty or playing.

Provide a dedicated true horizontal orthographic engineering inspection preset when relevant: target actual engineering section/profile, with independent fit/zoom and camera bounds that show the full water column, foundations and subsurface/bedrock continuity. No arbitrary perspective squeeze masquerading as orthographic. Preserve nominal dimensions; test clipping, both aspects and restoration to presentation camera.

## Scale-adaptive performance tiering

Count source mesh objects after assembly and before batching. Apply the tier consistently at initialization. Reassess after committed edits using the source count, and preserve stable object IDs and interaction state when rebuilding.

- Baseline: apply the Early-Z clipping rule above. Set `renderer.shadowMap.autoUpdate = false` and invalidate via `needsUpdate = true` on boot and changes to lighting, cutaway, disciplines, geometry or layers. Hide zero-intensity lights. Exclude dense foliage instances from general raycasts, update HUD DOM only on changes and suspend rendering while hidden or idle. Resume on interaction, animation or invalidation.
- Compact, fewer than 500 meshes: 512×512 procedural PBR canvases, baseline DPR capped at 1.5 and up to six active point lights, full-rate ambient animation and physical materials for genuine transmission, clearcoat or sheen. Only with measured need, compact projects may retain the former DPR ceiling of 2 or lighting ceiling of eight; record justification and the matching scoped exception when using the BIM static gate.
- Large, 500 or more meshes: cap DPR at 1.5 and use 256×256 procedural textures with proportionally scaled drawing. Batch only compatible static meshes after assembly by visibility root, material, discipline tags, shadow flags, render order, vertex attributes and inspect ID. Preserve world transforms, bounds, material groups, layer toggles and selection mappings. Keep edited, animated, independently toggled or incompatible geometry separate. Use at most one fill point light per storey and at most six active fills for large multi-room interiors. Use standard materials for simple glass and unlit materials for discipline ghosts. Raycast walkable surfaces first for navigation. Disable shadow casting on vertex-animated meshes and update decorative animation every second to fourth frame using elapsed time. Remove backdrop blur over live WebGL.

### WebGL compositor, lights, HUD and segment budgets

Never overlay live WebGL with nonzero CSS `backdrop-filter: blur(...)`, including vendor-prefixed or JS-assigned blur. Use opaque/translucent solid UI surfaces without compositor blur. Disable visibility on all zero-intensity point lights (including those reached via presets); count live enabled points at runtime rather than relying on static constructor counts. Prefer directional/environment lighting and keep the default active point-light budget at six. Use `MeshStandardMaterial` for plain non-transmissive glazing; reserve `MeshPhysicalMaterial` for needed transmission, clearcoat or sheen, and document measured exceptions. Keep Early-Z unless evidence justifies a depth exception.

Make `syncUI()` dirty-flag/state-hash driven; update the HUD DOM only when displayed state changes, not on every animation frame. Verify actual dirty updates and responsiveness after theme, selection, preset and inspection changes. Use 8-12 radial segments for small MEPF pipes/conduits/clamps and 16-24 for hero tanks/columns/arches; treat the upper bounds as caps, not substitutes for geometry validation. Verify silhouette and physical fit at required close-ups. Treat BIM static findings as one input, never a substitute for measured browser/runtime evidence.

On rebuild, dispose only unshared retired geometries, materials, textures and render targets. Audit at 499 and 500 meshes and record source mesh count, tier, DPR, texture size, light count and draw calls. Inspect identical camera views and exercise toggles, picking, editing and walking after batching. Keep required geometry and visual features in both tiers.

## Single-flight `requestAnimationFrame` loop & drag anti-lag hygiene

Demand-driven render loops paired with `OrbitControls` damping (`controls.addEventListener('change', requestRender)`) are vulnerable to an exponential **`2^N` `requestAnimationFrame` fork bomb**: if `tick()` clears `rafId = null` at entry, calls `controls.update()` (which synchronously fires `'change'` -> `requestRender()` -> schedules rAF #1), and then calls `requestAnimationFrame(tick)` again at the end of `tick()` without checking `!rafId`, each frame doubles the number of concurrent `tick()` loops and locks up the browser regardless of GPU speed.

Enforce all four rules in every interactive viewer:
1. **Single-flight `inTick` + `!rafId` guard:** Track `let inTick = false`. Inside `requestRender()`, always set `needsRender = true`, and call `rafId = requestAnimationFrame(tick)` **only** when `!inTick && !rafId && !document.hidden`. Inside `tick()`, set `inTick = true` at entry, reset `needsRender = false` before control updates so change events retain demand, release `inTick` in finally, and schedule at most **one** follow-up frame via `if ((keepGoing || needsRender) && !rafId && !document.hidden) rafId = requestAnimationFrame(tick)`.
2. **Never degrade PBR quality to mask scheduler/event lag:** Keep `MeshStandardMaterial` + procedural PBR maps + baked `PMREMGenerator` studio IBL + frozen `PCFSoftShadowMap` (`shadowMap.autoUpdate = false`); instead collapse draw calls with PBR vertex-color batching (`MeshStandardMaterial({ vertexColors: true })` per roughness/metalness tier) and fix loop/event bugs first.
3. **Avoid mid-drag framebuffer reallocations & no-op shadow rebuilds:** Do not toggle `renderer.setPixelRatio(...)` inside `tick()` during active drag (causes WebGL backbuffer reallocation stalls). Guard `setLayer()`, `setPreset()`, and `setSectionCut()` so unchanged visibility/clipping states never trigger redundant scene traversals or `shadowMap.needsUpdate = true`.
4. **Zero-allocation tick:** Pre-allocate scratch `THREE.Vector3` instances outside `tick()` so active orbiting/zooming produces zero per-frame GC churn.

Enforce exception-safe re-entrancy inside `tick()` using `try { ... } finally { inTick = false; }` so synchronous OrbitControls `change` events only mark demand. Use the same lock while flushing damping: otherwise `controls.update()` can schedule a new frame after cancellation. One viewer owns one scheduler; no separate animation loop may also render it.

```js
let rafId = 0;
let inTick = false;
let needsRender = false;
let disposed = false;
let contextLost = false;
let prevTime = null;

function canRender() {
  return !disposed && !contextLost && !document.hidden;
}

function requestRender() {
  if (!canRender()) return;
  needsRender = true;
  if (!rafId && !inTick) rafId = requestAnimationFrame(tick);
}

function cancelDemandFrame() {
  if (rafId) cancelAnimationFrame(rafId);
  rafId = 0;
  needsRender = false;
  prevTime = null;
}

function flushOrbitDamping() {
  cancelDemandFrame();
  const previousLock = inTick;
  const previousDamping = controls.enableDamping;
  inTick = true;
  try {
    controls.enableDamping = false;
    controls.update();
  } finally {
    controls.enableDamping = previousDamping;
    needsRender = false;
    inTick = previousLock;
  }
}

function tick(now) {
  rafId = 0;
  if (!canRender()) return;
  inTick = true;
  needsRender = false;
  try {
    const dt = prevTime === null ? 1 / 60 :
      Math.min(0.05, Math.max(0.001, (now - prevTime) / 1000));
    prevTime = now;
    const zoomActive = applySmoothZoom(dt);
    const orbitChanged = controls.update();
    if (!canRender()) return;
    renderer.render(scene, activeCamera);
    if (zoomActive || orbitChanged) needsRender = true;
  } finally {
    inTick = false;
  }
  if (needsRender && !rafId && canRender()) rafId = requestAnimationFrame(tick);
}
```

Wire `controls.change` to `requestRender()`. On visibility hide, context loss, and disposal call `cancelDemandFrame()`, setting `contextLost = true` or `disposed = true` respectively before cancellation. On visibility restore or successfully rebuilt WebGL context (clear `contextLost` only after recovery), request one frame; on disposal remove all listeners. For resize or user input, use `requestRender()`; reset must also clear smooth zoom/inertia, flush damping before restoring the camera, restore all defaults in a guarded transaction, then request exactly one frame. A rendering exception is not a reason to retry blindly; report it, leave the lock released, and let a later valid action request a frame.

## Mandatory studio IBL and procedural PBR baseline

Metallic (`metalness >= 0.3`) and reflective/glazed (`MeshPhysicalMaterial`, clearcoat, or low-roughness) materials render flat or dark under direct lights alone because PBR metals derive primary luminance from environment reflections. Whenever a scene includes metallic, glazed, or architectural/mechanical PBR surfaces, initialize a lightweight studio IBL environment via `PMREMGenerator` and `RoomEnvironment` (pinned to the same Three.js release), paired with a graceful hemisphere + directional fallback lighting rig:

```js
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

let envRT = null;
const pmremGenerator = new THREE.PMREMGenerator(renderer);
let roomEnv = null;
try {
  roomEnv = new RoomEnvironment();
  envRT = pmremGenerator.fromScene(roomEnv, 0.04);
  scene.environment = envRT.texture;
  if ('environmentIntensity' in scene) scene.environmentIntensity = 0.85; // tune 0.6–1.0
} finally {
  roomEnv?.dispose();
  pmremGenerator.dispose();
}
// On scene teardown: if (scene.environment === envRT?.texture) scene.environment = null;
// envRT?.dispose(); envRT = null;
```

Install the environment once per renderer/scene lifecycle, not per frame. Use try/finally for room and generator disposal even on setup failure; retain the render target until teardown. Pin/vendor Three.js core and addons with no external HDRI or runtime network requests. If IBL cannot be initialized, use the readable hemisphere/directional fallback and disclose the failed IBL gate, never certify reflective realism from fallback alone.

For architectural, structural, or mechanical surfaces (concrete, brushed steel, machined metal, timber), avoid flat untextured solid colors where subtle grain improves legibility. Generate lightweight procedural `<canvas>` textures (`THREE.CanvasTexture`, 256×256–512×512) for `bumpMap` and/or `roughnessMap` (`NoColorSpace` for data maps, `SRGBColorSpace` for albedo maps, `RepeatWrapping` scaled to SI meters), pass through `resolveTexture`, and dispose generated textures on teardown. Reuse materials and cache maps by material class; use deterministic seeded texture generation rather than random frame updates.

## Unrestricted polar orbit and viewport-safe 2D callouts

Do not clamp `controls.maxPolarAngle` below `Math.PI * 0.5` (such as `0.495 * Math.PI`) whenever a model exposes underside, soffit, girder-bottom, bearing, undercarriage, or sub-grade inspection targets or presets. Set `controls.maxPolarAngle = Math.PI * 0.98` (and `minPolarAngle = 0.02`) so users and underside presets orbit smoothly below the horizon without snapping back above grade. Restrict `maxPolarAngle` near `Math.PI * 0.495` only for flat-terrain exterior scenes with no underside geometry or presets.

When projecting 3D anchors to 2D HTML dimension labels or callouts:
1. Hide anchors behind the camera (camera-space z >= 0) or outside depth clip (`projected.z > 1` or `projected.z < -1`); handle nonfinite projected coordinates.
2. Read live HUD/sidebar bounding rects (`getBoundingClientRect()`) and viewport margins on layout/resize, then clamp or offset screen coordinates (or hide occluded callouts cleanly) accounting for the entire measured label box, so labels never clip behind open control panels, headers, or mobile sheets.

## Canonical click-to-inspect, ancestor visibility, and complete reset

When raycasting interactive components for inspection:
- **Full-ancestor visibility:** Never check `hit.object.visible` alone—a child mesh stays `visible === true` when its parent layer or cutaway group is hidden. Filter hits with a canonical ancestor walk:
  ```js
  function isObjectVisible(obj) {
    let cur = obj;
    while (cur) {
      if (!cur.visible) return false;
      cur = cur.parent;
    }
    return true;
  }
  ```
- **Leak-free selection highlight:** Never call `mesh.material.clone()` on every click without tracking and disposing the clone. Use a single shared highlight material (or reusable `EdgesGeometry` / emissive-tint pool) and restore the exact original `material` reference on deselect or reset.
- **Complete Reset:** A "Reset" or "Reset All" control must atomically restore default camera preset and target, default projection (Perspective), all layer toggles enabled, default cutaway/section state, all explode axes collapsed to `0`, active selection cleared, and `flushOrbitDamping()` invoked before restoring the final camera so zero residual orbit velocity persists. Clear custom smooth zoom and drag state too; request one final frame after restoring the defaults.

## ES module and revision identity

When loading remote ES modules, map `three` and `three/addons/` in a single `<script type="importmap">` before any module script, pin both to the same release and verify resolved imports and browser startup. Offline deliverables must embed or bundle verified dependencies; no network-only fallback claimed offline. For revisions, load the exact current source and canonical model; do not rebuild from a summary or screenshot unless explicitly requested. Preserve stable IDs, controls, camera and geometry while applying only the requested change. Compose bim for discipline data and render for downstream captures as appropriate.


## BIM layer and frozen render handoff

BIM owns the twelve discipline layers and exclusive X-ray modes when composed. Keep every modeled mesh (including caps, hardware, lintel trim, rebar batches and transparent ghosts) in its owning layer; do not leave renderable geometry outside that ownership graph. After toggling all layers off require the actual runtime count of effectively visible scene meshes, including ancestor visibility, to satisfy `vis_after_none === 0`. Restore prior state/camera after the probe and verify independent toggles and each applicable X-ray preset on the exact artifact; an asserted counter without traversal is not proof. This gate does not waive 3D's own scheduler, PBR, performance or Z-fighting obligations.

For Render handoff freeze and identify the audited viewer source/revision, source-linked nominal geometry, viewport and camera projection/target/pose. Downstream capture may alter presentation and lighting as requested but not silhouette, dimensions, openings, connected surfaces or structural/MEPF envelopes. If geometry changes, repeat owning skill and BIM audits on the new revision before capturing. Keep source HTML read-only while capturing.

### Software rendering and zero-draw-call realism

Use an explicit `isHeadlessSoftwareRenderer` capability probe (for example a verified SwiftShader renderer or the test harness's declared software mode), not the user-agent alone. Suspend decorative ambient loops in that mode or when hidden; retain deterministic required animations, user input, the demand-frame scheduler and evidence hooks. Report an unverified renderer rather than assuming hardware.

Prefer zero incremental draw calls: existing material/lighting tuning first, then baked atlas or emissive detail on existing faces, then reuse/batch/instance only when geometry is required. Measure baseline and candidate under the same scene and camera; retain geometry, contrast and correctness gates. Clone shared textures before per-instance offset/repeat/rotation/wrap edits; preserve shared source bytes and dispose only owned clones. Pin emissive UVs to the intended atlas tile with padding, explicit UV channel, and visual edge/bleed checks. Before launching a Python builder, syntax-check changed builders with `ast.parse`, or run `python3 -m py_compile` with `PYTHONPYCACHEPREFIX` set to a temporary directory outside the artifact/source tree.
