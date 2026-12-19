---
name: max
description: Run demanding tasks through two Delegate cycles (4-7 adaptive workers + 2 reserved independent auditor slots), a fresh 10/10 Goal Audit and bounded remediation. Use @max or /max.
---

# Max

Explicit `@infinite` modifies campaign defaults only: +5m, unlimited passes, no score-exit. Keep technical gates, bounded pass recovery, and host/user limits.

Max coordinates execution; deliver the outcome.


With Sim, preserve its separate 95/100 gate on the integrated candidate and shared remediation cap.

## Activation and preflight

Use for explicit commands (case-insensitive whole tokens), or clearly requested high-rigor multi-cycle execution. Do not trigger on incidental uses of "max", mathematical maximums, simple factual questions, or routine edits unless explicitly selected. If no task is known, ask for the objective. Honor scope, output format, permissions, and test restrictions. No mutation or external action without authorization.

Load required canonical skill `delegate`, its audit contract, and [goal audit contract](references/goal-audit-contract.md). Resolve relevant domain/artifact skills at the same registry revision. If Interview is selected, complete its discovery and acceptance gate before implementation or dispatch; otherwise, if Ask is selected, complete its intent confirmation. Missing required instructions are a compliance blocker; retrieve them or disclose inability. Detect actual worker, workspace, execution and verification capabilities; use [Gemini Task adapter](adapters/gemini-task.md) only on that host when supported.

## Execution

Reserve auditor capacity before dispatch; separate per-turn concurrency from cumulative session/pass caps; static pre-audit precedes authorized targeted runtime checks.

1. Freeze the original goal, requirement IDs, exclusions, artifact format, authorized actions, domain constraints, evidence and acceptance tests. Define a shared board and execution budget. Pin source revisions. One coordinator owns dispatch, integration and all retries; never nest subagents.
2. **Delegate cycle 1 — build:** Use 4-7 adaptive workers + 2 reserved independent auditor slots (Strict Final and Goal; never builders); Ultra overrides the worker range. Apply Delegate contracts, assembly and exact-candidate 9/10 gate. Preserve accepted workstreams and evidence. Keep the candidate internal; no premature delivery or publication. If the cycle cannot pass, stop on a hard blocker; otherwise use the bounded rework policy below.
3. **Delegate cycle 2 — adversarial improvement:** Provide the original requirements, exact cycle-1 candidate, and relevant evidence to fresh challengers or separate role passes. Reassess omissions, assumptions, correctness, integration and real usability. Repair only evidenced defects; do not rebuild good work or manufacture changes. Reassemble and apply Delegate's 9/10 gate to the revised candidate, retaining separate evidence for both cycles.
4. **Independent Goal Auditor:** When supported, dispatch a fresh auditor not involved in either cycle; provide original requirements, exact candidate identifier/content and verification access, not prior scores or desired findings. Assess actual goal fulfillment, including applicable domain gates. Use the goal audit contract; require 10/10, GOAL_ACHIEVED true, no unresolved defects or unverified essential requirements, and all selected skill gates on the same final revision. Share evidence across gates, not scores. Perfect scores are scoped.
5. **Bounded remediation:** On rejection, target identified defects through the coordinator using Delegate's worker contracts. Recheck affected requirements, integration and any invalidated gate on the revised candidate; obtain a fresh goal audit when independent review is available. Allow at most three outer remediation rounds total, inclusive of rejected cycle gates; do not restart both full cycles or grant each nested skill a new retry budget. Delegate's internal targeted attempts must fit the shared execution budget, its own hard-blocker policy and the outer bound; stop earlier when blocked or further work is impossible. An outer round is one coordinated fix batch plus re-audit, not one per worker. Initial planned cycles and initial goal audit are not outer remediation rounds.
6. Deliver only the exact accepted artifact using the actual available mechanism. Report gates, verdict, actual worker/auditor counts, independence, evidence and limits. If exhausted, incomplete, or blocked, return useful verified partial results with the Gap Report; do not call them complete or certified.

## Fallback and critical defects

Without native workers, perform two distinct sequential role-based Delegate cycles and a separate holistic self-audit; record mode SELF-REVIEW, never invent agent identities or tool results. A 10/10 self-review is a scoped self-review result only; if independent verification is explicitly required, its absence blocks acceptance. Missing essential verification blocks PASS. Respect user exclusions on tests and distinguish allowed static evidence from unexecuted runtime checks. Unauthorized mutation, omitted required steps, invented proof, stale artifact evidence, failed selected gates, or presenting incomplete work as accepted are critical defects. A user-requested read-only review remains read-only even under Max; the candidate is the report, not the reviewed source.

See [evaluation scenarios](evaluations/SCENARIOS.md).


- [Antigravity adapter](adapters/antigravity.md)
- [Codex adapter](adapters/codex.md)

