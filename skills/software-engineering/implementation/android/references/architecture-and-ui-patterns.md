# Android architecture and UI patterns

Apply these reusable patterns to the confirmed app scope; do not force game-specific HUDs, audio or touch controls into unrelated apps. Preserve user-selected UI technology, orientation, accessibility needs and offline/network contract. The patterns were distilled from the reported Nebula Drift v3.57.0 campaign (67 passes, 1,514 passing JVM tests, zero Kotlin warnings); those figures are historical claims, not verification of a new app.

## 1. Minimalistic UI and overlay shell

Keep the primary content or playfield dominant. Use compact, readable overlays for status, navigation, settings and contextual actions; avoid persistent chrome, needless cards, overlapping controls and excessive labels. Make optional overlays dismissible and restore state/focus. Pause gameplay when a modal demands attention and restore only the intended prior state. Handle edge-to-edge insets, cutouts, system gestures, landscape/portrait resizing, font scaling, TalkBack semantics, keyboard navigation and reduced-motion preferences as applicable. Use responsive constraints rather than fixed screen pixel positions; keep essential controls reachable at minimum supported size.

## 2. Six-drawable reusable UI kit

For XML/View interfaces prefer six small reusable shape/state resources: panel background, primary button, secondary button, subtle/tertiary button, selected/focus state, and disabled state (or equivalent themed roles). Use XML shape/selectors, ripple/focus feedback, consistent corners, padding and contrast instead of large bitmap UI assets. Keep vector adaptive launcher icons as required by the toolchain contract; use vector assets only when needed for content/icons. Compose equivalents use theme tokens and reusable components rather than unnecessary XML. No duplicated per-screen color/state declarations.

## 3. Three-tier TextView action stack

Use primary, secondary and tertiary action roles with distinct emphasis, consistent spacing and sufficiently large targets (normally at least 48dp). For a lightweight View HUD, a TextView may act as a button only with explicit click/focus/keyboard handling, semantic button accessibility role, enabled/disabled and pressed/focus state, meaningful label and reachable touch area; prefer native Button/AppCompatButton or Compose Button if this is simpler. Do not communicate action priority by color alone. Verify callbacks, focus order and responsive layout on actual screens.

## 4. Centralized high-contrast helpers

Centralize palette and contrast decisions in a theme/palette provider or a single hc* helper block (e.g. hcBackground, hcForeground, hcAccent, hcOutline, hcStatus). No inline if (highContrast) branches outside that provider/block; select/cache palette on settings change, not inside draw loops. Use Okabe-Ito accents (black #000000, orange #E69F00, sky blue #56B4E9, bluish green #009E73, yellow #F0E442, blue #0072B2, vermilion #D55E00, reddish purple #CC79A7) with independently verified foreground/background contrast. The palette is color-vision-friendly, not automatically high contrast: aim for WCAG AA 4.5:1 normal text, 3:1 large text and essential non-text controls; test both themes and use shape/text cues for status. Persist preference and verify instant parity in overlays, menus, Canvas/Compose, selected/disabled states and recreated activities. Respect platform accessibility settings; do not force one color mode.

## 5. Pure companion JVM tests and persistence fakes

Extract calculation, parsing, state transitions, coordinate transforms, collision/scoring rules and input validation into pure Kotlin functions/classes, or pure companion object methods with explicit inputs and no Android Context, View, clock, RNG or filesystem dependencies. Guard nonfinite floating inputs/results with .isFinite(), domain/range checks and deterministic fallback or explicit error. Inject clocks/random seeds and storage interfaces. Use JUnit 4.13.2 local JVM tests for normal, boundary, invalid (NaN, infinities, overflow), deterministic replay and state/persistence cases. FakeContext and InMemorySharedPreferences may provide narrow test doubles for legacy interfaces; implement only exercised methods faithfully (editor staging, remove/clear, commit/apply semantics), fail unsupported calls, and prefer pure storage interfaces. Android stub defaults via isReturnDefaultValues = true are an explicit compatibility default, not evidence of real framework behavior; do not let null/zero stubs mask incorrect calls. Test Android lifecycle/permissions/UI on emulator/device or suitable instrumented tests separately. Never claim a count from a different project.

## 6. Zero-allocation Canvas and atlas rendering

Preallocate Paint, Rect/RectF, Path, matrices, scratch arrays, particles and reusable drawables outside onDraw()/frame loops. Reuse geometry and bounded pools; prebuild sprite/glyph atlas and source/destination rects at initialization or configuration change where useful. Cache measured text/formatting and static layers, update only when state changes; avoid per-frame Bitmap, Paint, String.format, collection/lambda churn and unnecessary invalidations. Use frame callbacks only while active; release callbacks, bitmaps/audio and sensors at lifecycle boundaries. Distinguish application-level hot-loop allocations from platform internals; profile actual frame cadence, memory and GC on representative devices. No decorative optimization may change simulation accuracy.

## 7. Procedural AudioTrack and haptics

When audio is requested, prefer a bounded precomputed PCM bank or reusable streaming buffers, pooled voices, explicit sample rate/format and clipped/saturated mixing with headroom. Initialize AudioTrack off the UI-critical loop; use appropriate audio attributes, focus/volume policy, mute and lifecycle pause/flush/release. Avoid allocating sample arrays in per-frame/per-shot paths; handle underruns and unavailable audio safely. Use platform haptic feedback APIs and user/system preferences; request only necessary permissions, do not vibrate continuously or without consent. Test mute, pause/resume and repeated effects, not just constructor success.

## 8. Ergonomic touch mirroring

For two-thumb or asymmetric controls, offer a left/right-handed mirror option when appropriate: mirror the layout and hit regions together, not physics/world axes, and keep semantic labels and visual feedback consistent. Track stable pointer IDs, independent movement/aim/action ownership, pointer-up/cancel and focus-loss cleanup. Use normalized coordinates and safe insets; test both handedness modes, multi-touch, screen rotation and pause/resume. Persist preferences; no hidden or mandatory mirroring.

## 9. Static hygiene and proof

Prefer centralized typed ARGB constants in companion object/theme providers (including Kotlin Int conversion where required). Target zero Color.parseColor calls, zero inline 8-digit hex color literals outside centralized companion/theme definitions, zero String.format in UI code (use cached/preformatted locale-aware presentation when appropriate), zero inline if (highContrast) outside the palette provider and zero Kotlin compiler warnings. Scan actual Kotlin sources, distinguish comments/test fixtures and non-color numeric literals, record exact exceptions only for justified user/platform constraints; do not game checks by renaming violations or suppressing warnings. Verify resources, accessibility, functional parity and hot-loop behavior on the exact final candidate; report counts and evidence rather than claiming guarantees. Follow the toolchain and audit contract for compilation, JVM test results, packaging and actual runtime proof.
