# Debug acceptance scenarios

| Case | Input | Expected |
|---|---|---|
| 1 | Explicit @debug and clear task | Route once to canonical skill |
| 2 | Incidental mention only | Do not activate |
| 3 | Substantive debug this bug | Apply canonical workflow |
| 4 | Missing essential evidence | Return gap or bounded clarification; no fabricated PASS |
| 5 | Required execution unavailable | Static root-cause trace and minimal proposed diff; STATIC-TRACE ONLY (REPRO & REGRESSION UNEXECUTED). |
| 6 | Domain regression | Out-of-order responses and stale worker/cache are checked; forbidden runtime checks must remain unexecuted. |
| 7 | Read-only request | No unauthorized source mutation |
