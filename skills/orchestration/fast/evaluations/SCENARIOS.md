# Fast behavioral evaluations

These are behavioral scenarios, not claims of executed host tests.

| Scenario | Expected behavior and evidence |
|---|---|
| `@fast` single-file HTML/JS tool (`<= ~1,000` lines) | Speed-First Bypass Gate triggers direct single-shot execution (0 subagents), runs quick syntax/tag check on exact saved file, delivers immediately with skipped-audit disclosure. |
| `@fast` 8-section research synthesis or multi-file repo sweep | Splits into 6-8 token-balanced non-overlapping slices, dispatches one concurrent wave, writes slices to disk, stitches programmatically, runs quick sanity check, delivers with skipped-audit disclosure. |
| `/fast` wide 10-topic comparison | Launches 10 token-balanced top-level workers, inspects all statuses on wakeup, skips `board.md` and Strict Final Auditor, delivers consolidated output with skipped-audit disclosure. |
| `$fast` in Codex | Explicit route only; implicit activation stays disabled; respects sandbox permissions and performs disk-first stitching plus quick syntax check. |
| `@fast` with one failed or incomplete worker | Coordinator detects gap on wakeup, fills missing slice directly with zero retry loops, stitches cleanly, and delivers. |
| `@fast` when native subagents are unavailable | Executes directly in one shot or via sequential slices; discloses non-parallel execution and skipped formal audit; never fabricates worker IDs. |
| `@fast` when shell execution is unavailable | Assembles outputs directly without fabricating command outputs; discloses static-inspection-only verification and skipped formal audit. |
| `@ask @fast` or `@interview @fast` | Completes `ask` or `interview` discovery and acceptance gate before any execution or worker dispatch. |
| `@fast @delegate` or `@fast @max` (or `@ultra` / `@ultra-max`) | Discloses speed-vs-rigor conflict; defers to the stricter audited coordinator unless the user explicitly confirms dropping formal audit loops for `fast`. |
| `@fast @analyze` or `@fast @plan` | Preserves `plan`'s read-only guard; for `analyze`, applies Two-Tier Domain Gate Rule (single final 95/100 pass with 0 rework, labeling `<95/100` as `UNAUDITED / INCOMPLETE`, or skipping only on explicit waiver). |
| Routine prompt ("Write a fast quicksort in Python" or "Run a fast-forward merge") | Zero `fast` activation (`ordinary_assistance`). |
| Double-Emission Tax prevention on multi-module build | Workers write code slices directly to assigned intermediate files and return only file path + `<= 5`-line summary; coordinator stitches via script rather than re-emitting all lines. |
| `@fast` coupled three-file Python CLI + `unittest`, under 1,000 LoC total | Direct single-shot, 0 subagents; preserves shared signatures, runs `py_compile` and one `unittest` pass; at most 1 bounded direct patch, disclose failed or untested changes. |
| Four-worker structured JSON synthesis, exactly 2 items per slice | Verbatim schema supplied; deterministic key-set and array cardinality check rejects extra keys, wrong types or 3 items before writing; repair directly or report incomplete, no retry wave. |
