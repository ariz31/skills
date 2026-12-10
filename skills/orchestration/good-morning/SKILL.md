---
name: good-morning
description: Concisely analyze authorized conversation timestamps to recommend a five-hour daily work-window anchor and recalibration; never change schedules without approval. Use @good-morning or /good-morning.
---

# Good Morning

## Activation
Use @good-morning, /good-morning, native $good-morning or unmistakable requests to optimize or recalibrate a five-hour daily work-window anchor. Casual greetings, unrelated alarms and ordinary time-management questions do not activate it. A recommendation is not evidence of a platform quota reset; never promise one or assume current provider rules. Default to strict concise output (no headings, tables, filler or recaps); expand only on explicit requests for details, breakdown, table, scores, audit, or full report.

## Procedure
1. Establish timezone (IANA identifier), the analysis date range, window length (default five hours), desired anchor and explicit permission scope. Read existing schedules without changing them if authorized. If history access is unavailable, request a timestamp export or use the documented sparse fallback.
2. Retrieve only relevant authorized conversation start timestamps; minimize data, exclude automated pings and duplicates, convert to local time with timezone-aware handling. Track source, range, qualifying counts and exclusions internally (surface on opt-in breakdown or when material to limitations); never invent history.
3. Build the hourly histogram and rank all 24 candidate anchors using the [window optimization specification](references/window-optimization.md). Handle midnight, daylight-saving changes, zero counts, and ties. Return only the winning anchor and score by default; omit multi-candidate tables, component scores, and long rationales unless the user opts in.
4. For fewer than 15 qualifying conversations, recommend 07:00 local provisionally and disclose insufficient evidence inline as `provisional <15`. For recalibration, compare the existing anchor and candidate using the same data; change recommendation only if circular shift is at least one hour and score gain at least 0.03. Report recalibration in one line; sparse history retains the current anchor without mutation.
5. Summarize the proposed anchor, timezone, schedule state, and compact inline diff (plus rollback when mutating) within the mode's line cap. Existing schedules are never altered during library installation. A runtime schedule create, update, pause, resume or deletion requires explicit authorization for that exact action. Do not delete or duplicate schedules silently.
6. Execute only actual exposed authorized tools; verify their result and schedule ID and confirm in one line, or return a one-line manual snippet and mark NOT SCHEDULED. Do not infer a quota reset, bypass platform limits, or claim an automation exists without confirmation.

## Output Formats

- Daily ping: 1 line, <= 20 words, 0 tool calls. `Good morning! 5h window: {anchor} (next windows: {t+5h}, {t+10h}, {t+15h}).` Compute local clock windows when configuring the prompt; use the approved bare-minimal option `Good morning.` (<= 5 words). Never imply quota resets.
- Setup/manual: <= 3 short lines, <= 60 words. `Anchor: {HH:00} {IANA_TZ} (Score {score:.2f}, n={N} over {days}d{, provisional <15}).` Then `Schedule: {state/proposal + compact diff, or NOT SCHEDULED}.` Optional: `Reply "approve" to {action}, or "details" for full breakdown.`
- Weekly recalibration: 1 line, <= 30 words. `Recalibration ({days}d, n={N}): kept {curr} {TZ} (Score {curr_s:.3f} vs {cand} {cand_s:.3f}; no change).` Or `Recalibration ({days}d, n={N}): recommend {curr} -> {cand} {TZ} (Score {curr_s:.3f} -> {cand_s:.3f}); reply "approve" to update.` Sparse: `Recalibration ({days}d, n={N}): kept {curr} {TZ} (insufficient data <15; no change).`
- Pause/resume/delete/override: 1 line, <= 25 words. `Confirm {action} for "{schedule_name}" ({diff_or_target})? Reply "approve" to proceed.` After verification: `{Paused|Resumed|Deleted|Updated} "{schedule_name}" ({new_state_or_diff}; verified).`
- Explicit details, breakdown, table, scores, audit, or full report requests unlock reproducible counts, exclusions, candidate/component table, baseline comparison, DST/evidence limitations and full diff/rollback. Never invent missing scores; use unavailable markers. Brevity never overrides informed authorization or material safety/evidence disclosure; if an exact diff cannot fit, provide necessary detail before approval.

## Acceptance
Enforce default line/word caps with zero Markdown headings, tables, filler or recap paragraphs. Retain reproducible counts, component scores, candidate and baseline comparison and evidence limitations for opt-in; always disclose actual schedule state. Do not reveal conversation contents or secrets. Distinguish a modeled work window from provider-enforced quota policy.

- [Gemini Task adapter](adapters/gemini-task.md)
- [Antigravity adapter](adapters/antigravity.md)
- [Codex adapter](adapters/codex.md)
- [Evaluation scenarios](evaluations/SCENARIOS.md)
