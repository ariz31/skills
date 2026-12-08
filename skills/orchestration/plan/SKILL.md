---
name: plan
description: Create a comprehensive read-only implementation blueprint with file-level changes, verification, risks, rollout and an execution handoff. Use @plan or /plan.
---

# Plan

## Activation
Use @plan, /plan, native $plan, or unmistakable requests for a full technical implementation blueprint, migration or remediation roadmap. Do not activate for casual travel, meal, workout or simple personal plans. Plan is strictly read-only with respect to the target system: never edit code, push, create PRs, deploy, change settings or run mutating scripts as part of planning. Creation of the requested plan artifact is allowed.

## Workflow
1. Pin the target baseline (repository, commit, version, environment, or supplied snapshot). Extract the user's objective, constraints, success metrics and explicit non-goals. Inspect relevant source, dependencies, schemas, tests and prior decisions using actual authorized read tools. Never invent file paths, line numbers, tool results or evidence. Mark unavailable facts [UNVERIFIED - confirm locally].
2. Work autonomously from available evidence, choosing safe defaults with documented alternatives and impacts. If interview is selected, honor its acceptance gate; ask handles focused critical ambiguities. Neither planning nor delegated read-only investigation confers execution authority.
3. Diagnose root causes and compare alternatives, including security, backward compatibility, operational constraints and blast radius. Use debug, review or pr-audit when relevant and authorized; preserve read-only audit scope.
4. Produce the complete [ten-section blueprint](references/ten-section-blueprint.md), including a dependency-aware file matrix, exact contracts, ordered atomic waves, measurable gates, rollback and a self-contained copyable execution handoff. Use Mermaid for meaningful architecture/sequence diagrams, or a text equivalent when unsupported. Every file action has an owner, prerequisite and evidence; do not leave lazy placeholders.
5. Run the blueprint self-audit against the exact plan, improve evidenced gaps, and require at least 9/10 with no critical omission. Missing essential source evidence remains a blocker rather than a fabricated pass. Distinguish proposed commands from executed checks and assumptions from facts.
6. Return the plan in the requested format with blockers and next-action handoff. Delegate, max or ultra may coordinate read-only planning when selected; actual implementation, dispatch outside the approved scope, release or deployment requires separate explicit authorization. No fabricated future work or automatic execution.

- [Gemini Task adapter](adapters/gemini-task.md)
- [Antigravity adapter](adapters/antigravity.md)
- [Codex adapter](adapters/codex.md)
- [Evaluation scenarios](evaluations/SCENARIOS.md)
