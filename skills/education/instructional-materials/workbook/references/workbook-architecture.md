# Workbook Architecture & Print Specification

## 1. Canonical 5-Part Structure

Every comprehensive workbook follows a deterministic five-part sequence so print pagination, cross-references, and study progression stay synchronized:

1. **Part 1: Front Matter**
   - Full-bleed or framed Cover Page (title, subtitle, edition, learner target, visual hero).
   - How to Use This Workbook + Prerequisite Checklist + Study Roadmap table.
   - **Page 1 Table of Contents:** Single synchronized directory listing Parts, Chapters, Labs, Master Worksheets, Answer Keys, Pull-Out Cheat Sheets, and Capstone with exact integer page numbers.
2. **Part 2: Core Chapters & Numbered Hands-On Labs**
   - Multi-chapter instructional body (`>=4` chapters for full workbooks) combining clear explanations, worked walkthroughs, and common-pitfall callouts.
   - Numbered practical labs (`Lab 1..M`) with explicit objectives, inputs, step-by-step instructions, and verification checkpoints.
3. **Part 3: Reference & Practice Toolkit**
   - Deduplicated **Swipe File** of reusable templates, checklists, or worked patterns.
   - Alphabetical **Glossary** defining core terms, symbols, and units consistently with the chapters.
   - **5+ Standalone 1-Page Master Worksheets**, each strictly locked to one A4 page.
4. **Part 4: Verification & Quick Reference**
   - **Complete Lab Answer Keys** synchronized 1-to-1 with `Lab 1..M` and Master Worksheets.
   - **4 Pull-Out Cheat Sheets**, each strictly locked to one standalone A4 page for quick printing.
5. **Part 5: Capstone & Closure**
   - **Capstone Score Sheet** with rubric criteria and self-assessment thresholds.
   - **Framed Certificate of Mastery** and **Colophon** (edition, provenance, tooling, and non-certification educational notice where applicable).

## 2. Three-Tier Accompanying Visuals

- **Tier 1 (Editorial Illustrations):** Cohesive domain illustrations generated or supplied at consistent palette/aspect, compressed locally (JPEG/PNG/WebP), and embedded as self-contained `data:image/...;base64,...` URIs so the HTML/PDF has zero external network dependencies.
- **Tier 2 (Reference Diagrams & Photos):** Real-world reference figures or architectural schematics properly attributed and embedded offline.
- **Tier 3 (Programmatic Vector & Data Visuals):** Inline SVGs and `>=200 DPI` matplotlib/Python charts using shared typography and canonical symbols.
- All figures carry sequential captions (`Figure 1`, `Figure 2`, ..., `Figure N`) and crisp contrast in print.

## 3. Print-First CSS Locks & Anti-Clipping Rules

- **Page Geometry:** `@page { size: A4; margin: 16mm 15mm 18mm 15mm; }` (or explicit print margins matching running headers/footers).
- **1-Page Worksheet & Cheat Sheet Lock:** Wrap each standalone worksheet and pull-out cheat sheet in a dedicated page container (`page-break-before: always; page-break-after: always; break-inside: avoid; max-height: ...`) tuned so content fits cleanly onto **1** physical A4 page with zero overflow onto a trailing sparse page.
- **Anti-Clipping TOC Row Layout:** Format TOC entries using Flexbox (`display: flex; justify-content: space-between; align-items: baseline; gap: 12px;`) with `flex-shrink: 0` on the right-aligned integer page number so long chapter titles never clip or wrap page numbers off the margin.
- **Orphan & Break Hygiene:** Apply `break-after: avoid` to headings and `break-inside: avoid` to figure cards, callout boxes, and compact tables so nothing splits awkwardly across page boundaries.

## 4. Two-Stage Build, TOC Sync & Clickable Bookmarks

1. **Stage 1 (Dry Build & Page Discovery):** Compile HTML to draft PDF via headless Chromium (`--headless --print-to-pdf` or Playwright `page.pdf(format="A4", print_background=True)`). Run `scripts/verify_workbook_pdf.py` to detect sparse pages (`<350` extracted characters) and extract exact 1-based page numbers for every section anchor.
2. **Stage 2 (Integer TOC Injection & Outline Bookmarks):** Populate the Page 1 TOC with exact integer page numbers from Stage 1, recompile the final PDF, verify TOC page numbers did not shift pagination, and attach hierarchical clickable bookmarks (`>=20` outline entries covering Parts, Chapters, Labs, Worksheets, Answer Keys, Cheat Sheets, and Capstone) using `pypdf.PdfWriter().add_outline_item(...)`.
3. **Final Verification:** Re-run `scripts/verify_workbook_pdf.py` on the final saved PDF and inspect rendered PNGs of key pages before certification.
