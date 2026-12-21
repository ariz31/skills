---
name: megacook
description: "Seven workers, one rolling auditor, one pass by default. Explicit modifiers can repeat. Use @megacook."
---

# Megacook

Use only when the owner invokes a whole `@megacook`, `/megacook`, or `$megacook` command. A quoted name, command-definition question, or routine edit is not activation. This is a single-run workflow, not adaptive Delegate, audit-free Fast, or a multi-pass campaign.

## Freeze the work

Finish `ask` intake first when acceptance criteria, ownership, inputs, or permissions are unresolved. One root owns the verified baseline, acceptance tests, integration order, and external writes. Define seven disjoint lanes even when the work has fewer natural sections: split by aspect, such as sources, implementation modules, verification, compatibility, and packaging. Give each lane a concrete output, writable paths, dependency/version pins, and evidence requirements. Keep overlapping source edits under a single lane; downstream consumers wait for the pinned interface.

Freeze `work/board.md` before dispatch. For `task-01` through `task-07`, record scope, paths, assignment, revision, evidence, audit rounds, and state: PENDING, RUNNING, READY, IN_REVIEW, REVISE, APPROVED, CAPPED, or BLOCKED. Keep `work/audit-log.md` append-only. Workers write only in their assigned `work/task-0N/`; do not copy credentials or restricted data into handoffs. The auditor reads candidate artifacts and yields verdicts to the root; the root owns board transitions and integration.

## Dispatch and rolling review

Default to one root, seven parallel workers, and one persistent independent auditor. Reserve auditor capacity before fan-out. Respect actual host permissions and available slots: fill the permitted headroom, stagger the remaining lanes, and record execution mode. If no delegation is available, execute the lanes locally only when useful and permitted; label checks as self-review and report independent sign-off unavailable. Never invent workers, verdicts, or evidence. No nested coordinators.

As ready lanes arrive, send the auditor one batch of immutable paths/digests, expected criteria, and evidence. Do not wait for slow unrelated lanes. For each exact revision, the auditor returns APPROVE or REVISE with the failing criterion, evidence, and smallest corrective action. Route changes back to the lane and re-audit only changed or affected decisions. Allow at most three revisions per lane after the initial attempt. A changed revision invalidates the prior approval. Keep a blocked/capped lane explicit; never silently count it as passed. If the auditor dies, recover its role from the log without resetting budgets or allowing self-approval.

## Integration and completion

For shared monoliths, `task-01`–`task-06` produce nonoverlapping patch specs; `task-07` is sole Integrator. Assign one `RUNTIME_QA_OWNER` for sequential software-browser checks. Keep reserved independent audit capacity.

Assemble approved lanes in dependency order; run all applicable domain and end-to-end checks on the integrated candidate. The same auditor checks the exact assembled revision, joins, and highest-risk interactions. Allow at most two integration fix rounds and recheck the affected lanes and the integrated candidate. Report any essential blocker, unverified gate, or bounded partial delivery rather than claiming sign-off. Include the exact deliverable, evidence, and unresolved items. Only the root can commit, publish, or otherwise act externally, and only within existing authorization.

By default run **one pass**, including rolling subtask reviews and final integration, then stop. Repeat only under explicit co-invocation with `persist`, `improve`, `infinite`, `ultra-max`, or `super-ultra-mega-max`. The selected parent retains stopping, authorization and scheduling; never start an extra coordinator or schedule independently. Apply `compact` for a concise checkpoint, not to suppress evidence or gates. See the matching host adapter and [acceptance scenarios](evaluations/SCENARIOS.md).

- [Gemini Task adapter](adapters/gemini-task.md)
- [Codex adapter](adapters/codex.md)
- [Antigravity adapter](adapters/antigravity.md)
