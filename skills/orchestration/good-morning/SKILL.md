---
name: good-morning
description: Analyze authorized conversation timestamps to recommend a five-hour daily work-window anchor and recalibration; never change schedules without approval. Use @good-morning or /good-morning.
---

# Good Morning

## Activation
Use @good-morning, /good-morning, native $good-morning or unmistakable requests to optimize or recalibrate a five-hour daily work-window anchor. Casual greetings, unrelated alarms and ordinary time-management questions do not activate it. A recommendation is not evidence of a platform quota reset; never promise one or assume current provider rules.

## Procedure
1. Establish timezone (IANA identifier), the analysis date range, window length (default five hours), desired anchor and explicit permission scope. Read existing schedules without changing them if authorized. If history access is unavailable, request a timestamp export or use the documented sparse fallback.
2. Retrieve only relevant authorized conversation start timestamps; minimize data, exclude automated pings and duplicates, convert to local time with timezone-aware handling. Record source, range, qualifying counts and exclusions; never invent history.
3. Build the hourly histogram and rank all 24 candidate anchors using the [window optimization specification](references/window-optimization.md). Handle midnight, daylight-saving changes, zero counts, and ties. Return the best candidates, components and rationale with limitations.
4. For fewer than 15 qualifying conversations, recommend 07:00 local provisionally and disclose insufficient evidence. For recalibration, compare the existing anchor and candidate using the same data; change recommendation only if circular shift is at least one hour and score gain at least 0.03.
5. Show the proposed anchor, timezone, local recurrence and schedule text, current schedule diff and rollback. Existing schedules are never altered during library installation. A runtime schedule create, update, pause, resume or deletion requires explicit authorization for that exact action. Do not delete or duplicate schedules silently.
6. Execute only actual exposed authorized tools; verify their result and schedule ID, or return a manual snippet and mark NOT SCHEDULED. Do not infer a quota reset, bypass platform limits, or claim an automation exists without confirmation.

## Acceptance
Provide reproducible counts, component scores, candidate and baseline comparison, evidence limitations, and explicit schedule state. Do not reveal conversation contents or secrets. Distinguish a modeled work window from provider-enforced quota policy.

- [Gemini Task adapter](adapters/gemini-task.md)
- [Antigravity adapter](adapters/antigravity.md)
- [Codex adapter](adapters/codex.md)
- [Evaluation scenarios](evaluations/SCENARIOS.md)
