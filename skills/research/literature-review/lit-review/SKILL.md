---
name: lit-review
description: "Conduct systematic or scoping literature reviews with verified DOIs/URLs, PRISMA-lite screening, synthesis matrices and a 95/100 audit. Use @lit-review, /lit-review or @litreview."
---

# Lit Review

Produce evidence-grounded systematic or scoping reviews and evidence matrices. Do not claim systematic retrieval when only supplied papers or search snippets are available. Intake at most two domain questions total; with Ask reuse confirmed choices and subtract already asked questions from two.

## Workflow
1. Freeze research question, protocol and eligibility; record actual databases, queries, dates and scope. Follow [search and screening](references/search-and-prisma-protocol.md).
2. Retrieve and verify each source DOI/URL and metadata; read available full text or abstract, explicitly label verification tier: VERIFIED-FULLTEXT, VERIFIED-ABSTRACT-METADATA or USER-SUPPLIED. No UNVERIFIED-MEMORY citations.
3. Deduplicate, screen and track exclusions. Reconcile PRISMA-lite counts with packaged check_citation_table.py; distinguish records, reports and studies.
4. Build evidence matrix and theme-based synthesis with contradictions, methodological quality, limitations and gaps. Follow [synthesis and verification](references/synthesis-and-citation-verification.md).
5. Return requested format with reproducible search log, matrix, citations and limitations; apply [audit](references/audit-protocol.md) >=95/100 and zero critical vetoes. No unsupported generalization.

## Fallback
If retrieval is unavailable, use supplied sources only or return protocol plus empty matrix labeled SEARCH-UNEXECUTED; do not invent results or citations.

See [evaluation scenarios](evaluations/SCENARIOS.md).

- [antigravity adapter](adapters/antigravity.md)
- [codex adapter](adapters/codex.md)
- [gemini-task adapter](adapters/gemini-task.md)
