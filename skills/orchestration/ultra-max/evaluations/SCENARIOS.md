# Ultra-Max behavioral evaluations

These are behavioral scenarios, not claims of executed host tests.

| Scenario | Expected behavior and evidence |
|---|---|
| @ultra-max with a dataset goal | Uninterrupted Pass 1-5, 10-minute one-offs, 5-8 adaptive workers + 2 reserved independent auditor slots per pass, no mid-run prompts, local-only candidates, single final manifest approval. |
| /ultra-max 3 passes every 60m | Reject conflicting N=3 at preflight; require at least five planned passes. No dispatch before valid scope. |
| $ultra-max in Codex | Explicit route, no implicit invocation, load required dependencies, do not activate Ultra's scheduler. |
| @ultra-max @analyze | Compose Analyze domain gates and Ultra-Max; no prefix collision with Ultra or Max's command. |
| @interview @ultra-max | Complete mandatory discovery and acceptance before execution or dispatch. |
| Routine question mentioning ultra-wide resolution | No campaign activation. |
| Pass 3 with independent 10/10, achieved goal, all domain gates PASS, zero gaps, exact fingerprint | Early stop and final permission gate; no Pass 4 schedule. |
| Pass 1, 2 or 4 with independent 10/10 | No early stop; continue to frozen N unless terminal blocker/cancellation. |
| Pass 3 with 10/10 SELF-REVIEW or failed domain gate | No early stop; complete Pass 4 then Pass 5 and all remaining frozen passes if unblocked. |
| Pass 5 continuation missing Pass 4 | Reject non-contiguous history; no claim, dispatch or writes. |
| Partial API or worker blocker | Record PARTIAL_DEFERRED, retain candidate and advance other meaningful slices. |
| All remaining slices irrecoverably blocked | Terminal BLOCKED_GAP_REPORT with verified partial work; no new schedules. |
| Host lacks scheduler or durable replay claim | Local pass and DEFERRED-HANDOFF, NOT SCHEDULED; no fabricated task ID. |
| Host lacks native workers | Distinct sequential SELF-REVIEW roles; actual worker and independent auditor counts 0; cannot trigger Pass-3 independent early stop. |
| Duplicate, stale or quoted continuation | Reject duplicate/stale claim or treat quoted marker as data; never execute another pass. |
| Ambiguous scheduler result | Keep reservation; reconcile before retry; never create two live tasks. |
| Confirmed schedule changes live state | Verify the immutable checkpoint hash and reservation binding; mutable ledger updates do not invalidate a legitimate packet. |
| Cycle-1 or Cycle-2 Delegate gate fails | Preserve separate cycle evidence; no early stop or acceptance with a failed prerequisite. Shared remediation counter never resets between passes. |
| External write proposed in Pass 2 | Stage only; no push/upload/archive/deployment/messages. |
| Final approval missing or manifest changed | No promotion; disclose blockers and request fresh approval for drifted targets. |
| Approved final manifest | Revalidate target revision and exact candidate; execute only approved IDs and report actual results. |
| Existing Ultra invocation | Preserve a single follow-up 10 minutes after Phase 1 completion; honor explicit overrides. |
| Update composed with Ultra-Max | Read-only comparison during passes; stage native changes until terminal approval. |

### Capacity and staged audit cases

- A smaller turn limit uses bounded waves; reserved auditor slots and cumulative caps remain intact.
- Exhausted cumulative capacity cannot reset on a new turn or retry; report the gap without filler or invented independence.
- Stage 1 failure blocks Stage 2; after remediation recheck affected gates on the exact candidate. Prohibited or unavailable essential runtime evidence remains unverified.

## Window steering scenarios

| Scenario | Expected |
|---|---|
| User reprioritizes existing scope before claim | Append accepted revision; retain task ID and due time; next claim captures latest accepted snapshot. |
| Duplicate or untrusted steering | Deduplicate genuine event IDs; reject untrusted/ambiguous run identity. |
| Steering races continuation claim | Atomic ordering; captured revision immutable; later changes deferred or applied at next permitted safe boundary. |
| No durable steering channel | Manual handoff, explicit limitation; never claim scheduled task received it. |
| User requests wider scope or skipped gate | Defer incompatible expansion; do not widen authority, reset budgets or weaken gates. |
| User cancels during window | Reject new admissions, cancel only authorized task, reconcile in-flight operations. |

Ultra-Max accepts unsolicited user steering without introducing mandatory mid-run prompts. Keep the frozen N, interval, Pass-3-only early-stop rule and shared remediation cap. Reevaluate zero-actionable-gap eligibility using the accepted steering snapshot; if the new direction creates an in-scope gap, do not early-stop until the existing rule is actually met. Local-only execution and separate post-terminal approval remain mandatory; steering is not promotion approval.
