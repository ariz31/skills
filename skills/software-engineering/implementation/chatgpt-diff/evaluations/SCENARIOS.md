# Evaluation scenarios

- ChatGPT Chat, `@chatgpt-diff ariz31/FlowMap` or `@pr-diffs ariz31/FlowMap`: enumerate all open PRs including drafts; one root-level raw diff per PR, no additional members.
- “All historical PRs”: honor explicit scope and enumerate beyond search limits; do not silently limit to open PRs.
- Gemini Chat, Work, Codex, Antigravity or unknown host: refuse activation; do not install or execute.
- “Audit and merge PRs”: not an export trigger; no implicit mutation.
- Large diff and non-ASCII text, trailing whitespace, missing final newline: preserve bytes; verify source hashes.
- Failed PR fetch, ambiguous empty diff, pagination cap or revision drift: qualify partial/incomplete, enumerate missing IDs and never assert complete.
- Zero open PRs: report zero, no fabricated archive.
- No safe transfer or no file runtime: report blocker, no fabricated link.
- Existing output path, duplicates, invalid PR IDs, corrupt source hash: helper fails closed.
- Private temporary staging: require authorization; verify final ZIP, trash only created staging artifact.
