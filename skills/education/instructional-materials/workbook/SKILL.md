---
name: workbook
description: Print-first PDF workbooks with visuals, labs, keys & 95/100 gate.
---
# Workbook

Build comprehensive, print-first A4 PDF workbooks, training manuals, and printable study books featuring accompanying editorial images, vector diagrams, hands-on labs, standalone 1-page master worksheets, pull-out cheat sheets, and nested clickable outline bookmarks. Activate for `@workbook`, `/workbook`, `$workbook`, or unambiguous requests for comprehensive PDF workbooks, training manuals, or printable study books. Do not activate for short 1-4 page lecture handouts or formula sheets (`handout`), 16:9 learning slide decks (`msdeck`), classroom projected quizzes (`zip-present`), standalone IMRaD research papers (`manuscript`), or general single-page PDF summaries.

## 1. Activation, intake, and composition

Identify audience, learner level, core subject, chapter scope, visual style, page budget, and citation/unit conventions. Keep standalone intake to at most 2 questions; when composed with `ask`, finish the Intent Check first and cap remaining workbook intake at `max(0, 2 - workbook_questions_already_asked)`. Lock one canonical numerical, symbol, and terminology baseline before drafting any chapter or worksheet.

- **Conditional `delegate`:** Mandatory for multi-chapter workbooks (`>=4` chapters) or multi-module books with labs, worksheets, and answer keys. Under `max`, `ultra`, or `super-ultra-mega-max`, share the single top-level coordinator's dispatch and retry budget (`<=3` outer rounds, Delegate `<=3` cycles) with zero nested sub-agents.
- **Upstream & audit composition:** Consume verified calculations, tables, and citations from `analyze` or `lit-review` unchanged without recomputing or contradicting verified figures; coordinate boundaries with `handout` without substituting formats. Under `review`, audited workbooks stay strictly read-only.
- **Runtime detection:** Probe Python, headless Chromium, PDF/image libraries (`pypdf`), and sub-agent availability before promising compiled PDFs, PNG visual inspection, or independent reviews.

## 2. Canonical 5-Part flow & three-tier visuals

Follow [workbook architecture](references/workbook-architecture.md) for the **5-Part Canonical Flow**:
1. **Part 1 (Front Matter):** Cover, Purpose & How to Use This Workbook, integer-synced Page 1 Table of Contents (flexbox `justify-content: space-between` anti-clipping rule), and Study Roadmap.
2. **Part 2 (Core Chapters & Labs):** Pedagogical chapters paired with numbered Hands-On Labs (`Lab 1..M`) and verified callouts.
3. **Part 3 (Reference & Practice Toolkit):** Deduplicated Swipe File, technical Glossary, and 5+ standalone 1-page Master Worksheets (`1-page` CSS lock, no multi-page bleed).
4. **Part 4 (Verification & Quick Reference):** Complete synchronized Lab Answer Keys (`Lab 1..M`) and 4 standalone 1-page Pull-Out Cheat Sheets.
5. **Part 5 (Capstone & Closure):** Capstone Score Sheet, Framed Certificate of Mastery, and Colophon.

Embed **Three-Tier Accompanying Visuals** with sequential `Figure 1..N` captions: Tier 1 cohesive AI editorial illustrations stored as compressed base64 data URIs (never external hotlinks), Tier 2 real-world reference diagrams or verified photos, and Tier 3 inline vector SVGs or `>=200 DPI` programmatic plots.

## 3. Two-stage print-first PDF build & bookmarks

Compile HTML/CSS to A4 PDF via headless Chromium in two deterministic stages per [workbook architecture](references/workbook-architecture.md):
- **Stage 1 (Dry Compilation & Audit):** Build draft PDF, inspect every page via [PDF verifier](scripts/verify_workbook_pdf.py) to confirm `0` sparse pages (`<350` extracted characters) and verify true page numbers of every Part, Chapter, Lab, Worksheet, Cheat Sheet, and Capstone.
- **Stage 2 (TOC Sync & Outline Bookmarks):** Inject exact integer Page 1 TOC numbers, recompile PDF, attach `>=20` nested clickable bookmarks via `pypdf.PdfWriter`, and re-run [PDF verifier](scripts/verify_workbook_pdf.py) on the final saved PDF.

## 4. Verification gate (>=95/100)

Load [audit protocol](references/audit-protocol.md) and [evaluation scenarios](evaluations/SCENARIOS.md). Run the deterministic PDF audit, verify zero P0/P1 defects, and inspect rendered PNG page previews across front matter, chapters, 1-page worksheets, and cheat sheets.

- **PASS:** Conjunctive `>=95/100` across Architecture & Completeness (25), Print Layout & Zero-Bleed Pagination (25), Accompanying Visuals & Diagrams (20), Technical & Pedagogical Rigor (20), and Metadata, TOC & Bookmarks (10), with zero critical vetoes.
- **Critical vetoes:** Sparse/orphan pages (`<350` chars), clipped TOC numbers, multi-page bleed on 1-page worksheets/cheat sheets, external hotlinked images, missing answer keys, desynced TOC/bookmarks, raw markdown leaks, or fabricated verification.
- **Fallbacks:** Without rendered PNG inspection, disclose `STATIC-CHECKED (VISUAL UNVERIFIED)`. Without headless PDF compilation, deliver verified HTML marked incomplete. Without independent sub-agents, run sequential passes labeled `SELF-REVIEW`.

Host deltas: [Antigravity](adapters/antigravity.md), [Codex](adapters/codex.md), [Gemini Task](adapters/gemini-task.md).
