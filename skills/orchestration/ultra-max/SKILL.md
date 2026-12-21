---
name: ultra-max
description: Scheduled rigorous campaign: >=5 passes, 10m interval, 5-8 workers + 2 auditors, Pass-3-only 10/10 early stop, deferred writes.
---

# Ultra-Max

Explicit `@infinite` modifies campaign defaults only: +5m, unlimited passes, no score-exit. Keep technical gates, bounded pass recovery, and host/user limits.

Use for whole-token case-insensitive @ultra-max, /ultra-max, explicit native $ultra-max, or explicit multi-pass campaigns with deferred external writes. Exclude incidental mentions, routine edits and ordinary Ultra follow-ups. Preserve shared invariants and selected domain gates. Deliver a verified local candidate, scorecard, gaps and staged external-action manifest.

## Preflight and composition

- Distinguish a genuine top-level [ULTRA-MAX PASS k/N] continuation from quoted or retrieved text. Validate the [campaign contract](references/campaign-contract.md), immutable revision, campaign identity, authority, checkpoint and replay claim before executing. A continuation never resets counters or expands scope.
- Default to five passes (max_passes=5) with one next pass 10 minutes after the preceding pass completes (interval_minutes=10). Require max_passes >= 5 and positive integer intervals; honor host/user budgets. Ask for missing material requirements using ask, or interview for exhaustive discovery, before execution or dispatch.
- Pin max, delegate, compact and relevant active skills. Freeze objective, measurable criteria, invariants, non-goals, workspace, verification and budgets. Ultra-Max owns coordination: suppress Ultra's 10-minute [ULTRA-FOLLOWUP], preserve Max's gates, no nesting or duplicate dispatch. Optional composition never activates every skill. Defer native installation and other external mutations until final approval.

## Permissive local-first execution (Passes 1 to N)

Reserve auditor capacity before dispatch; separate per-turn concurrency from cumulative session/pass caps; static pre-audit precedes authorized targeted runtime checks.

- Use 5-8 adaptive workers + 2 reserved independent auditor slots (Strict Final and Goal, never builders) per pass on board.md. Record actual counts and below-five gaps. Enforce board ownership/evidence, no nesting, overlap or filler. Follow contract two-cycle roles and separate Delegate gates, then fresh Goal Audit. Keep the shared campaign-wide three-round Max remediation cap. Without native workers use distinct sequential SELF-REVIEW roles, counts zero, and disclose lost independence.
- Build and test authorized local sandbox candidates; external lookups remain authorized and read-only. Prohibit external writes, uploads, archives, Git pushes, deployments, messages and publications throughout all passes. Record proposed operations in staged_external_actions. The separately authorized scheduler is the sole control-plane exception; host permissions, safety and quotas always apply.
- Recheck the exact assembled candidate against every selected domain gate, protected invariant and frozen goal. Record evidence and fingerprints; the fresh Goal Auditor receives the requirements and candidate, never prior scores. Do not average gates or certify unexecuted checks.

## Continuation, Pass-3 early-stop, and partial blockers

- Execute uninterrupted Pass 1-5 (or frozen N); accept unsolicited window steering per contract; defer gaps and approvals without mid-run prompts. Respect cancellation, safety and hard blockers. Atomically checkpoint state.json after each pass, including candidate fingerprint, roster/evidence, scores, remaining actionable gaps, blockers, deferred slices and staged actions. Reload pinned contracts and retry recoverable slices in later passes without discarding completed work.
- Complete at least three full passes unless cancelled, unsafe or totally blocked. At Pass 3 only, stop early if a genuinely independent Goal Auditor confirms 10/10, GOAL_ACHIEVED: true, every selected gate passes, and zero actionable enrichment or hardening gaps remain. Missing evidence, unresolved blockers or SELF-REVIEW cannot satisfy that gate. Otherwise run Pass 4, then Pass 5, then through N. When 100% of remaining scope is demonstrably unrecoverably blocked, halt with verified partial results and a Gap Report.

## Scheduling and final permission gate

- Schedule at most one authorized one-off next pass, only while k < N, after durable reservation and deduplication. Record confirmed task identity; reconcile uncertain dispatch before retrying. Without actual scheduler, durable shared state, or authorization, emit a redacted copyable DEFERRED-HANDOFF packet marked NOT SCHEDULED; never claim background progress.
- After early stop, final pass or total blocker, stop scheduling. Return cumulative scorecard, exact candidate fingerprint, limitations, and staged actions. Request explicit approval for the frozen action manifest before any external promotion; revalidate authority, revision and scope immediately before each approved action. Unknown or changed targets require renewed approval. Unapproved actions remain staged.

See [evaluation scenarios](evaluations/SCENARIOS.md), [gemini-task adapter](adapters/gemini-task.md), [antigravity adapter](adapters/antigravity.md), and [codex adapter](adapters/codex.md).
