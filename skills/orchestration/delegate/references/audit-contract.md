# Strict Final Auditor contract

## Adaptive capacity and two-stage audit

Before builder dispatch, reserve one independent auditor role for standalone Delegate, two for Max, Ultra and Ultra-Max. The outer coordinator owns shared reservations once. Deduct reserved auditor capacity from actual host capacity before selecting meaningful workers; reserve additional actual launches for fresh re-audits. A role slot is not a free launch. Builders never consume auditor reservations.

Track per-turn active/concurrent capacity separately from cumulative session, phase, pass and campaign launch, token, tool and time limits. Record available capacity, reservations, consumed launches, remaining capacity, actual active workers/auditors and sequential role passes on the board/checkpoint. Recalculate before dispatch, retry and phase transition; use bounded waves, never reset cumulative caps on a new turn. No filler, invented agents or independence. Below-floor scope/capacity is a disclosed gap; use permitted SELF-REVIEW or verified partial delivery. Essential independent gates remain unverified.

Stage 1: exact-candidate static/contract checks, requirements, schema, syntax/types, safety, formatting and focused allowed unit checks. Fix failures before Stage 2. Stage 2: relevant authorized targeted runtime/integration/visual/WebGL checks; scope repeat checks to changed surfaces and affected invariants. Record stage, commands, results, fingerprint and limitations. Missing essential evidence vetoes PASS; prohibited checks stay prohibited. Apply both stages to affected cycles, phases, passes and remediation without resetting caps. Fresh auditors receive original requirements and actual evidence, not prior scores. Clean candidates incur no speculative writes.

Audit the exact candidate artifact and original user request. Do not grade the producer's summary alone. Record artifact path/revision, audit mode (independent or self-review), and each requirement's evidence.

| Criterion | Maximum |
|---|---:|
| Requirement coverage | 3 |
| Accuracy and grounding | 3 |
| Format appropriateness | 2 |
| Polish and clarity | 2 |
| Total | 10 |

## Critical-defect veto

A score >= 9 is necessary but not sufficient. Fail if an essential requirement is omitted or unverified, a material engineering or calculation error exists, sources/evidence are fabricated, the requested artifact is unusable, or a critical safety/security constraint is violated. Deduct for lesser defects. Distinguish executed tests, static inspection, and unavailable checks. Do not run tests expressly excluded by the user; use appropriate allowed verification and explain what remains unverified.

## Report format

AUDIT MODE: INDEPENDENT or SELF-REVIEW
ARTIFACT: exact path/revision or content identifier
SCORE: X/10
VERDICT: PASS or FAIL
PROOF: checks actually performed and results
DEFECTS: numbered findings with requirement ID, severity, evidence and correction
TRACEABILITY: requirement → evidence → pass/fail/unverified

A self-review may report a score and verdict, but never claim independence. If a genuinely independent audit is explicitly required, its absence is a blocker. Re-audit after changes, using the revised artifact. No fabricated evidence.

## Execution and bounded rework
Use 3-6 adaptive workers + 1 reserved independent Strict Final Auditor slot, never consumed by builders; higher-order coordinators override the range. Report actual counts separately, use zero filler, and disclose any below-floor gap. Choose parallel fan-out for independent workstreams or Builder → Challenger → Fixer for tightly coupled tasks. Clarify hard blockers before dispatch. Assign each worker exact ownership, forbidden changes, done criteria and evidence IDs; track isolated scratch paths and shared contracts on a board or equivalent structured context. On every wakeup inspect all worker states. Replace only failed slices; preserve accepted evidence. For 4–6 workers, optionally verify cross-worker consistency midway. Use a separate assembler for large outputs when supported. Verify actual artifact format and save the exact deliverable before audit. No nested subagents. Route defects to responsible workers, re-audit the revised artifact and honor the shared retry cap. Stop blind retries on hard blockers; return a Gap Report, not a certified deliverable. Verify file availability before linking.

## Composition boundaries

When used by a higher-order coordinator such as Max, run the requested cycle under the shared execution budget and keep intermediate accepted candidates internal until the outer gate is resolved. Do not create nested worker coordinators or independently reset retry budgets. When used by Review or a read-only audit, workers inspect only the audited source; remediation targets the report, not the source, unless the user separately authorizes source edits. Apply the 9/10 gate to the requested deliverable (the report for an audit), not to the source's separate verdict. When embedded in a larger artifact, coordinate on the integrated final candidate and honor all selected skill gates and artifact ownership.

## Producer/consumer interface freeze

Before parallel implementation of coupled modules, record versioned producer/consumer interface contracts on the shared board: exact return shape and nested keys, types, units, nullability, ownership/disposal, error behavior, fixtures and integration owner. Both producers and consumers acknowledge the same revision; changes require coordinated contract revision and targeted integration re-verification before merging work. For Three.js texture bundles, explicitly distinguish wrapper objects from Texture instances and require isTexture validation on selected material-slot values. Stage 1 checks representative valid/invalid/missing values and interface consistency; Stage 2 exercises actual integration/rendering where authorized and required. Syntax-only checks cannot certify runtime texture bindings or animation performance.

## Session headroom when Improve is active (v1.2.2)

When composed with Improve (or its stricter shared Persist loop), budget <=3 Delegate builders or inline assembly rather than consuming a nominal host's session launches. Count actual remaining cumulative slots, not only concurrent slots; reserve the mandatory independent Delegate auditor and three fresh Improve auditors per planned wave, including feasible second-wave headroom (3 + 1 + 3 + 3 = 10 only when that many launches really remain and no other consumers exist). Allocate extra assembly/fix or audit launches only if the remaining budget permits; otherwise inline authorized assembly or checkpoint to the loop owner's clean session. On fewer slots, reduce builder fan-out or use inline assembly, disclose any unmet independent requirements, and preserve mandatory gates, no fabricated auditor/reused context, no nested timers. Recalculate before dispatch, remediation and handoff; the one Delegate auditor never substitutes for an Improve lens. Rework remains <=2 workers; preserve the outer coordinator's stricter reservations and caps.

### Resource limits and screenshot defects

Record the agreed peak budget, measurement method, scene/viewport and exact candidate before work (for example draw calls, frame time or memory). Test the worst relevant view and treat an exceeded budget as a failed gate. For a user-supplied screenshot defect, capture a comparable close-up with the same viewport, view/state and affected area; include before/after evidence and surrounding context. If evidence isolates one root cause to one file, hand off a surgical patch and rerun the impacted checks. Escalate if scope widens; preserve final independent audit and thresholds.

## Bytecode-free validation, counts and optional junction inspection

Run Python validators and test commands with `PYTHONDONTWRITEBYTECODE=1`. Use `ast.parse` for syntax-only checks without writing bytecode. Direct `py_compile` still writes despite that flag; if required, set `PYTHONPYCACHEPREFIX` to a private temporary directory outside the candidate/source tree. Before packaging assert zero `__pycache__` directories or `*.pyc` files in the inputs (for example, `test -z "$(find skills -name '__pycache__' -o -name '*.pyc')"` for repo skill inputs). If any are found, stop packaging and rebuild in a clean authorized staging area; do not delete unrelated files.

Derive file, executed test and skill word counts programmatically from the exact candidate, build/package manifests, validator output and test summaries. Keep counts by category (including skips) and distinguish planned checks from executed results. Recompute after a changed artifact; never copy an old total by hand.

For high-detail 3D/BIM, an optional human spot-check after automated macro QA uses 2-4 screenshots of high-risk junctions (for example opening/lintel bearing, stairwell clearance and MEPF penetrations). Record view and issue evidence on the exact candidate. Never invent a human review, block routine delivery for an optional check, or substitute it for a mandatory domain or independent gate.
