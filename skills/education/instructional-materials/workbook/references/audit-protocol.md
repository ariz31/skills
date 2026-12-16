# Workbook Audit Protocol

## 1. Exact-Candidate Audit Rubric (100 Points)

Evaluate the exact final saved PDF (and source HTML when available). Award points only from observed tool, script, and visual evidence.

| Criterion | Points | Required Evidence |
|---|---:|---|
| Architecture & Completeness | 25 | Complete 5-Part canonical structure: Front Matter, Chapters + `Lab 1..M`, Swipe File, Glossary, `>=5` Master Worksheets, complete Answer Keys, `4` Pull-Out Cheat Sheets, Capstone, Certificate, Colophon |
| Print Layout & Zero-Bleed Pagination | 25 | `0` sparse/near-empty pages (`<350` chars), zero clipping/overflow, strict 1-page fit on every worksheet and cheat sheet, clean heading/callout breaks |
| Accompanying Visuals & Diagrams | 20 | Self-contained offline images (no broken external URLs), coherent three-tier visual mix, `>=200 DPI` plots/inline SVGs, sequential `Figure 1..N` captions, crisp legibility |
| Technical & Pedagogical Rigor | 20 | Accurate explanations, consistent symbols/units/baseline, verified calculations/code snippets, 1-to-1 Lab-to-Answer-Key synchronization, zero raw markdown/template leaks |
| Metadata, TOC & Bookmarks | 10 | Page 1 integer TOC matches actual PDF page indices (`0` drift), `>=20` hierarchical clickable outline bookmarks (`pypdf`), valid A4 dimensions |

## 2. Critical Defect Veto List

A workbook **FAILS** regardless of numeric score if any critical defect is observed:
- Any sparse or orphan trailing page (`<350` extracted characters, excluding intentional cover/divider if explicitly exempted in spec; default requires `0` sparse pages).
- Multi-page overflow on any standalone 1-page Master Worksheet or Pull-Out Cheat Sheet.
- Missing or desynced Page 1 TOC numbers, clipped page digits, or fewer than `20` clickable outline bookmarks on full multi-chapter workbooks.
- Any unembedded external image URL (`http://`/`https://` `<img src>`), broken image asset, or distorted aspect ratio.
- Missing or mismatched Lab Answer Keys, contradictory numerical values across chapters/worksheets, or fabricated citations.
- Raw Markdown artifacts (`**`, `###`, unrendered fenced blocks) or template placeholder text (`TODO`, `TBD`, `Lorem ipsum`) in the PDF text.
- Unexecuted essential checks reported as passed.

## 3. Deterministic Verification Procedure

1. **Automated PDF Audit:** Run `python3 scripts/verify_workbook_pdf.py <workbook.pdf> --json` (read-only `pypdf.PdfReader`). Confirm:
   - Non-empty SHA-256 digest and readable PDF stream.
   - Expected A4 page dimensions (`~595 x 842 pt`).
   - Zero sparse pages below threshold (`--min-chars 350`).
   - Embedded image count and sequential `Figure 1..N` checks.
   - Outline bookmark count (`>=20`) and valid page destinations.
   - Zero raw markdown/placeholder hygiene hits.
2. **Rendered PNG Inspection:** Render representative PDF pages (Cover, Page 1 TOC, sample chapter spread, 1-page Master Worksheets, Pull-Out Cheat Sheets, Certificate) to PNG via `pdf2image`/`pypdfium2`/Playwright/Chromium and visually inspect them for overlap, clipping, contrast, and alignment.
3. **Cross-Artifact Parity:** Confirm every Lab (`Lab 1..M`) has a matching Answer Key entry and every TOC entry resolves to its true PDF page.

## 4. Remediation & Capability Fallbacks

- When `delegate`, `max`, or `ultra` is active, assign listed defects to responsible builders under the single coordinator's shared retry budget (`<=3` outer rounds, Delegate `<=3` cycles) and re-run the full verification suite after fixes.
- Evaluate all co-active gates conjunctively without averaging scores.
- **Honest Fallbacks:**
  - If PNG page rendering is unavailable, report `STATIC-CHECKED (VISUAL UNVERIFIED)` and block full visual layout certification.
  - If headless PDF compilation is unavailable, deliver verified HTML marked `INCOMPLETE (PDF UNCOMPILED)`.
  - If independent sub-agents are unavailable, execute sequential audit passes labeled `SELF-REVIEW`.
