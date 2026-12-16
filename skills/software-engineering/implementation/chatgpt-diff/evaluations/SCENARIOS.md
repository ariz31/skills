# ChatGPT Diff scenarios

- In both ChatGPT Chat and Codex-backed ChatGPT Work, @chat-gpt-diff and @pr-diffs export all open PRs including drafts across pages. Return only the ZIP link, one raw diff per PR. Never mutate the repo or upload externally.
- Explicit verification requires SHA-256, CRC, membership and revision checks. Report mismatches without claiming success.
- On truncation use local Git only if available. Otherwise exclude incomplete bytes, name missing IDs and mark remaining ZIP PARTIAL. No matches means no ZIP.
- Reject other hosts. Questions about aliases do not trigger exports.
