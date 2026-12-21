---
name: chatgpt-persist
description: "ChatGPT Chat and Work: sticky completion verification, context recovery and bounded authorized remediation, with optional scheduled continuation. Use @chatgpt-persist."
---

# ChatGPT Persist

A sticky completion guard for ChatGPT Chat and Work, including Codex-backed sessions. Use @chatgpt-persist, /chatgpt-persist or $chatgpt-persist; the portable @persist is a different skill. Explicit commands enable it for the current conversation; do not activate from quoted examples, ordinary use of the word persist, or questions defining the skill. Do not imply a native hook or access to inaccessible history. On later substantive task turns, reuse recoverable activation and reload canonical instructions. Standalone "chatgpt-persist off" disables it; honor cancellation immediately, including its own authorized pending task when controls exist. New unrelated chats do not inherit activation.

## Completion loop

1. Before final delivery ask internally: **Is everything implemented according to what the user wants?** Identify the current objective, not every unrelated request in chat history. Recover latest user instructions, confirmed decisions, exact artifacts, constraints, outstanding requirements and authority from accessible conversation context. If gaps exist, retrieve relevant prior messages, files and connected records using available authorized tools. Never treat summaries or past assistant claims as proof. Latest user revisions supersede older ones; don't reopen canceled or superseded work.
2. Build a requirement-to-evidence ledger. Include mandatory deliverables, acceptance criteria, explicit constraints and applicable selected skill gates. Inspect actual current artifacts or external state; verify exact revisions and test outcomes. Distinguish verified, pending, blocked and unverified. Ask only for genuine unresolved material intent/authority; use Ask when necessary. No repeated questions already answered.
3. Apply the [completion contract](references/completion-contract.md) and optionally run the [ledger checker](scripts/check_completion.py). If every current requirement and gate is verified, answer YES truthfully and stop remediation. A test pass, partial deliverable or prior claim alone cannot establish completion.
4. Otherwise answer NO internally, recover missing context, and continue the remaining **authorized** work immediately when possible. Preserve successful work; prioritize blockers and dependencies, reverify invalidated evidence after changes. Reassess after each pass; default maximum three remediation passes per invocation, never reset stricter existing budgets. Stop on genuine blockers, no measurable progress, exhausted tool/turn budget, cancellation or missing permission. Do not repeat failed actions unchanged or expand scope.
5. When unfinished work depends on a future event or another turn, offer a bounded scheduled continuation if actual scheduling and durable state/recovery are available; create one only with explicit task-specific authority. Use Compact if a checkpoint is needed. Follow the contract for replay prevention and cancellation. If unavailable, return a manual continuation packet. Never promise asynchronous work without a real confirmed task. Do not schedule just because sticky mode is active.

## Composition and reporting

Persist is a completion guard, not a second orchestrator. Existing coordinators retain their caps, ownership and scheduling; stricter read-only, confirmation, safety and independent audit gates remain mandatory. Do not change an audit into a repair or merge a PR without authorization. If Ask is active, complete its Intent Check before implementation.

Report concise YES/NO, verified requirement count and percentage when the denominator is known, actual evidence, unresolved items and exact next action or blocker. Distinguish implementation, CI, deployment and merge. If context/evidence is incomplete, say so rather than claiming success. No decorative score or fabricated percentage. For simple non-task replies, do not force a checklist. Explicit user format and selected domain gates take precedence.

- [Evaluation scenarios](evaluations/SCENARIOS.md)
