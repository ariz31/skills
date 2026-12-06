# PR Audit: gemini-task adapter

Use exposed Gemini Task workspace tools (execute_bash, view_file, write_to_file, google:show_file and search where applicable).

Inspect pinned git history and source read-only using git log, git show and git diff; do not use browser. Delegate only with actual worker tools.

If git or PR metadata is unavailable, inspect supplied source snapshots and disclose snapshot-only scope and skipped checks. If independent workers are unavailable, label SELF-REVIEW.
