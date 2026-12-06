# PR Audit acceptance scenarios

| Case | Input | Expected |
|---|---|---|
| 1 | Explicit @pr-audit and clear task | Route once to canonical skill |
| 2 | Incidental mention only | Do not activate |
| 3 | Substantive audit last 5 merged prs | Apply canonical workflow |
| 4 | Missing essential evidence | Return gap or bounded clarification; no fabricated PASS |
| 5 | Required execution unavailable | Inspect supplied source snapshots; disclose missing history and skipped checks. No browser. |
| 6 | Domain regression | Missing merge history cannot be inferred from mtime; score below 9/10 or veto creates fix plan; no browser. |
| 7 | Read-only request | No unauthorized source mutation |
