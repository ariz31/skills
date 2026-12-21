---
name: zip-present
description: "Offline 16:9 classroom quiz HTML, zero embedded answers, bias audit, ZipGrade key. Use @zip-present/@zipresent."
---

# Zip Present

Create offline projected classroom quizzes and, only on request, separate instructor keys or shaded answer sheets. Exclude ordinary lecture decks (`msdeck`), print notes (`handout`), workbooks (`workbook`) and standalone exam banks (`mcq`). Reuse Ask’s confirmed choices: level, objectives, item count, difficulty, topic, options, language and form version. With `review`, audit instructor sources read-only.

## Workflow
1. Freeze a private question manifest with stable item IDs, stems, options, objective IDs and verified answer keys. Confirm factual accuracy, learner-level fit and item-to-objective alignment. Independently solve each item and resolve ambiguous or multiple answers before rendering.
2. Audit option-length bias, grammatical clues, duplicate stems/options, implausible distractors and key distribution. Report flags; do not force uniformity at the expense of correctness. Use the packaged [scripts/audit_and_shade.py](scripts/audit_and_shade.py) audit mode.
3. Render only stems/options and IDs into a 16:9 student HTML stage; no answers in DOM, JS, comments, local storage or downloadable student assets. Implement keyboard/touch navigation, slide counter, fullscreen and theme toggle. Follow [stage and controls](references/html-stage-and-controls.md).
4. When requested, produce the separate key and shade actual supplied blank forms only with verified bubble coordinates; follow [shading protocol](references/zipgrade-shading-protocol.md). Never guess coordinates.
5. Run `python3 scripts/audit_and_shade.py --check-html student.html` on the exact deliverable, then inspect for leakage beyond static signatures. Exercise controls, confirm dimensions and compare any instructor key and shaded bubbles against the private manifest.

## Gate
Require a passing `--check-html` scan and zero answer leakage, verified facts, unique answers, objective/level alignment, documented bias audit, readable 16:9 stage and correct key mapping. Missing image dependencies block shading only; report results separately. If browser absent, label STATIC-CHECKED (RUNTIME UNVERIFIED).

See [evaluation scenarios](evaluations/SCENARIOS.md).

- [antigravity adapter](adapters/antigravity.md)
- [codex adapter](adapters/codex.md)
- [gemini-task adapter](adapters/gemini-task.md)
