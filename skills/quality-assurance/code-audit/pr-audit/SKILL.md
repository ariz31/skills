---
name: pr-audit
description: "Audit the last five merged PRs or recent merged changes directly on the codebase without browser use, score a 10-point rubric and produce a fix plan below 9/10. Use @pr-audit or /pr-audit."
---

# PR Audit

Audit the most recent five merged PRs by default, or user-specified merged range, against the current codebase. Read-only unless separate implementation authorization exists. Do not use a browser; route open/draft PR review to Review, live runtime QA to Live Browser QA and active defect remediation to Debug.

## Workflow
1. Pin revision and identify merged history from Git metadata; optional repository connector or gh for PR metadata; otherwise inspect supplied diffs/snapshots. Dated files and mtime are clues only, not proof of merge history. If history is unavailable, ask for range or report snapshot-only scope.
2. Inspect actual changed files, transitive callers, shared contracts and regressions introduced or exposed by changes. Verify actual current state; distinguish pre-existing defects.
3. Record per-PR ID, intent, revision, affected files, findings and score. Use [audit and fix-plan contract](references/audit-and-fixes-contract.md). Use independent lenses when Delegate is available and appropriate; otherwise disclose self-review.
4. Apply ten-point rubric. Report confirmed defects, risks and unverified evidence separately. Below 9/10 or critical veto, produce pr-audit-fixes.md containing minimal remediation and acceptance criteria. Do not execute fixes unless authorized.
5. Include exact verification mode and any prohibited or unexecuted tests, builds or runtime checks.

## Gate
No browser, no invented history or results, no unsupported PASS, no source edits without authorization. A high report-quality score cannot override a failing codebase verdict.

See [evaluation scenarios](evaluations/SCENARIOS.md).

- [antigravity adapter](adapters/antigravity.md)
- [codex adapter](adapters/codex.md)
- [gemini-task adapter](adapters/gemini-task.md)
