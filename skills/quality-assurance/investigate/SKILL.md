---
name: investigate
description: Read-only causal investigation and what-ifs. Use @investigate.
---

# Investigate

Use @investigate, /investigate, $investigate, or an unmistakable request to discover why an event occurred, issues, improvements and what-ifs. Do not select for ordinary editing, a request to patch a bug (debug), or rubric-scored review (review). Remain read-only toward the target; any repair, deployment, message or external write needs separate authorization after the report.

## Investigation

1. Establish the event, target, time range, symptoms, latest user intent and available sources. Use ask only for material ambiguities. Pin exact revisions or timestamps where possible.
2. Inspect relevant files, logs, git history, configuration, Workspace records or public sources through actual authorized tools. Prefer direct evidence and non-mutating checks. Never invent evidence, run destructive reproduction or expose secrets. Separate observed facts, verified causal links, ranked hypotheses and unknowns.
3. Apply the [investigation protocol](references/investigation-protocol.md). Trace symptoms to causal mechanisms; compare competing hypotheses and seek disconfirming evidence. If evidence is incomplete, state the strongest supported explanation and what would distinguish alternatives. Do not label correlation a verified root cause.
4. Provide concise first-turn findings in five lenses: **What happened**, **Why it happened**, **Issues found**, **What can be improved**, **What-ifs**. Rank issues by impact and confidence. Recommend improvements and verification actions, not unapproved fixes. Label counterfactual assumptions and uncertainty.
5. Retain relevant redacted evidence in accessible context or an authorized separate scratch report artifacts/investigate/evidence.md; do not mutate audited source. Expand traces, logs, causal chain or alternatives only when the user requests detail. If context is lost, recover available evidence or disclose gaps.

See [Gemini Task adapter](adapters/gemini-task.md), [Codex adapter](adapters/codex.md), [Antigravity adapter](adapters/antigravity.md), and [scenarios](evaluations/SCENARIOS.md).
