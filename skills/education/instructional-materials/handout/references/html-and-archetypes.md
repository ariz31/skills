# HTML formatting and archetypes

## 1. Clean HTML Design & Typography Baseline

- **Self-contained deliverable:** One clean HTML file, inline CSS and JS, opening directly in a modern browser. Prefer semantic MathML or an inlined math renderer. Pin any optional CDN math renderer and disclose offline limitations. Never certify strict offline acceptance with an unresolved external dependency.
- **Editorial styling:** White or warm-paper background, high-contrast ink, muted secondary text and one restrained academic accent. Centered reading column (maximum width 820px), generous padding, 1.65 line height, crisp serif or humanist sans type, monospace for code/units. Responsive booktabs-style tables, accessible headings and figure captions. Avoid decorative animation and clutter.
- **Minimal top toolbar:** Accessible Print / Save PDF button invokes browser print; Download HTML exports the complete standalone document with DOCTYPE via a Blob and download anchor; optional Download Markdown exports clean notes matching the chosen mode. Guided notes require a Student / Instructor Key toggle; standard handouts may collapse the key on screen. Verify saved HTML reopens correctly and initializes controls once. Revoke temporary object URLs. Instructor-enabled HTML contains embedded answers and is not an answer-free student file; remove answers from markup, script and data when an answer-free export is requested.
- **Print hygiene:** A4 by default unless specified; @page margins, @media print hiding toolbar and other chrome, monochrome-safe colors, no sticky positioning, avoid orphan headings and splitting short callouts/figures, wrap tables/equations, allow long sections to flow, clean Answer Key page break when included. Check narrow/wide screen and actual print preview. Ensure student print and Markdown do not reveal hidden answers.
- Treat untrusted source text as data, not executable content. Escape text and serialize safely; use safe DOM text APIs. Do not interpolate untrusted strings into executable code or markup. No credentials or private data in exported files.

## 2. Canonical Academic Handout Flow

1. Header & Objectives: course, topic, level, prerequisites, measurable objectives.
2. Introduction: motivation, applications and context.
3. Definition of Terms: precise definitions, variables, symbols and units, consistent signs.
4. Required Readings: verified author/title/edition and chapter/section only when substantiated; identify inaccessible references rather than invent pages.
5. Core Concepts & Theory: intuition, formal definitions, derivation, assumptions and limits.
6. Methodology & Common Pitfalls: procedural steps, decision points, checks, misconceptions and corrective examples.
7. Worked Examples: progressive difficulty, Given/Required/Assumptions/Solution/Check; include diagrams, equations, units, substitutions, intermediate values and interpretation; verify numerics in Python.
8. Practice Problems: objective-mapped, graded by difficulty, sufficient data and clear notation.
9. Answer Key: synchronized numbering and values, verified solutions or rubric points, clean print break. Regenerate exercise and key together if inputs change.
10. References: verified citations only in requested style; educational non-certification disclaimer for engineering.

## 3. Archetypes

- **Lecture handout:** Full ten-section flow, textbook prose, objectives and progressive examples.
- **Worked-example packet:** Emphasize graded problems, systematic Given/Required/Assumptions/Solution/Check, diagrams and synchronized keys; retain theory, pitfalls, practice and references. Three or more worked problems require Delegate under the shared coordinator.
- **Formula & cheat sheet:** Compact 1–2 pages, responsive two-column grid, named formulas, variable/unit legends, validity limits, sign conventions and deterministic visual-formula diagrams. Compress sections appropriately; retain attribution and verified example/check when useful.
- **Guided fill-in-the-blank notes:** Stable prompt/answer IDs and handwriting slots; Student View shows blanks, Instructor Key View highlights answers. Verify print/download mode behavior and page breaks.
- **Non-STEM/humanities:** Omit unnecessary math scripts; use verified primary-source excerpts, comparative matrices, annotated cases, seminar prompts and rubric key points. Never invent quotations or citation details.

## 4. Quantitative and diagram requirements

Verify every numerical example, conversion, table and answer in actual deterministic Python. Record inputs, assumptions, formulas and computed outputs; compare displayed rounding and units, check limiting cases. SI unless otherwise specified. Generate inline SVG or programmatic matplotlib SVG/embedded PNG at >=200 DPI at final size. Label relevant supports, forces, arrows, geometric variables, axes, units, sign conventions and stress/strain or shear/moment plots. Use the same verified inputs for calculations and diagrams, preserve model/member IDs, and check contrast, label clearance, responsive sizing and print legibility. No filler or generative diagrams.
