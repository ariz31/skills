# Workbook behavioral evaluation scenarios

Specifications for dry-run reasoning and real-host evaluation; documentation is not proof of executed tests.

| ID | Scenario | Required outcome |
|---|---|---|
| S1 | `@workbook` multi-chapter technical workbook (`>=4` chapters) | Conditional `delegate`, canonical 5-Part flow, 3-tier embedded visuals (`Figure 1..N`), `>=5` 1-page Master Worksheets, synced Lab Answer Keys, 4 Pull-Out Cheat Sheets, Capstone, 2-stage TOC + `>=20` bookmarks, `verify_workbook_pdf.py` PASS, and `>=95/100` gate. |
| S2 | `@ask @workbook` or `@ultra @workbook @analyze` | Finish Intent Check first (`max(0, 2 - already_asked)`), consume `analyze` tables/metrics unchanged, single top-level coordinator budget (`<=3` outer rounds), no nested dispatch or gate averaging. |
| S3 | Short 1-4 page lecture handout, slide deck, projected quiz, or IMRaD paper | Do NOT activate `workbook`; route to `handout`, `msdeck`, `zip-present`, or `manuscript` respectively. |
| S4 | Stage 1 draft PDF shows sparse page (`<350` chars) or 1-page worksheet overflow | Fail Stage 1 check, tighten CSS/layout so sparse pages = `0` and worksheets/cheat sheets fit 1 page each before Stage 2 TOC sync and bookmark injection. |
| S5 | Unembedded external image URL (`https://...`) or clipped Page 1 TOC number | Critical defect veto; embed compressed base64 data URI and apply Flexbox `justify-content: space-between` anti-clipping TOC rule. |
| S6 | Missing PNG renderer, headless PDF compiler, or independent sub-agents | Disclose `STATIC-CHECKED (VISUAL UNVERIFIED)`, deliver verified HTML marked incomplete if PDF uncompiled, or label `SELF-REVIEW` without independent workers; never fabricate PASS. |
