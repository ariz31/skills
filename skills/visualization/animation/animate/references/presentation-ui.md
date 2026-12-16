# Minimal animation interface and presentation protocol

## Canvas-first design

Reserve most of the viewport for the subject. Use a pill-free editorial lower-third rather than generic step pills; put configuration, phase list, details and explanation in collapsible panels. No blocking startup overlays or permanently large sidebars. Ensure initial camera/view fits important content. Design a consistent technical, realistic or educational visual language appropriate to the request. Offer mode switching only if useful and fully implemented.

Default paused at the first meaningful frame, silent, non-looping; autoplay, looping, phase repetition and optional event holds are configurable. Minimal overlay contains play/pause, replay, timeline with current/total time, previous/next phase, speed, frame steps, fullscreen and controls/menu access. Secondary controls live in the closed-by-default movable sidebar defined below. Timeline and phase indicators must reflect actual state. Allow context-appropriate speed range with 1x default.

## Visibility behavior

Implement distinct paused, playing-visible, playing-hidden and clean-presentation states. Inactivity during playback may hide controls after a short configurable timeout (e.g. 2–3 seconds). Do not hide while paused, hovered, focused, dragging, interacting with a menu or when an error/required action needs attention. Pointer movement, touch tap, keyboard focus or a documented keyboard shortcut reveals controls; touch must not depend on hover. Clean mode hides nonessential chrome, while independently enabled editorial captions stay visible; provide a discoverable exit/reveal mechanism. Explicit hide-all remains a distinct user action. Escape exits native fullscreen through browser behavior or leaves clean/viewport mode; restore focus appropriately. A hidden control must not intercept scene gestures or become an invisible keyboard focus trap.

Native fullscreen targets the containing presentation element, including controls. Request only on user gesture; handle rejection, fullscreenchange and external exit; resize correctly. If unavailable, offer clearly labeled viewport-maximized mode, not a false fullscreen indicator. Maintain playback time and camera during transitions. Make fullscreen controls reachable from mouse, touch and keyboard.

## Annotation and camera

Bind labels, callouts, quantities and phase explanations to timeline and physical state, not independent timers. Give important units and scale indicators. Use readable fonts, contrast, responsive placement and collision avoidance. Hide-all removes annotations without changing model state. Keep essential safety or scale disclosures accessible in information panel even when annotations are off.

For spatial scenes, define phase-specific camera target, framing and optional interpolated path; prevent clipping and disorientation. A deliberate manual orbit/pan/zoom or viewport override suspends auto-camera for the current beat until explicitly resumed, reset or a cross-beat jump. Within-beat seeks preserve manual state; moving across a beat boundary releases it and fits the new beat. Use reduced-motion preference to suppress cinematic travel/easing, keep necessary physical motion manually controllable, and avoid forced autoplay. Provide keyboard-operable controls with visible focus, meaningful labels, touch-friendly targets and sensible mobile safe-area spacing.

Verify desktop/mobile portrait and landscape, narrow screens, fullscreen entry/exit/fallback, reveal/hide from each input method, pause/focus behavior, keyboard navigation, annotation toggle, camera override/resume and configuration panel usability.

Use purposeful context-dependent transitions; do not add decorative motion that reduces comprehension. Follow [rendering and performance](rendering-performance.md).

## Minimalist full-bleed viewport shell

Use compact icon-first inline SVG, no external icon dependency. Default standalone viewport shows only these four UI elements over the scene (essential safety/error notices and explicitly requested telemetry are exceptions). Preserve native focus, accessible names, tooltips, aria-pressed/expanded, touch targets and shortcut help. Do not duplicate shell controls in embedded mode.

| Element | Selector | Startup and contract |
|---|---|---|
| Architectural masthead | #floating-title | Top-left, visible, pointer-events:none; pill-free |
| Hamburger | #btn-sidebar | Sole top-right icon, 40×40 CSS px, aria-expanded=false; I toggles sidebar |
| Transport | #playback-bar | Bottom-center; full icon-first play/pause (Space), replay, previous/next phase, scrub/time, speed, ±1 frame, loop, clean mode (H), fullscreen (F) |
| Editorial lower-third | #step-caption-popup | Visible by default, pill-free, CC/K toggles; title-only stage data |

Start paused, silent, non-looping; stepsHidden=true, legendVisible=false, captionsEnabled=true, #sidebar.closed. Hide optional spatial labels at startup unless requested or essential, so they do not defeat the four-element default. Keep the steps card and legend independently available. Explicitly requested startup telemetry may override the corresponding default only. Layout must keep controls within safe areas and adapt at narrow/portrait widths; retain access to all transport actions via compact responsive layout rather than clipping.

## Floating movable sidebar

#sidebar is a floating 332 CSS px panel, max-width:calc(100vw - 28px), bounded height with internal scroll. Place a dedicated .sidebar-drag-handle and 4-column .tool-icon-grid containing the seven secondary icons K/S/L/G/C/A/E (unsupported features omitted or disabled with explanation). Include Typography Size, Storyboard, Parameters, Camera Presets, Display Options and Engineering Basis. No permanent top-right multi-icon bar or static inspector drawer. I and #btn-sidebar share open state; closed panel is inert and inaccessible to pointer/focus, with focus restored to its opener.

Drag via pointer capture on .sidebar-drag-handle only; use pointerId, start coordinates and current panel rect. Clamp the entire panel within the current viewport/container safe bounds (14 px inset when feasible) during drag, resize, orientation change and fullscreen transitions; constrain max-height/width before clamping and handle a smaller available viewport. Release capture and clear state on pointerup, pointercancel, lostpointercapture, blur, visibility change and close/dispose. Double-click/double-tap the handle invokes resetSidebarPosition() to a clamped default; expose an accessible keyboard reset and keyboard move alternative. Avoid accidental reset on actual drag; do not drag on interactive child controls. Preserve position when closing/reopening and reset on explicit request.

Isolate sidebar pointerdown and wheel propagation from the scene; stopPropagation at the sidebar, preserve native scrolling and input editing, and ensure scene-level capture handlers ignore UI-originated events (event.composedPath or equivalent). Touch drag handle uses touch-action:none; ordinary sidebar content retains scrolling. No orbit/zoom/scene selection or stuck gestures from panel interactions. Prevent duplicate listeners across mounts; clean up on disposal.

| Control | Icon | Key | Independent state/behavior |
|---|---|---|---|
| Editorial captions | CC | K | body.captions-hidden; toggles live lower-third only |
| Hide Steps | Card/slashed card | S | body.steps-hidden hides #phase-card and detailed phase ticks, not transport, CC or labels |
| Scene labels | Pin/tag | L | Independent projected spatial-callout visibility |
| Domain legend | Stacked layers | G | body.legend-hidden; inline accessible × dismisses same state; restore from sidebar |
| Cutaway/camera | Cutaway/camera | C | Reversible cutaway where applicable, otherwise camera presets/override; label actual behavior |
| Auto-camera | Camera/motion | A | Toggle auto-camera; manual override persists until explicit resume, never change physical time; optional scene effects remain separate settings |
| Export Studio | Film/download | E | #export-modal.open, Esc closes when idle |
| Clean mode | Eye-off | H | Transport control; body.clean-mode hides nonessential chrome, keeps enabled captions and compact exit |
| Sidebar | Hamburger | I | #sidebar.closed; toggles movable inspector, not a docked drawer |

Bind icons and shortcuts to the same authoritative state. Ignore shortcuts in editable fields/dialogs or with conflicting modifiers; do not steal browser shortcuts. Legend is compact, optional, dismissible and independent from steps, captions and labels. Clean mode moves enabled captions to bottom 24–26 CSS px plus safe area without forcing CC on; hide-all remains explicit. Keep native fullscreen, focus recovery and pause-state behavior from the visibility protocol.

## Pill-free architectural typography

Both #floating-title and #step-caption-popup must use background:none; border:none; box-shadow:none (including pseudo-element wrapper fills); no solid/frosted rounded pill, plaque, background rectangle or decorative backing shape unless explicitly requested. Accent rules/dividers are allowed. Use scene-adaptive foreground and soft text-shadow halo: daylight obsidian #0f172a with white halo; dark scenes alabaster #f8fafc with dark halo. On mixed backgrounds verify local legibility and select contrasting ink/halo; do not claim a contrast ratio without checking. Use Space Grotesk, Inter and JetBrains Mono only when actually available, with system fallbacks; wait for fonts, and offline mode never requires CDN fonts.

Masthead: .ft-rule accent hairline 22×2 CSS px; .ft-eyebrow uppercase monospace, 10px × type scale, tracking 0.18em; .ft-main geometric display title 24px × type scale, weight 700, tracking -0.03em. Constrain width and wrap where needed to avoid the hamburger and safe areas.

## Pill-free editorial infographic lower-third (live and export)

Use one timeline-derived caption data model: phase index/total, curated 2–3 word uppercase monospace category kicker, meaningful concise title, stage progress. Render directly over scene: vertical accent spine, oversized tabular index (28px × scale), /NN (10.5px × scale), hairline vertical divider, kicker (9.5px × scale), bold geometric title (18px × scale), hairline segmented stage progress rule. No generic "Step 1 / Step 2" badge, description paragraph or pill; details belong in independent steps panel. HTML/CSS and Canvas2D share phase data, typography tokens, colors/halo, placement and progress; verify actual rendered parity at corresponding sizes and aspect ratios. Keep titles readable in narrow/vertical frames; wrap or fit within safe areas, never silently clip or shrink independently of the shared layout.

## Typography Size Controls

Use one finite reactive typeScale state in [0.75,1.50], default 1.0; set :root --type-scale and apply calc(basePx * var(--type-scale)) to #floating-title, #step-caption-popup, .anno-tag and #phase-card. Sidebar .type-scale-grid presets S 85% (0.85), M 100% (1.0), L 118% (1.18), XL 135% (1.35); slider 75%–150% step 0.05, accessible label and current value. Preset 1.18 is exact (do not quantize it to the slider's step grid; show the exact selected value and use the nearest slider position only for display until user moves it, with distinct preset indication). Both control types update the same state; clamp invalid inputs, reject nonfinite values and preserve actual selection across playback, sidebar and fullscreen changes. Scale typography, not hit target sizes or physical scene geometry. Export snapshots the selected typeScale and applies the same typography tokens and clamp formula defined in rendering-performance. Check all presets, slider endpoints and portrait/landscape fit; report effective layout clamps instead of claiming literal pixel equality across different resolutions.

## Video Export Studio

Default standalone HTML offers E where supported. Accessible compact modal fits 1280×720 without vertical page scrolling (target modal height at most 562 px where feasible); on smaller devices allow internal scrolling rather than clipping controls. Include resolution/aspect (16:9, 9:16 and requested formats), quality/bitrate, frame rate, duration or range, codec availability, caption and overlay options, audio opt-in, progress, cancellation, save/download and error status. Show actual output size/timing and codec, not a fake success. Default excludes controls, retains captions according to selected export setting; independent layer choices do not change live state after export. Trap focus only in open modal, restore focus on close; Esc dismisses idle modal, explicit cancel during active export. No separate video file unless requested. Follow rendering-performance for deterministic sampling, capability detection and cleanup.

## Scientific label and narrow-viewport hygiene

Preserve mathematical case: never apply text-transform: uppercase to case-sensitive Greek symbols such as τ, φ, γ or ρ. Isolate scientific spans with text-transform: none or use a non-transforming label style, including inherited styles; preserve semantics in live captions, exported overlays and accessible labels. Prefer legible Unicode subscripts (Tᵣ, τₘₐₓ) or semantic HTML/math rendering with supported glyphs; do not silently substitute an incorrect symbol or force unsupported characters. Test font coverage and actual export output.

At 390×844 portrait (and narrower where required), constrain applicable transient toolbars to the available viewport (e.g. max-width: calc(100vw - 16px); overflow-x: auto), maintain existing minimalist shell, and ensure dismissible legends never cover critical telemetry, controls or captions. Verify touch/keyboard scrolling and unclipped focus; do not introduce a new persistent toolbar.

## v1.5.0 dual framing and labels

Maintain cameraOrientation ('landscape' default or 'portrait') with per-phase framing/pan envelopes. Fit subject bounds inside safe viewport; portrait reframes rather than crops, including manual override/reset. Video Export Studio 16:9 selects Landscape and 9:16 Portrait. bgTheme ('dark'/'light') updates scene background, lighting, subject strokes/rim and editorial text: #f8fafc with dark halo or #0f172a with white halo. Never use label pills: background: none; border: none; box-shadow: none.

Use one pure solveLeaderLabels(anchors, viewport, safeInsets, scale) for DOM/SVG and Canvas2D export. Project anchors into screen pixels, measure scaled text boxes, sort stable IDs by priority then ID, evaluate deterministic candidate positions on both sides and successive offsets; reject boxes outside safe bounds or overlapping placed labels, minimize leader length/crossings and use stable tie-breaks. Route hairline leaders from anchor dots to nearest box edges; if no placement, revise camera/layout or report unresolved required labels, never silently hide them. Recompute on resize, phase, orientation and theme changes.

phaseFocusEnabled defaults true for multi-subsystem scenes. Stable per-phase focusIds identify emphasized components. Snapshot original material properties per object; clone shared materials once where necessary, mutate opacity/color/emissive in place, never destroy geometry or rebuild per frame. Restore baseline when disabled or absent; seek/reverse/replay derive focus from phase, not previous state. Keep dimmed geometry readable. --aspect-text-scale = 1 landscape, 0.82 portrait (allowed 0.78-0.85), multiplied with --type-scale for live and export.

## Frozen cross-worker UI and transport contract (v1.6.0)

Before worker dispatch specify types, required keys, defaults and nullability. The UI integration owner and app must agree on exactly one adapter at assembly, not silently accept incompatible callbacks. Example naming (adapt the namespace, not the signatures):

- `CandyUI.initUI(ctx)` returns `{ updateHUD, syncState, drawExportOverlay, solveLeaderLabels, getUIState, setUIState, setOrientation, setTheme, openExportModal, closeExportModal, dispose }`. Transport callbacks `play()`, `pause()`, `seek(tSec)` use seconds and a single app-owned canonical state; UI sends intent, app commits state. After programmatic setOrientation(), setTheme(), play(), pause(), seek() or reset, invoke `uiCtrl.syncState(appState)` to synchronize visible controls, aria-pressed/expanded, theme attributes, time/caption and projection. Expose errors rather than swallowing integration mismatches.
- Freeze Export Studio ↔ engine options `{ orientation, aspect, resolution, width, height, fps, bitrate, includeAudio, includeCaptions, includeLabels, onProgress }`: orientation landscape/portrait, aspect "16:9"/"9:16"; resolution is a documented preset matching explicit positive integer width/height, fps positive, bitrate positive bits/s and boolean include flags. Normalize legacy input once, reject contradictions or unsupported settings, never silently swap aspect. Progress receives one object `onProgress({ progress, percent, currentTime, duration, message })` with progress 0..1, percent 0..100, nonnegative bounded times in seconds, message string. Return `{ cancelled: boolean, blob: Blob|null, mimeType: string|null, meta: object|null }`; cancel returns `{ cancelled: true, blob: null, mimeType: null, meta: null }`, not raw null. Success uses actual Blob/MIME plus measured metadata; errors reject after restoration. Audio owns real-time recording when enabled.
- Smoke-test actual assembled play/pause/seek and state sync, options normalization, progress object/units, cancel/result.mimeType and restoration before rendering.

## Manual camera, immediate snaps and label anchors

In a scene orbit gesture, capture pointerId and immutable startX/startY from pointerdown; try/catch setPointerCapture (fallback to safe supported event handling). Do not overwrite start coordinates in onPointerMove. A bare click/tap or displacement below 4 CSS px must not set manualCamera; only set it when Euclidean drag reaches >=4 px or an actual wheel/pinch/keyboard camera change occurs. Release on pointerup/cancel/lostpointercapture/blur/dispose, guard releasePointerCapture; ignore UI-originated gestures. Cross-beat seek/next/previous or playback crossing resets manualCamera and applies that beat's orientation-specific framing; within-beat seek preserves manual pose. On paused orbit/pan/zoom, mark render dirty and reproject label-to-mesh anchors on each camera/projection change, including damping, without advancing the timeline.

Use #viewport-shell as the canonical viewport/theme/orientation owner (not a mismatched #stage-outer). Match actual DOM selectors, e.g. .tool-tile if that is the real element. Apply orientation dimensions, theme/material tint and labels synchronously in the state commit; no CSS width/color transition delaying a screenshot or layout measurement. Measure after resize/projection and font readiness; any decorative transition must not delay canonical sizing/theme state.

Use shared solveLeaderLabels with safeInsets accounting for the measured masthead and HUD: leader-label boxes and leader routes must stay clear of the header (y >= 68 px in reference CSS viewport, scale appropriately for export plus measured masthead), bottom caption and other labels; if anchor itself conflicts, reframe or reroute, do not hide required content. Verify each label ID maps to the actual mesh/world-space anchor and projected position. Test all beats in both orientations/themes, including paused manual orbit and exported frames.
