# Gemini Task adapter

- Detect `invoke_subagent`, `conversations:list` (`only_return_subagents: true`), `conversations:read`, `write_to_file`, `execute_bash`, and `google:show_file` before invoking them.
- Apply the Speed-First Bypass Gate before calling `invoke_subagent`. For single self-contained files (`<= ~1,000` lines, no heavy research or repo sweep), write directly via `write_to_file`, run a quick `execute_bash` sanity check, and present via `google:show_file`.
- When fanning out, launch 4 to 10 top-level workers concurrently via `invoke_subagent` with 2-5 word roles and self-contained briefs (never nest subagents). Instruct workers to write large slices under `artifacts/file_generation/ttl=63d/intermediate/<slice>` and return only a brief summary (`<= 5` lines) plus file path.
- On wakeup, call `conversations:list` with `only_return_subagents: true` and `conversations:read` to inspect every dispatched worker before consolidating. Fill any missing or failed slice directly without retry loops, stitch slices programmatically via `execute_bash` into `artifacts/file_generation/ttl=63d/output/<filename>`, run a quick syntax/format sanity check, and deliver via `google:show_file`.
- If native subagents are unavailable, execute directly in one shot or via sequential slices and explicitly disclose non-parallel execution and skipped formal audit.
