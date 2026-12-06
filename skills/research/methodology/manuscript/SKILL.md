---
name: manuscript
description: "Draft IMRaD research manuscripts with numerical reconciliation, verified citations, APA/IEEE formatting and a 95/100 audit. Use @manuscript or /manuscript."
---

# Manuscript

Draft a research manuscript from accessible source data, results and verified literature. Exclude standalone literature searches (`lit-review`), exploratory-only profiling (`analyze`) and casual summaries. Honor target venue, requested format and study design. Use at most two domain intake questions; reuse Ask's confirmed answers and count them toward that cap.

Reuse `ask` intake, verified tables from `analyze` and evidence matrices from `lit-review`. Use `delegate` for multi-section drafting, `max` for two-cycle verification, and `review` for read-only manuscript critique.

## Workflow
1. Freeze study design, target venue, reporting guideline, citation style, actual data/results and limitations. Follow [IMRaD guide](references/imrad-and-style-guides.md).
2. Create results_manifest.json with source-traceable result IDs, units, precision and provenance. Analyze only when authorized and actual data exist. Missing computations remain RESULTS PENDING COMPUTATION.
3. Draft title, abstract, introduction, methods, results, discussion and declarations. Use explicit placeholders for missing author metadata. Avoid causality beyond design.
4. Reconcile every numeric claim and repeated result across abstract, results, tables, captions and discussion using [reconciliation protocol](references/numerical-reconciliation-protocol.md) and packaged [scripts/reconcile_numbers.py](scripts/reconcile_numbers.py). Verify in-text references and reference-list parity; use only traceable sources.
5. Apply [audit protocol](references/audit-protocol.md) >=95/100 on exact manuscript. Inspect actual compiled/rendered output or disclose unverified rendering.

## Gate
Veto any invented results/citations, numeric drift, unsupported causal interpretation or fabricated compliance. Deliver supported partial manuscript when essential evidence is missing; never call it publication-ready.

See [evaluation scenarios](evaluations/SCENARIOS.md).

- [antigravity adapter](adapters/antigravity.md)
- [codex adapter](adapters/codex.md)
- [gemini-task adapter](adapters/gemini-task.md)
