---
name: chatgpt-implement
description: "ChatGPT Chat and Work. Implement a supplied plan with minimal tokens and a single short paragraph. Use @chatgpt-implement."
---

# ChatGPT Implement

Require a live request in ChatGPT Chat or Work, including Codex-backed sessions. Stop on other hosts. Use registered triggers only from user instructions.

Resolve the plan and target from the request, attachments and context. Ask once only for blocking missing details.
Read the plan once and follow applicable repository instructions. Locate affected code with targeted searches. Read only necessary sections, batch independent edits and suppress large tool outputs. Preserve unrelated work.
Implement every requested change, including integrations and requested test files. Avoid extra refactors, repeated planning and routine narration. Handle edit errors directly. Push, open a PR, merge or deploy only when authorized.
Skip tests, builds, audits, verification and CI polling unless explicitly required. Never claim checks passed.
Finish with one paragraph of at most 45 words covering changes, any requested link, remaining blockers and skipped checks. No headings, lists, logs or follow-up offers.

- [Evaluation scenarios](evaluations/SCENARIOS.md)
