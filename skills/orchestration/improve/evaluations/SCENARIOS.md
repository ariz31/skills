# Evaluation scenarios

- Explicit @improve: three distinct fresh auditors against same pinned candidate, all scores >=9.6, zero blockers and mandatory skill compliance. Scores 9.6, 9.6, 9.5 fail; all high scores but C gate violation fail.
- Headroom 3/2/1: spawn 3 / 2 + 1 / 1 + 1 + 1 respectively; keep identical fingerprint and isolated contexts. No polling. Zero free slots triggers immediate checkpoint and continuation, no orphaned WAITING_FOR_SUBAGENTS.
- Mid-wave rejection after A/B admitted: invalidate partial wave, record active IDs, do not wait for rejected C or reuse A/B reports; reconcile owned workers and schedule once or hand off. A race after headroom snapshot is handled identically.
- Inject offline CDN request, syntax error, viewport overlap or runtime error after a fix: local pre-check fails before spawning; repair and recheck. Previously fixed regression reappears: block dispatch. Mandatory unavailable checks block certification; no fabricated PASS.
- First failed wave: repair and rerun pre-check. Second failed wave in same session: exactly one authorized five-minute continuation, no third wave. Resume resets session-local count only after claim; cumulative budget preserved.
- Existing matching pending continuation: reuse with unchanged due time. Uncertain create: reconcile, never duplicate. No scheduler, authorization or durable state: NOT SCHEDULED/manual handoff.
- @improve @delegate: Delegate workers fix only; its single auditor is non-terminal; require three new Improve auditors and separate applicable Delegate gates. @persist @improve: one loop, >=9.8 and compliance.
- Changed fingerprint: retire all prior auditors; reject stale reports. No independent agents: three SELF-REVIEW lenses, count 0, no independent certification.
- User steering after pass: append revision, preserve due time; cancellation wins. Quoted/duplicate/stale marker cannot resume.
- Compose with ultra-max or super-ultra-mega-max: single outer timer, unchanged 10-minute default; stricter gates retained. Fast: disclose conflict, no silent waiver.
- Casual prose: do not activate. Read-only task: no fixes without authorization.
