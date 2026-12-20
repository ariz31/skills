# Minimalist UI design and verification contract

## Layout and tokens
Use local system fonts and embedded/local assets. Define all tokens in :root and [data-theme="dark"], including --type-scale:1 and --sidebar-w:300px (280-320px). Use scalable font rules such as calc(0.875rem * var(--type-scale)); keep dimensions responsive and let text wrap. Example:
```css
:root { --bg:#f8fafc; --surface:#fff; --border:#64748b; --text:#172033; --muted:#475569; --accent:#075985; --type-scale:1; --sidebar-w:300px; }
[data-theme="dark"] { --bg:#111827; --surface:#1f2937; --border:#94a3b8; --text:#f8fafc; --muted:#cbd5e1; --accent:#7dd3fc; --type-scale:1; --sidebar-w:300px; }
.caption { font-size:calc(.875rem * var(--type-scale)); overflow-wrap:anywhere; }
@media (prefers-reduced-motion: reduce) { *, *::before, *::after { scroll-behavior:auto; animation-duration:.01ms; transition-duration:.01ms; } }
```
Set live scale on root with precedence over theme defaults; preserve it when toggling themes. Use one stage and responsive panel geometry; clamp drag positions to viewport and safe areas, reset on handle dblclick and provide equivalent keyboard/button reset. A collapsed panel releases space; mobile drawer must reserve or reflow chrome, not cover active HUD/action bars. Provide focus return and escape/close. Avoid pill-shaped decorative badges; meaningful status stays legible. Legends hidden state removes visual footprint and keyboard focus; toggle aria-pressed matches actual state. Theme toggle aria-pressed matches theme. Advanced controls use details/summary or equivalent accessible disclosure.

## Runtime audit
Freeze exact candidate. Use four viewport sizes 375x812, 768x1024, 1280x720, 1440x900, both themes and all three type-scale presets or endpoints/default. At each combination exercise default, moved, reset, collapsed and mobile drawer states, legend on/off, advanced disclosure and playback/action bars as applicable. Check every simultaneously visible chrome pair, not the underlying full-bleed stage or intentional child/parent containment. Assign stable selectors for sidebar/drawer, stage HUD, legend, playback/action bar; validate each expected selector exists when enabled, and hidden chrome cannot intersect or trap focus. Use actual getBoundingClientRect() and computed visibility; require zero positive intersection area, all chrome within safe viewport, document.documentElement.scrollWidth <= window.innerWidth, and no clipped required text. Example browser predicate for two visible independent chrome elements:
```js
const a = first.getBoundingClientRect(), b = second.getBoundingClientRect();
const overlap = Math.max(0, Math.min(a.right,b.right)-Math.max(a.left,b.left)) *
                Math.max(0, Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top));
if (overlap > 0) throw Error("chrome overlap");
```
Record selectors, state, bounds, screenshot and failures; do not pass an empty selector set. Test actual drag/reset, focus, theme and legend state, scale changes and keyboard shortcuts (S/L/T/?), including input and domain-shortcut exclusions. Verify AA contrast (4.5:1 normal text, 3:1 large text and applicable non-text controls), keyboard focus, reduced-motion media behavior, no external network under offline mode and zero uncaught console/page errors. Test offline with network interception and cold reload; don't confuse a warm cache with offline support.

## Scoring
Five guardrails, 20 points each: sidebar movement/reset/collapse/stage; editorial typography/scale; legend/disclosure; themes/hairlines/mobile/accessibility/offline; zero-overlap/keyboard/runtime. Use the fixed four five-point checks for each group below; award only evidence-backed passes, with no rounding or averaging across candidates.

| Group | Four five-point checks |
| --- | --- |
| Sidebar | Drag/dock and clamping; reset by double-click and keyboard; collapse and focus return; full-bleed stage and essential controls. |
| Typography | Pill-free editorial hierarchy; 0.85/1/1.25 scaling; readable labels at all sizes; consistent scale across theme changes. |
| Legends | Off/on visibility and aria-pressed; no hidden focus or footprint; accessible advanced disclosure; state retention. |
| Themes/accessibility | Complete local tokens and hairlines; AA contrast and focus; mobile safe-area drawer; offline and reduced motion. |
| Runtime | Zero chrome intersection; zero overflow or required clipping; working discoverable shortcuts with input exclusions; zero uncaught runtime errors. |

An inapplicable optional domain-specific element is documented; it must not create an artificial pass for a missing required control. All mandatory controls and checks in SKILL.md must pass; >=95/100 plus no veto. Any missing required evidence, overlap, overflow, clipping, failed control, accessibility violation, offline dependency, runtime error or domain gate failure vetoes certification; do not average away a failure. Missing nonessential polish can deduct points without veto. Record score, fingerprint, screenshots/DOM records and limitations; STATIC ONLY when runtime absent. Co-active Persist/Improve executes this gate before each audit wave, including regression checks after fixes.

### Clean Viewport Shell composition

When paired with `3d` or `bim`, reuse the host shell's drawer, compact status badge and dock; do not create competing panels or obscure the canvas. Check closed and open states, mobile safe areas, keyboard focus, and labels. On shared software rendering, assign one `RUNTIME_QA_OWNER`; run Playwright/SwiftShader captures sequentially and release the browser before handoff. Preserve the independent 95/100 DOM audit and the host's runtime gates.
