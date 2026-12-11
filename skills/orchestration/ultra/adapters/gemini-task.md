# Ultra — Gemini Task

Reuse the pinned Max and Delegate Gemini Task adapters for worker lifecycle and the Compact adapter for redacted handoff. Inspect actual exposed tool signatures; no nested workers.

| Portable operation | Mapping when actually exposed | Fallback |
|---|---|---|
| Primary execution / fresh auditor | Max and Delegate worker tools | Sequential role passes; SELF-REVIEW |
| Durable artifact | Authorized Git or Workspace write; verify resulting revision | Inline result and explicit persistence gap |
| One-off follow-up | Native task scheduler with durable deduplication and explicit authorization | DEFERRED-HANDOFF packet; no invented task ID |
| Live verification | Live Browser QA adapter or actual URL fetch | STATIC-ONLY or UNVERIFIED, not runtime PASS |

Never schedule Phase 2 from a continuation. Use the contract's atomic reservation/claim and revision-conditional write rules; if the exposed tools cannot enforce them, use read-only manual continuation. A fresh session alone does not prove independence. No implicit installation or source changes.

For Ultra Cycle 1 and Phase 2, dispatch 5-8 adaptive workers + 2 reserved independent auditor slots per phase as specified in the follow-up contract using actual exposed native worker tools; check actual worker identities and outputs, run integration/audit after evidence collection. Cycle 2 and the primary Goal Auditor are separate. Without native workers use distinct sequential SELF-REVIEW passes per phase, report actual counts and independence limitation. No filler, nested dispatch, extra remediation batch, or writes on a clean follow-up.
