---
name: msdeck
description: Create minimalist single-file 16:9 HTML learning decks with swipe navigation, stepped solutions and embedded media. Use @msdeck or /msdeck.
---

# MSDeck

Produce a usable interactive HTML presentation, not a slide outline. Default to one HTML entry point, canonical 1280×720 stage, minimal transparent icon controls and coherent visual teaching. Honor the user's requested format and audience.


With Sim, mount one scoped solver; MSDeck owns navigation, Sim physical state and benchmark checks.

## Activation and preflight

Activate on explicit whole commands (case-insensitive) or interactive HTML decks, stepped slides or swipeable presentations, not incidental/informational mentions. Exclude printable notes (`handout`), workbooks (`workbook`), exam banks (`mcq`) and no-answer projected quizzes (`zip-present`). Preserve expressly requested PPTX, Google Slides, PDF or other formats; clarify only essential conflicts and ask if the subject is missing.

Identify audience/learner level, objectives, scope, sources, language, slide sequence, technical constraints, interaction, accessibility, offline requirement and delivery. For educational content map each slide and assessment to objectives; verify units, equations, worked steps, source attribution and technical applicability. Use supplied authoritative material first; distinguish assumptions and illustrative content.

Check file creation, source retrieval, JS execution, browser and WebGL availability. Load [navigation and stage](references/navigation-and-stage.md), [media and stepped solutions](references/media-and-stepped-solutions.md), and [verification gate](references/verification-gate.md). If references cannot be retrieved, do not claim full compliance; use core workflow and disclose unverified details, or stop if essential. Optional Delegate for complex multi-part work; select 3D when a real interactive 3D artifact is needed, Animate when phase-based playback/simulation is needed (Animate conditionally requires Delegate per Animate's rules). Resolve transitive dependencies, deduplicate selection, and use one coordinator. Ask must finish before implementation if selected.

## Workflow

1. Design a slide/step manifest with unique IDs, meaningful learning progression, step boundaries, content hierarchy, verified source register, expected interactions and acceptance evidence. Choose static, stepped 2D, or interactive 3D media for pedagogical value, not decoration. Use concise layouts, readable typography, high contrast and consistent margins.
2. Build one responsive shell using the navigation reference: one 1280×720 logical stage, contain scaling, global navigation/fullscreen/lightbox/input/focus, and accessible minimal controls. Start at the first meaningful slide/step.
3. Implement deterministic stepped solutions with one authoritative slide-step state and synchronized calculations, labels, diagrams, narration if requested and animations. Reverse, skip, revisit and reset without stale state or duplicate effects. Respect reduced motion. Use visual media rules, verified licensing/source records, aspect-preserving rendering and accessible click-to-zoom.
4. Compose scoped 3D/Animate components using the navigation reference’s ownership and lifecycle contracts. Preserve their gates; pin shared dependencies, namespace IDs/styles/events, synchronize explicit steps and pause inactive rendering.
5. Deliver one HTML entry point with authored CSS/JS and assets inline where practical. Fully offline only if specified or actually achieved; disclose pinned external dependencies, network/server requirements and licenses. Never claim CDN-dependent delivery is offline. Avoid placeholders, broken images, dead controls, blank canvases, or unverified links. If retrieval unavailable use accurate inline SVG instead of broken remote images; if no WebGL provide a visible labeled fallback, not a silently missing essential model.
6. Apply the reference gate to the exact final file; inspect rendering, controls, media, interactions, accessibility and console. Audit each selected gate separately, correct and retest within shared limits, and deliver actual file or complete source plus opening instructions, evidence and limitations.

## Quality and fallback

No acceptance if essential navigation, step logic, content correctness, rendering, media, controls, or verification fails. Without browser execution, conduct static HTML/CSS/JS and source inspection, explicitly label runtime/viewport behavior unverified, and provide provisional output if essential checks cannot be established. No invented screenshots, executed checks, external image verification or file paths. Preserve the requested output; no silent format substitution.

See [evaluation scenarios](evaluations/SCENARIOS.md).

Use [Gemini Task adapter](adapters/gemini-task.md) when applicable.


- [Antigravity adapter](adapters/antigravity.md)
- [Codex adapter](adapters/codex.md)

