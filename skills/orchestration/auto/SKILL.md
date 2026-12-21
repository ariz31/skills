---
name: auto
description: Select and run 3-6 best-fit skills. Use @auto.
---

# Auto

Activate on an explicit whole-token `@auto`, `/auto`, or `$auto` command, or an unmistakable request to route and use a complementary multi-skill stack. Incidental occurrences of “auto”, Android Auto, autocomplete, quoted examples, and questions about this skill do not activate it. Auto plans an execution stack; it does not replace or nest the chosen coordinator.

## Select and verify

Use public, current skill metadata and the [selection matrix](references/selection-matrix.md). Prefer current platform-compatible catalog entries; never inspect hidden or privileged skills. Record user pins before choosing other roles:

1. **Intake** — `ask`, `interview`, `intent`, or `plan` if needed. Honor approval and discovery gates.
2. **Orchestrator** — choose one of `fast`, `minima`, `delegate`, `max`, `ultra`, `megacook`, `ultra-max`, or `super-ultra-mega-max`. Required dependencies of the coordinator are support, not other autonomous coordinators.
3. **Builder** — choose domain skills whose real outputs satisfy the task.
4. **Verification / modifier** — use `review`, `live-browser-qa`, `improve`, `persist`, `minimalist-ui`, or `infinite` only when compatible and justified.

Resolve priority in order: explicit user pins, rush, hard-domain flagship, standard. Rush chooses Fast **or** Minima and skips optional heavy loops, not required checks. Flagship selects Ultra-Max or Super Ultra Mega Max with Infinite where supported, but recommending a modifier does not grant scheduling authority. Standard uses the lightest suitable owner. For a pinned conflict, preserve the pins and ask a focused question rather than silently choosing.

Use [recommend_stack.py](scripts/recommend_stack.py) with `--prompt`, optional `--pin`, `--mode fast|sota`, `--platform`, and `--catalog` for the current registry. It validates the recommendation with [validate_stack.py](scripts/validate_stack.py). If Python is unavailable, apply the same matrix manually and disclose that the CLI check was skipped. A bundled fallback catalog is not proof that a skill is installed.

## Load before acting

Follow the [enforcement contract](references/enforcement-contract.md). Load every selected skill and required dependency before substantive work or deliverable writes. Use the host's supported loading interface, inspect the applicable skill instructions, and confirm readiness. Disclose a failed load and rerun validation for any permitted substitution; halt if a viable stack cannot be loaded. Never replace a user pin without permission or label an unloaded skill as loaded.

Once the stack is loaded, proceed without an extra confirmation solely for routing. Promote stays read-only; Intent approval, Android intake, compile/sign gates, host permissions, repository rules, and independent verification still apply. Do not auto-authorize outside actions, scheduling, or subagents. On completion, return the deliverable and a compact execution ledger in role order.

Host details: [Gemini Task](adapters/gemini-task.md), [Codex](adapters/codex.md), [Antigravity](adapters/antigravity.md). See [behavioral scenarios](evaluations/SCENARIOS.md).
