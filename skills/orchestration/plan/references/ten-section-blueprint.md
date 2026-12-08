# Ten-section implementation blueprint

Use this backbone without dropping sections; mark genuinely inapplicable items N/A with reason.

1. Executive summary: metadata/date, baseline, problem, goals with measurable outcomes and explicit non-goals.
2. Current-state analysis: inspected evidence, root causes, affected files and dependency/flow diagram. Identify confirmed versus unverified facts.
3. Assumptions/open decisions: ID, default, rationale, impact, concrete alternative and fallback.
4. Architecture/design: target design, rejected alternatives, compatibility and blast radius; Mermaid architecture or sequence diagram when useful.
5. File manifest: path/artifact, create/modify/delete/no-op, exact responsibility, dependency, owner and verification; include detailed contracts and avoid speculative paths.
6. Data/schema/contracts/auth/config: migrations, API payloads, versioning, authorization, secrets handling and compatibility; use exact proposed interfaces where justified.
7. Ordered atomic execution waves: prerequisites, file changes, dependency graph, verification per wave, green-main policy and commit/PR strategy.
8. Edge cases and risks: scenario, trigger, consequence, expected behavior, mitigation and recovery; identify destructive actions and explicit approval gates.
9. Verification and evidence: exact runnable commands, prerequisites, test cases, expected exit/result, regression, security and reproducibility; label commands not run. Never invent outcomes.
10. Rollout, observability, rollback, binary definition of done and a copyable self-contained execution prompt; include scope/authority, pinned baseline, wave steps, verification, blockers and required final evidence.

## Self-audit (10 points)
Score 1 each for goal/scope, source grounding, root cause, architecture, file-level specificity, contracts/security, ordered execution, edge-case safety, runnable verification, rollout/rollback/DoD/handoff. Deduct for gaps; require >=9/10 and zero critical defects or unresolved essential requirements. A self-review is not an independent audit. Handoff commands are proposals, not evidence of execution.
