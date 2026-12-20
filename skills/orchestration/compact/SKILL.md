---
name: compact
description: Compress a conversation into a lossless-for-execution checkpoint with verbatim anchors, state tags, dead ends and redaction. Use @compact or /compact.
---

# Compact

Create a lossless-for-execution checkpoint of accessible conversation. Activate only on explicit checkpoint/handoff intent, not ordinary summaries. Read-only default; no source mutations or downstream execution. Export only on explicit request.

## Step 0 — Triage
Standard (default), dev (code focus), lite (<=300 words), delta (changes since prior checkpoint), json (strict JSON), optional -> target seed. See [output contract](references/output-contract-and-modes.md). Disclose incomplete history. Use `campaign` mode to preserve immutable hashes, `DIR-XX`, the sequential QA lock and protected unrelated schedule IDs.

## Step 1 — Extraction
Preserve exact paths, SHAs, branches, URLs, commands, symbols, versions, quantities with units and error strings except secrets. Latest confirmed state wins; retain superseded choices only to prevent regression. Tag each claim or artifact [verified], [created], [edited], [failed], [blocked], [inferred] or [unverified]. Never mark unrun checks verified. Record dead ends as Attempt -> Failure -> Why abandoned. Redact credentials, keys, passwords, cookies and private keys as [REDACTED: KEY_NAME], even inside URLs or traces.

## Step 2 — Output
One four-backtick Markdown fence (json fence in json mode), eight sections:
1. Handoff Header & Metadata: mode, target, repo/branch/commit, checkpoint.
2. Objective & Frozen Scope: goals, non-goals, acceptance criteria.
3. Confirmed Decisions & Constraints.
4. Technical Specs, Facts & Verbatim Anchors.
5. Artifacts & Workspace State.
6. Dead Ends & Rejected Approaches.
7. Open Issues, Blockers & Unverified Items.
8. Immediate Next Steps & Continuation Prompt: ordered steps, optional seed.
Lead with block; omit commentary except missing tool or export path. Longer fence when embedded four-backtick content requires it. Seed never launches target.

## Step 3 — Self-audit
Check exact anchors, latest-wins, tag honesty, dead-end/blocker completeness, secret redaction, fence/JSON/seed validity. Block emission until leaked secret, fabricated anchor or verified tag, broken fence, dropped active override or unauthorized mutation is fixed. Never imply full history if inaccessible.

- [Gemini Task adapter](adapters/gemini-task.md)

- [Antigravity adapter](adapters/antigravity.md)
- [Codex adapter](adapters/codex.md)

See [evaluation scenarios](evaluations/SCENARIOS.md).
