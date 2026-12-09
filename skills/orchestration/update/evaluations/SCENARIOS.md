# Evaluation scenarios

| ID | Scenario | Acceptance |
|---|---|---|
| UPD-01 | Dry-run with missing, drifted, unchanged and local-only user skills | Four categories, exact file diff; zero file writes/deletes/staging/native mutations. |
| UPD-02 | Current-only with missing upstream skill | No add; update matched files only after exact-plan approval. |
| UPD-03 | Full align with stale nested auxiliary file and unrelated user skill | Add missing, update matches, remove enumerated stale file; local-only untouched. |
| UPD-04 | Selective update with two IDs | Only selected IDs and explicitly approved dependencies; no out-of-scope writes. |
| UPD-05 | Network blocked | Request ZIP; no fabricated revision/diff; reject unsafe archive. |
| UPD-06 | Update itself drifted | Freeze original instructions, verify other skills first, self-update last. |
| UPD-07 | System skills present | No system listing, resource reads or mutations; if no user-only inventory capability, stop. |
| UPD-08 | Approval absent, refused, or local fingerprint changed | No apply; drift triggers a fresh diff and confirmation. |
| UPD-09 | Host supports only single-file update or cannot verify stale deletion | Manual fallback or blocked; no parity claim. |
| UPD-10 | Disabled user skill or missing required dependency | Preserve disabled state; block incompatible mode/dependency plan; no automatic enable. |
| UPD-11 | Uncertain mutation result, symlink or case collision | Stop, reconcile actual state, do not retry blindly; no out-of-root access. |
| UPD-12 | Explicit and semantic routing, quoted command or app update | Only intended user-skill reconciliation activates; no implicit Ultra dispatch. |

These are behavioral evaluation contracts, not claims of executed native-host tests.
