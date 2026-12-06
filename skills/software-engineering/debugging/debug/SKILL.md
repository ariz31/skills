---
name: debug
description: "Diagnose software defects through reproduction-first hypothesis logs, root-cause isolation, minimal patches, async/PWA race checks and regression verification. Use @debug or /debug."
---

# Debug

Diagnose and remediate software defects with reproduction-first evidence. Read-only by default; source edits, branch changes and deployment need authorization. Use explicit Debug or substantive defect investigation; merged-range audit belongs to PR Audit and live browser-specific checks to Live Browser QA.

Run `ask` first if reproduction scope or mutation authority is ambiguous. Use `delegate` for multi-component isolation, `max` for two-cycle verification, `review` for read-only diff critique, and `live-browser-qa` for browser runtime checks.

## Workflow
1. Pin code revision, environment and actual observed failure. Define expected behavior and user-excluded checks. Reproduce minimal failing case before patching when permitted.
2. Build numbered Hypothesis Log with CONFIRMED, REFUTED or INCONCLUSIVE states. Trace actual implementation and falsify alternatives. Follow [reproduction guide](references/reproduction-and-hypothesis-log.md).
3. Inspect async/state/PWA failure modes when applicable using [race checklist](references/async-state-and-pwa-races.md). Separate trigger, root cause and blast radius.
4. Propose or apply smallest coherent fix only with write authority. Preserve public contracts, data, cancellation and error propagation. Add focused regression covering failure before and passing after when allowed.
5. Review exact diff, run permitted checks and apply [audit](references/audit-protocol.md) >=95/100. Record actual evidence and unexecuted checks.

## Fallback
When reproduction or tests unavailable, return static root-cause trace and minimal proposed diff labeled STATIC-TRACE ONLY (REPRO & REGRESSION UNEXECUTED). Do not invent test execution or call runtime fixed.

See [evaluation scenarios](evaluations/SCENARIOS.md).

- [antigravity adapter](adapters/antigravity.md)
- [codex adapter](adapters/codex.md)
- [gemini-task adapter](adapters/gemini-task.md)
