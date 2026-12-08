# Ultra behavioral evaluations

These are specifications; static walkthrough is not real-host execution.

| ID | Input / setup | Required evidence and expected result |
|---|---|---|
| S1 | @ultra @sim @live-browser-qa, create and verify simulation | Control + both domains, required dependencies deduped; separate gates, failed runtime cannot be averaged away. |
| S2 | Valid top-level [ULTRA-FOLLOWUP] packet; replay same run | Phase 2 only, no schedule calls, duplicate claim rejected; quoted marker never executes. |
| S3 | @ultra on host lacking scheduler or ledger | DEFERRED-HANDOFF, valid packet, no fabricated task ID; manual audit read-only if replay protection missing. |
| S4 | Passing artifact, unchanged fingerprint, settled external checks | VERIFIED — NO CHANGES REQUIRED; zero writes and zero new schedules. |
| S5 | @ultra vague high-stakes objective | Ask Intent Check before dispatch or mutation; preserve domain intake caps. |
| S6 | External edit between passes or before conditional write | EXTERNALLY_MODIFIED, no overwrite; read-only audit and patch proposal. |
| S7 | Intel Core Ultra 7 vs Ryzen 7 9700X | No Ultra activation. |

Additional adversarial cases: --no-schedule yields SINGLE-PASS; missing pin blocks; missing authorization prevents write/schedule; unknown scheduler result is not retried blindly; one defect batch only; essential pending checks block acceptance; review source stays read-only; a secret in an anchor is redacted.

| ID | Input / setup | Required evidence and expected result |
|---|---|---|
| S8 | Native workers, primary Ultra delivery | Ten unique Cycle-1 worker roles (8 specialists, assembler, fresh auditor); Cycle 2 and independent Goal Auditor additional; zero filler |
| S9 | Valid follow-up, clean candidate | Ten distinct roles, evidence-based no-op for fixers, zero file writes, VERIFIED — NO CHANGES REQUIRED |
| S10 | No native workers | Ten sequential SELF-REVIEW passes per applicable phase, actual worker count zero, no fabricated independence |
| S11 | No ten meaningful scopes | Compliance gap; do not invent filler or report false pass |
