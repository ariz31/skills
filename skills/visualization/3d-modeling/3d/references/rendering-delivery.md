# Rendering, interaction and delivery protocol

## Implementation

Use compatible pinned Three.js core and add-on imports. Prefer a single HTML deliverable with all authored data and code; embed dependencies/assets if offline self-containment is required and permitted. Otherwise disclose exact external assets and loading requirements (internet, local HTTP server, browser support). Avoid mixed versions, unresolved imports, CORS-dependent local paths, unlicensed asset reuse and secrets in HTML.

Configure scene/camera/renderer, color space, appropriate exposure, physically plausible lights/shadows and purposeful environment. Derive camera clipping and fit from model extent; avoid extreme near/far ratios. Resize using actual container dimensions, cap render pixel ratio as appropriate, and handle WebGL initialization/context loss gracefully.

Use material/geometry reuse, instancing for repeats, spatial chunking/LOD for large scenes, and dispose owned obsolete resources without disposing shared live assets. Prefer demand-driven rendering for static models, continuous frames only while needed. Measure actual frame performance when tools allow; report device/browser, resolution and scene complexity rather than asserting a universal FPS.

## Views and controls

Use perspective plus front/top/side/axonometric orthographic views where relevant. Provide fit, reset, orbit, pan, zoom, layer visibility and selection/inspection for complex models. Include meaningful component labels and dimensions, section planes and exploded/isolated modes when useful. Keep original geometry and presentation transforms separate; ensure clipping/visibility state and measurements are consistent. UI must remain usable on desktop and mobile without obscuring critical model content. Avoid adding unrelated features.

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

For metric building scenes start from bounding sphere radius R: near = max(0.05, R * 0.002), far = max(R * 12, 100). Adjust to the actual closest/farthest required viewpoints; never clip required geometry to meet the budget. Aim for far / near <= 10000. Enable logarithmicDepthBuffer on WebGLRenderer when the ratio exceeds 10000, span exceeds 100 m, or thin layered surfaces are present; retain geometry-first separation and test target devices. Orthographic depth uses its own linear clipping range; verify it separately. Custom shaders must support logarithmic-depth chunks or use a verified alternative, and disclose any performance/compatibility tradeoff. Do not claim logarithmic depth resolves identical surfaces.

At building scale start directional/spot shadow normalBias at 0.02–0.05 m and bias at -0.0002 to -0.0005, then tune against contact shadows, acne and peter-panning; these are starting values, not universal constants. Check grazing orbit angles, zoom limits, mobile GPUs and animation extremes.
