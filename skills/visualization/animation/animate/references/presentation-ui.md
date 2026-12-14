# Minimal animation interface and presentation protocol

## Canvas-first design

Reserve most of the viewport for the subject. Use an editorial lower-third phase title plate rather than generic step pills; put configuration, phase list, details and explanation in collapsible panels. No blocking startup overlays or permanently large sidebars. Ensure initial camera/view fits important content. Design a consistent technical, realistic or educational visual language appropriate to the request. Offer mode switching only if useful and fully implemented.

Default paused at the first meaningful frame, silent, non-looping; autoplay, looping, phase repetition and optional event holds are configurable. Minimal overlay contains play/pause, replay, timeline with current/total time, previous/next phase, speed, frame steps, fullscreen and controls/menu access. Secondary controls can collapse into a compact accessible menu. Timeline and phase indicators must reflect actual state. Allow context-appropriate speed range with 1x default.

## Visibility behavior

Implement distinct paused, playing-visible, playing-hidden and clean-presentation states. Inactivity during playback may hide controls after a short configurable timeout (e.g. 2–3 seconds). Do not hide while paused, hovered, focused, dragging, interacting with a menu or when an error/required action needs attention. Pointer movement, touch tap, keyboard focus or a documented keyboard shortcut reveals controls; touch must not depend on hover. Clean mode hides nonessential chrome, while independently enabled editorial captions stay visible; provide a discoverable exit/reveal mechanism. Explicit hide-all remains a distinct user action. Escape exits native fullscreen through browser behavior or leaves clean/viewport mode; restore focus appropriately. A hidden control must not intercept scene gestures or become an invisible keyboard focus trap.

Native fullscreen targets the containing presentation element, including controls. Request only on user gesture; handle rejection, fullscreenchange and external exit; resize correctly. If unavailable, offer clearly labeled viewport-maximized mode, not a false fullscreen indicator. Maintain playback time and camera during transitions. Make fullscreen controls reachable from mouse, touch and keyboard.

## Annotation and camera

Bind labels, callouts, quantities and phase explanations to timeline and physical state, not independent timers. Give important units and scale indicators. Use readable fonts, contrast, responsive placement and collision avoidance. Hide-all removes annotations without changing model state. Keep essential safety or scale disclosures accessible in information panel even when annotations are off.

For spatial scenes, define phase-specific camera target, framing and optional interpolated path; prevent clipping and disorientation. Manual orbit/pan/zoom or viewport override suspends auto-camera until explicitly resumed or reset. Seek updates auto-camera to the target phase when active; manual state remains stable. Use reduced-motion preference to suppress cinematic travel/easing, keep necessary physical motion manually controllable, and avoid forced autoplay. Provide keyboard-operable controls with visible focus, meaningful labels, touch-friendly targets and sensible mobile safe-area spacing.

Verify desktop/mobile portrait and landscape, narrow screens, fullscreen entry/exit/fallback, reveal/hide from each input method, pause/focus behavior, keyboard navigation, annotation toggle, camera override/resume and configuration panel usability.

Use purposeful context-dependent transitions; do not add decorative motion that reduces comprehension. Follow [rendering and performance](rendering-performance.md).

## Default editorial animation UI

Use compact icon-first inline SVG, no external icon dependency. Provide accessible names, tooltips, aria-pressed/expanded as appropriate, visible focus, generous touch targets and shortcut help. Use text only where meaning/value needs it. Bind each control to the same state used by keyboard shortcuts; ignore shortcuts in editable fields, dialogs and conflicting modifier combinations. Do not steal native browser shortcuts. Disable unsupported actions with an explicit reason or omit them with disclosure.

| Control | Icon | Key | Independent state/behavior |
|---|---|---|---|
| Hide Steps | Card/slashed card | S | body.steps-hidden hides detailed phase/telemetry card and phase ticks, not transport, CC or labels |
| Editorial captions | CC rounded badge | K | body.captions-hidden toggles live lower-third only |
| Scene labels | Pin/tag | L | Independent projected spatial-callout visibility |
| Domain legend | Stacked layers | G | body.legend-hidden; inline accessible × dismisses same state; can restore |
| Camera | Camera | C | Camera override/presets, actual state reflected |
| Animation | Motion/play icon | A | Toggle optional scene effects, never pause/change physical time implicitly |
| Export Studio | Film/download | E | #export-modal.open, Esc closes when idle |
| Clean mode | Eye-off | H | body.clean-mode hides nonessential chrome, keeps enabled captions and compact exit |
| Inspector | Sliders | I | #inspector-drawer.closed, storyboard, parameters, camera, display, basis |

The legend is domain-specific, compact, optional, dismissible and independent from steps, captions and spatial labels. Hiding any one overlay cannot mutate the others. A hidden element is not focusable or pointer-intercepting. Clean mode moves enabled captions to bottom 24–26 CSS px (plus safe area), without forcing CC on; hide-all is an explicit separate operation.

## Editorial infographic lower-third (live and export)

Use one timeline-derived caption data model: phase index/total, curated 2–3 word uppercase monospace category kicker, meaningful concise title, stage progress. Default title-only plate: vertical accent spine, oversized tabular index (01 / 08), hairline vertical divider, kicker and geometric display title, fine segmented stage progress rule. No generic "Step 1 / Step 2" badge or description paragraph in the plate; details belong in the independent steps panel. HTML/CSS and Canvas2D export consume the same phase data, typography, colors, placement and progress; validate live/export parity rather than independently approximating phase state. Use Space Grotesk, Inter, JetBrains Mono only if actually available with system fallbacks and font readiness; offline mode uses embedded/licensed fonts or system fonts, never requires a CDN. Ensure readable titles in narrow/vertical frames; wrap/scale within safe areas without clipping.

## Video Export Studio

Default standalone HTML offers E where supported. Accessible compact modal fits 1280×720 without vertical page scrolling (target modal height at most 562 px where feasible); on smaller devices allow internal scrolling rather than clipping controls. Include resolution/aspect (16:9, 9:16 and requested formats), quality/bitrate, frame rate, duration or range, codec availability, caption and overlay options, audio opt-in, progress, cancellation, save/download and error status. Show actual output size/timing and codec, not a fake success. Default excludes controls, retains captions according to selected export setting; independent layer choices do not change live state after export. Trap focus only in open modal, restore focus on close; Esc dismisses idle modal, explicit cancel during active export. No separate video file unless requested. Follow rendering-performance for deterministic sampling, capability detection and cleanup.
