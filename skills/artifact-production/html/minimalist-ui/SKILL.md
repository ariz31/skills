---
name: minimalist-ui
description: Opt-in accessible minimalist web UI, 95/100 DOM gate.
---

# Minimalist UI

Activate only on explicit @minimalist-ui, /minimalist-ui, $minimalist-ui or an explicit request for this named preset, never casual "make it minimal." Apply to interactive web apps, dashboards, calculators, viewers and tools. Overlay the requested UI; preserve underlying domain logic, safety, existing features, artifact format and all selected domain gates. Do not silently change animate, sim, 3d or process defaults. Use the [UI and audit contract](references/ui-and-audit-contract.md).

## Required implementation

- Movable/dockable/collapsible sidebar, with accessible drag handle and double-click reset, and full-bleed primary stage. Provide keyboard-accessible docking/reset and mobile-safe drawer with safe-area padding. Prevent floating chrome collisions, clipping and horizontal overflow.
- Pill-free editorial captions, compact hierarchy and live --type-scale (0.85 to 1.25; Compact/Default/Large presets) applied to every visible caption and label without truncating required content. Use unobtrusive state text and retain semantic controls.
- Completely removable legend with aria-pressed toggle; tuck secondary settings into accessible details or drawer, keep essential controls visible. Preserve state and focus.
- Light/dark themes using offline-safe CSS tokens --bg, --surface, --border, --text, --muted, --accent, --type-scale and --sidebar-w (280 to 320px default). One-pixel hairlines, restrained surfaces, no heavy shadows/nested card clutter. Verify WCAG AA contrast in both themes, visible focus, keyboard operation and prefers-reduced-motion; do not load external CDN fonts, icons, CSS or scripts for the overlay.
- Provide discoverable S sidebar, L legend, T theme, ? help shortcuts. Ignore text entry, editable controls, composition and modifier shortcuts; never intercept existing required domain shortcuts; expose an accessible alternate control when conflicts arise.

## Verification

Use actual browser DOM and interaction evidence, not screenshots alone. At 375x812, 768x1024, 1280x720 and 1440x900 verify both themes, type-scale extremes/presets, sidebar dock/drag/reset/collapse, legend toggle, advanced controls, keyboard shortcuts and mobile drawer. Use getBoundingClientRect() for visible chrome pair intersections (sidebar/drawer, stage HUD, legend, playback/action bars), and scrollWidth <= innerWidth; zero unintended overlap and overflow. Check offline network, console/runtime errors, contrast and reduced motion. Preserve exact candidate fingerprint and viewport evidence.

Score five guardrails at 20 points each per contract; require >=95/100 and zero hard vetoes. Missing mandatory evidence, any overlap/overflow, unavailable control, accessibility failure or external dependency blocks verified PASS regardless of score. If browser unavailable, report STATIC ONLY and gate unverified. Do not claim runtime certification.

When explicitly co-active with persist or improve, run this gate in Stage 1 before each fresh-auditor wave; failed or unverified required checks block dispatch until resolved or reported. Remediate only within user authority; do not change a read-only target. Return the artifact plus concise score/evidence and limitations.

See [Gemini Task adapter](adapters/gemini-task.md), [Codex adapter](adapters/codex.md), [Antigravity adapter](adapters/antigravity.md), and [scenarios](evaluations/SCENARIOS.md).

With 3D/BIM, retain its Clean Viewport Shell. Use one sequential browser QA owner on constrained software rendering; keep the 95/100 DOM gate independent.
