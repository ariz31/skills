---
name: improve
description: Three fresh auditors, unanimous >=9.4/10, bounded retries.
---

# Improve

Explicit `@infinite` modifies campaign defaults only: +5m, unlimited passes, no score-exit. Keep technical gates, bounded pass recovery, and host/user limits.

## Activation and scope

Explicit @improve, /improve, or $improve only. Ordinary prose is not activation. Recover the user's current objective, accepted constraints, exact candidate and permitted actions; use ask for material unresolved intent. Apply the [auditor loop contract](references/auditor-loop-contract.md) in full. Build or locate the candidate within existing authority; never modify read-only targets or make external writes without approval.

## Audit and remediation

- Before every wave, including after fixes, run a fast local pre-check against the exact candidate: applicable syntax/build, offline CDN/network, viewport overlap, console/runtime errors and prior defect regressions. Target 60-90 seconds; fix failures locally within authority and recheck before dispatch. For non-runtime artifacts use applicable schema, links and requirements checks. Sweep applicable beats/presets across lighting before dispatch. Record PASS, FAIL, or unavailable checks and evidence; block dispatch if mandatory checks fail or are unavailable. Bound repeated pre-check failures. When minimalist-ui is explicitly active, execute its >=95/100 DOM, offline, typography and hard-veto checks before dispatch.
- Freeze and fingerprint the candidate; record active skill contracts and mandatory gates. Check actual free worker headroom once before dispatch (Gemini Task nominal cap 10, respect actual lower limits). With >=3 slots spawn three; with two use 2 + 1 stagger; with one use 1 + 1 + 1, waiting for confirmed completion and capacity before each next batch. With zero slots, unknown headroom without safe admission, or any rejected spawn, checkpoint immediately, invalidate the partial wave and enter continuation. Do not poll or emit orphaned WAITING_FOR_SUBAGENTS; only await confirmed active current-wave workers on the normal successful dispatch path.
- Reserve three fresh independent auditors per complete wave. Give each only the immutable candidate, goal, constraints, active skill contracts and its lens. No prior scores, findings, worker history or private ledger. A checks correctness, bugs and completeness; B realism, craft and usability; C acceptability, user intent and active-skill compliance. Require each score >=9.4/10, zero blockers, and verified mandatory gates; no averaging, rounding up or missing evidence.
- Retire all auditors after reports; never re-message or reuse them. Deduplicate defects, repair authorized gaps and repeat pre-check. Changed fingerprints require three fresh auditors. Without independent workers use three distinct sequential SELF-REVIEW lenses, independent count 0; no independent PASS.

## Continuation and composition

After two failed complete waves in the current session, zero capacity or any spawn rejection, immediately checkpoint and trigger continuation five minutes after checkpoint/pass completion if actual scheduler, authorization, durable state, finite budget and replay protection exist. Do not start a third failed-wave cycle in that session. Deduplicate by task and continuation identity before creating one one-off; otherwise report NOT SCHEDULED and manual handoff. Preserve cumulative counts, steering and scope; reset only session-local counters on validated new session. Enforce schema v2: maximum three continuation hops, two consecutive non-improving scored waves, recurring fixed defect or external/spec blocker halts automatic work. Deliver best verified artifact, defects and exact missing decision. User-authorized cap extensions are ledgered. Honor cancellation and stricter budgets.

Delegate, Max, Ultra and Fast own Phase 1 build only; use the contract's phase matrix, reserve capacity and hand off if fewer than three slots remain (always after Ultra's required work). Delegate rework uses <=2 workers; its single auditor is non-terminal. Preserve mandatory builder gates; omit only redundant optional audits. If persist and improve compose, one loop uses the stricter >=9.7/10 gate with skill compliance. Ultra-Max or Super-Ultra-Mega-Max owns 10-minute scheduling and clean-session terminal/early-stop verification; suppress nested five-minute timers. Standalone Ultra transfers ownership only after required work and pending follow-up reconcile. Preserve all stricter gates, caps and authority. Fast cannot silently waive rigor. Ask precedes execution; Compact may checkpoint.

## Delivery

Report actual auditor count, fingerprint, each score, pre-check evidence, compliance, remaining defects and actual continuation status. Deliver verified artifact or clearly incomplete result.

See [Gemini Task adapter](adapters/gemini-task.md), [Codex adapter](adapters/codex.md), [Antigravity adapter](adapters/antigravity.md), and [scenarios](evaluations/SCENARIOS.md).
