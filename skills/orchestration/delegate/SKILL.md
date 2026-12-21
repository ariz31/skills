---
name: delegate
description: Orchestrate multi-agent work with 3-6 adaptive workers, 1 reserved independent auditor slot, shared board coordination, and a strict 9/10 auditor gate. Use @delegate or /delegate.
---

# Delegate

Explicit `@infinite` modifies campaign defaults only: +5m, unlimited passes, no score-exit. Keep technical gates, bounded pass recovery, and host/user limits.

Use for explicit delegation, parallel agents, swarms, divide-and-conquer or complex specialized multi-part deliverables. Avoid unnecessary delegation for simple single-step work. Resolve critical ambiguity before dispatch; if Interview is selected, complete its discovery and acceptance gate; otherwise, if Ask is selected, finish its Intent Check.

Detect dispatch/status/messaging/workspace/delivery tools; use [Gemini Task adapter](adapters/gemini-task.md) if applicable. Without native workers use separate sequential role passes and label non-independent SELF-REVIEW; disclose if independence is mandatory.

## Workflow
With Improve or Persist, budget Phase 1 at most three builders or inline assembly; reserve cumulative auditor headroom. Rework uses at most two workers. Reserve auditor capacity before dispatch; separate per-turn concurrency from cumulative session/pass caps; static pre-audit precedes authorized targeted runtime checks.

1. Triage: Parallel Fan-Out (3-6 adaptive workers + 1 reserved independent auditor slot) for separable work; higher-order coordinators override the range, or Iterative Challenge Loop (Builder → Adversarial Challenger → Fixer) for tightly coupled tasks. Respect prerequisites and preserve completed verified work.
2. Freeze objective, constraints and output format. Record requirement IDs and evidence in shared board.md with conventions, interfaces and work/<worker-slug>/ scratch paths (or equivalent structured context). Give each worker **Owns / Must Not Touch / Done Criteria + Evidence** contracts with measurable resource ceilings. Avoid collisions and inconsistent terminology.
3. Dispatch independent workers concurrently if supported, with self-contained briefs and 2-5 word roles. On every wakeup check all workers and read completed outputs; re-task only stalled or failing workstreams. Choose meaningful scopes, never filler; report actual worker and auditor counts separately. The reserved auditor slot is never consumed by builders. Below the floor disclose the compliance gap.
4. Assemble verified outputs, offloading large multi-file deliverables to a dedicated assembler when available. Apply pre-audit format checks from the mandatory [audit contract](references/audit-contract.md): HTML layout/assets; Markdown headings/tables/links; code/data syntax and runnable completeness; PDF/DOCX/XLSX rendering or integrity/formulas. Use bytecode-free Python validation and programmatic summary counts before packaging exact candidates.
5. Dispatch the reserved fresh independent Strict Final Auditor where possible, with original request, constraints and exact artifact. Require actual verification evidence, respecting user test limits. Apply the audit contract's rubric (coverage 3, accuracy 3, format 2, polish 2). Output SCORE, VERDICT, PROOF, DEFECTS. PASS only at ≥9/10 with zero critical defects or unverified essential requirements. Deduct for every gap; no rubber stamps. Re-capture affected areas for screenshot defects.
6. On FAIL target listed defects to responsible workers/assembler, preserve accepted work and resubmit the revised candidate. A proven single-file cause permits a surgical fix, never skipping independent review. Stop blind retries after three consecutive cycles due to hard blockers (or earlier if impossible); report failing verdict, evidence and incomplete results. Deliver only the actual accessible file or requested format, with score and independence disclosure.

## Composition

With Sim, coordinate solver, UI and verification; retain its separate 95/100 gate.
Max owns shared cycles and retry budget; no nested coordinators or budget resets. Review's source remains read-only; remediation and Delegate's gate apply to the report, not its separate source verdict. Embedded components share the integrated final candidate, artifact ownership and independent skill gates. Load the mandatory audit contract for full workflow, verification, scoring and recovery details.


- [Antigravity adapter](adapters/antigravity.md)
- [Codex adapter](adapters/codex.md)

See [evaluation scenarios](evaluations/SCENARIOS.md).
