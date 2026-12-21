---
name: interview
description: Exhaustive multi-round requirements discovery via offline interactive HTML questionnaires, contradiction audits and copyable execution prompts. Use @interview or /interview.
---

# Interview

## Activation and context gate
Use for explicit @interview, /interview, native $interview, or unmistakable exhaustive HTML requirements discovery. Do not activate for quick brainstorming, job interview practice, incidental mentions, or ordinary concise clarification (ask owns those). If both are selected, reuse existing answers and let Interview own deep discovery. Before creating any questionnaire, establish the high-level vision and intended outcome from context; otherwise ask 1–3 concise scoping questions in chat and stop until answered. Do not invent a vision.

## Round loop
1. Audit every relevant dimension: vision and success, audience, scope/non-goals, workflow, data/integrations, constraints/trade-offs, edge cases/failures, format/UX, acceptance criteria. Mark inapplicable dimensions; reuse confirmed requirements. Ask all material unknowns, grouped into sections, preferring choices with Other. Aim for 3–6 interactive minutes (roughly 12–20 crisp relevant items when warranted, never padded or capped). Use prompts around 12 words or fewer, one short why-it-matters line, and 1–5 word option labels when practical.
2. Build a round JSON following the [HTML blueprint](references/html-blueprint.md). Compile using [renderer](scripts/render_interview_html.py) into interview-round-N.html; use the active adapter. Without Python, implement the same inline HTML contract and disclose unverified behavior. Without file capability, give the questionnaire in chat and disclose the missing artifact. Never claim unavailable tools.
3. On returned responses, audit meaning independently of client checks. Preserve confirmed decisions with stable IDs; carry them into the next round. Explicitly surface each contradiction, including conflicts with locked answers, and ask the user to resolve it; never silently replace prior choices. Treat unselected or cleared visible answers as Let AI Decide. Use best-practice defaults without mislabeling those defaults as confirmed. Preserve decisions in a self-contained Markdown brief that works in any chat. Continue only for material gaps affecting scope, architecture or acceptance; no arbitrary round cap.
4. Final mode is a request for acceptance review, not execution permission. Verify zero material ambiguities and contradictions, explicit acceptance and action authority before handing off. An early override preserves all gaps and does not waive mandatory intake, safety or domain gates. If gaps remain, refine; otherwise emit final specification, decision history, assumptions, exclusions, acceptance tests and a self-contained Master Execution Prompt, optionally as interview-final-prompt.html.
5. Pass accepted intent to plan for a read-only blueprint, or delegate, max or ultra only when selected and authorized; do not dispatch during discovery. Honor other skills' mandatory domain intake and caps; reuse answers instead of repeating questions.

## Acceptance gate
Verify exact output, no external resources, escaped data, visible choices and AI-decides defaults, conditional chains, conflicts, locked decisions, responsive layout, copy fallback and Markdown download. Distinguish static checks from browser evidence. Disclose unresolved gaps and untested hosts.

- [Gemini Task](adapters/gemini-task.md)
- [Codex](adapters/codex.md)
- [Antigravity](adapters/antigravity.md)
- [Evaluation scenarios](evaluations/SCENARIOS.md)
