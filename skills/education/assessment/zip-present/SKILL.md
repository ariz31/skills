---
name: zip-present
description: "Build offline 16:9 classroom quiz HTML slideshows with no embedded answers, length-bias audits, dark/light themes and optional ZipGrade key shading. Use @zip-present or /zip-present."
---

# Zip Present

Create offline projected classroom quizzes and, only when requested, separate instructor keys or shaded answer sheets. Exclude ordinary lecture decks (MSDeck) and print instructional notes (Handout). Reuse Ask's confirmed choices; establish learner level, target learning objectives, item count, difficulty, topic, options, language and form version. Compose with `review` for read-only assessment audits without mutating instructor sources.

## Workflow
1. Freeze a private question manifest with stable item IDs, stems, options, objective IDs and verified answer keys. Confirm factual accuracy, learner-level fit and item-to-objective alignment. Independently solve each item and resolve ambiguous or multiple answers before rendering.
2. Audit option-length bias, grammatical clues, duplicate stems/options, implausible distractors and key distribution. Report flags; do not force uniformity at the expense of correctness. Use the packaged [scripts/audit_and_shade.py](scripts/audit_and_shade.py) audit mode.
3. Render only stems/options and IDs into a 16:9 student HTML stage; no answers in DOM, JS, comments, local storage or downloadable student assets. Implement keyboard/touch navigation, slide counter, fullscreen and theme toggle. Follow [stage and controls](references/html-stage-and-controls.md).
4. When requested, produce the separate key and shade actual supplied blank forms only with verified bubble coordinates; follow [shading protocol](references/zipgrade-shading-protocol.md). Never guess coordinates.
5. Inspect student HTML for key leakage, exercise controls, inspect dimensions and compare instructor key and shaded bubbles against the manifest.

## Gate
Zero answer leakage, verified factual accuracy, unique answers, learner-level and objective alignment, documented bias audit, readable 16:9 stage and correct key mapping. Missing image dependencies block shading only; return audit result separately. If browser absent, label STATIC-CHECKED (RUNTIME UNVERIFIED).

See [evaluation scenarios](evaluations/SCENARIOS.md).

- [antigravity adapter](adapters/antigravity.md)
- [codex adapter](adapters/codex.md)
- [gemini-task adapter](adapters/gemini-task.md)
