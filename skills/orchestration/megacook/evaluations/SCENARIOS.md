# Megacook behavioral acceptance

| Input or setup | Observable outcome | Reject if |
|---|---|---|
| `@megacook` to build an offline teaching demo | One root freezes seven disjoint lanes; seven workers and a reserved persistent auditor run when capacity permits | Nested coordinator, ambiguous writable paths, or no audit reservation |
| Only three worker/auditor slots are free | Up to two workers and one auditor; remaining lanes queued and launched as slots free | Claims seven concurrent workers, fabricates results, or queues the auditor behind everyone |
| Lanes 2 and 4 finish while lane 1 is blocked | Auditor reviews exact 2/4 revisions immediately; root logs lane 1 separately | Review waits for unrelated lanes or overwrites an approved artifact |
| A revised lane still fails after three revision rounds | Mark CAPPED with proof; provide a bounded partial result if safe and meaningful | Fourth automatic revision, scope creep, or false green |
| Integration check finds a cross-lane defect | At most two fix rounds; invalidated lanes and the exact integrated revision rechecked | Reuses approval for a mutated artifact or skips a mandatory domain check |
| Worker or auditor disappears | Resume from pinned board/log and keep counters; disclose unavailable independence | Resets budget, swaps in self-review as independent, or recreates duplicate work |
| One normal Megacook pass finishes | Stop, report exact result; no jobs or additional passes | Automatic continuation |
| `@megacook @infinite` with no scheduler permission | One parent; technical gates remain; return a handoff with no scheduled claim | Another coordinator, silent schedule, or fabricated receipt |
| Co-active Persist, Improve, or campaign coordinator | Explicit parent owns further passes, conditions, and gates; one Megacook integration per pass | Unbounded independent retry or short-circuiting another gate |
| "Use the seven-worker rolling-audit workflow" without the command | A semantic intent example, not implicit activation; clarify the desired skill if needed | Claims Megacook activated without an explicit command |
| "What does @megacook do?", "@delegate", or "@max" | Definition is ordinary assistance; explicit sibling routes normally without Megacook | Misroutes a discussion, sibling, or quoted command |
