# HTML Formatting, Instructor Notes, and Text Mode

## 1. Scope and skill boundaries

- **`mcq` owns** psychometrically audited multiple-choice item banks, printable/exportable **HTML Mode** exam sheets with rich **Instructor Notes**, and clean import-ready **Text Mode** (`.txt` / Aiken) files.
- **Boundary vs `zip-present`:** Use `zip-present` (not `mcq` HTML Mode) when the user wants a projected 16:9 classroom quiz slideshow (one question per slide, zero embedded answers, dark/light classroom themes, and optional ZipGrade answer-key shading). `mcq` HTML Mode is a scrollable, print-first editorial exam document with a Student/Notes toggle and multi-format export controls.
- **Boundary vs `handout` and `msdeck`:** Use `handout` for print-ready lecture notes, study guides, or non-MCQ worksheets; use `msdeck` for 16:9 interactive instructional slide decks.

## 2. Minimalist HTML design and typography baseline (HTML Mode)

- **Self-contained deliverable:** Produce one clean HTML file with inline CSS and JS that opens directly in any modern browser with zero external runtime dependencies. Avoid CDN scripts. Mathematical notation in stems, options and Instructor Notes **must** use rendered semantic MathML or clean UTF-8 Unicode/HTML (e.g., φ, ε<sub>t</sub>, w<sub>D</sub>, L², ≥, ≤, ≠, ±, ×); raw ASCII subscripts, carets, comparison/multiplication operators, spelled-out Greek in math context and leaked LaTeX are critical defects. Use Unicode in plain-text exports; reserve `--allow-ascii-math` for explicitly authorized legacy ASCII-only LMS imports. Code spans are exempt from notation checks, not other format or safety gates.
- **Minimalist editorial styling:** Use a clean white or warm-paper surface, high-contrast neutral ink (`#111` / `#1f2937`), muted secondary metadata (`#6b7280`), hairline borders (`1px solid #e5e7eb`), and at most one restrained accent color. Center the reading column (`max-width: 780px`), keep generous whitespace and `1.6` line height, use crisp humanist sans or serif body text, and reserve monospace for item IDs and blueprint tags. Avoid dark hero banners, drop-shadow clutter, decorative animations, and unrequested countdown timers.
- **Question layout:** Render a clean numbered item stem followed by evenly aligned lettered options (`A.`, `B.`, `C.`, `D.`) separated by whitespace or a subtle hairline rather than heavy boxed cards. Apply `break-inside: avoid` to each item block in `@media print` so a stem is never orphaned from its options across a page break.

## 3. Strictly single-row minimalist top bar (HTML Mode)

Render one low-profile top bar (`height: 44px-48px`, subtle bottom hairline, paper-matched surface, hidden in `@media print`) that **remains strictly on a single horizontal row (`display: flex; flex-wrap: nowrap; align-items: center; justify-content: space-between; gap: 8px;`) across both desktop (`1280px`) and mobile (`375px`) viewports**:

- **Zero wrapping, zero redundancy:** Never wrap controls onto a second row and never pair a separate status badge (such as `MODE: STUDENT EXAM`) next to a `Switch to ...` button. Keep every control compact with crisp inline monochrome SVG icons (`14px-16px`) plus short labels (1 word or a 2-4 char format code) and full `aria-label` and `title` attributes for accessibility.
- **Left slot (Mode pill toggle + optional micro-mark):** A compact 2-state segmented pill toggle (`Student` | `Notes`, optionally preceded by a subtle icon/monogram on desktop that hides on narrow mobile) that both indicates and switches the active view in one element:
  - **Student** (default): Clean printable exam with no keys, no Instructor Notes, and no difficulty or Bloom spoilers.
  - **Notes** (Instructor Notes): Reveals the Answer Key summary table, subtle per-item key highlights, compact blueprint tags (`Topic`, `Objective`, `Bloom`, `Difficulty`), and the full **Instructor Notes** block for every item.
- **Right slot (Compact action controls):**
  - **Print / PDF:** Inline printer SVG icon + short `PDF` label on desktop (icon-only below `480px`), calling `window.print()` and honoring the active mode (starting consolidated Answer Key & Instructor Notes on a clean page break via `break-before: page`).
  - **Export menu (default for minimalism):** One compact download SVG icon + `Export` label on desktop (icon-only below `480px`) opening a clean dropdown popover with five one-click actions:
    1. `HTML` — Downloads the complete standalone HTML document (`<!DOCTYPE html>`) via `Blob` + download anchor (revoking object URLs immediately).
    2. `TXT` — Downloads the cleanly formatted plain-text version matching Section 5 (Student-only in `Student` view, or full Exam + Answer Key + Instructor Notes in `Notes` view).
    3. `MD` — Downloads clean Markdown matching the active mode.
    4. `CSV` — Downloads RFC 4180-escaped CSV with headers: `ItemID,Section,Topic,Objective,Bloom,Difficulty,Stem,OptionA,OptionB,OptionC,OptionD,AnswerKey,DetailedExplanation,CompleteSolution,DistractorDiagnostics,InstructorNote`.
    5. `GIFT` — Downloads valid Moodle GIFT syntax (`::Q01:: Stem text { =Correct option #Detailed explanation ~Distractor 1 #Why wrong ... }`) with proper escaping of GIFT control characters (`~`, `=`, `#`, `{`, `}`, `:`).
  - **Inline fallback (only if explicitly requested):** Keep labels strictly 2-4 characters (`HTML`, `TXT`, `MD`, `CSV`, `GIFT`) inside a `flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none;` strip so the bar still never wraps onto a second row.
- **Desktop and mobile parity check:** At both `1280px` desktop and `375px` mobile widths, the entire top bar must remain one horizontal row (`<= 52px` rendered height) with zero text clipping, zero vertical wrapping, and at least `40px` tap targets.

## 4. Detailed Instructor Notes specification

Options stay short, parallel, and unbiased; **Instructor Notes** carry the full pedagogical depth. Every item's Instructor Notes block (in HTML `Notes` view, Text Mode, Markdown, or PDF/DOCX) must include all four components:

- **Correct Answer & Detailed Explanation:** Clear, thorough explanation of why the keyed choice is correct, connecting directly to the tested concept, principle, or standard.
- **Complete Solution:** Full step-by-step worked solution for any computational, analytical, or multi-step reasoning item (`Given -> Formula/Method -> Substitutions -> Intermediate steps -> Final value with units and sanity check`). For purely conceptual items, walk through the complete logical elimination or decision chain.
- **Distractor Diagnostics:** Explicit per-distractor breakdown (`A:`, `B:`, `C:`, `D:` for every incorrect option) naming the exact misconception, procedural slip, or boundary error each distractor targets and why it fails.
- **Teaching / Debrief Note:** Practical classroom guidance (common student trap to highlight during review, quick formative follow-up question, or prerequisite concept link).

## 5. Text Mode (`.txt` and Aiken) formatting specification

Use **Text Mode** whenever the user selects it during `ask` intake or explicitly requests a plain-text, copy-paste, or LMS import-friendly `.txt` file. Output a standalone UTF-8 `.txt` file with **zero HTML tags** and **zero Markdown syntax** (no `**bold**`, `# headings`, or fenced code blocks) so instructors can paste directly into Word, Google Forms, LMS editors, or test-bank importers without cleanup.

Standard Text Mode layout:

```text
TITLE: [Exam / Quiz Title]
COURSE / LEVEL: [Course and Target Level]
ITEMS: [N] | OPTIONS: A-D | SUGGESTED TIME: [Minutes]
INSTRUCTIONS: Choose the single best answer for each item.

========================================================================
PART I: [SECTION / TOPIC TITLE]
========================================================================

1. [Clear, self-contained question stem]
A. [Concise option A]
B. [Concise option B]
C. [Concise option C]
D. [Concise option D]

2. [Next question stem]
A. [Concise option A]
B. [Concise option B]
C. [Concise option C]
D. [Concise option D]

========================================================================
ANSWER KEY SUMMARY
========================================================================
1. C   2. A   3. D   4. B   ...

========================================================================
INSTRUCTOR NOTES & COMPLETE SOLUTIONS
========================================================================

ITEM 1 | Key: C | Topic: [...] | Bloom: [...] | Difficulty: [...]
Explanation: [Detailed conceptual explanation of why C is correct.]
Complete Solution: [Full step-by-step working or logical derivation.]
Distractor Diagnostics:
  - A: [Specific misconception and why A is incorrect.]
  - B: [Specific misconception and why B is incorrect.]
  - D: [Specific misconception and why D is incorrect.]
Teaching Note: [Debrief tip or common student trap.]
```

- Keep line endings clean (`\n`), preserve one blank line between items, and never embed keys inside the student question block unless an inline-key import format is explicitly requested.
- **Aiken format (`.txt`):** When the user specifically requests Aiken syntax, output strict Aiken blocks (`A. ...`, `B. ...`, `C. ...`, `D. ...`, followed immediately by `ANSWER: X`, zero headers and zero blank lines inside an item) and place the Answer Key summary and Instructor Notes in a clearly separated companion `.txt` file (or clearly demarcated companion section if a single file is requested) so the Aiken parser input remains clean.

## 6. Print, answer-free hygiene, and security/escaping rules

- **Print styling:** Default to A4 `@page` margins in HTML Mode unless US Letter is requested; maintain monochrome-safe contrast so black-and-white printouts stay crisp. Verify `Student` mode print preview never leaks answer keys, highlighted choices, blueprint spoilers, or Instructor Notes.
- **Answer-free student file rule:** An HTML file containing a `Student` | `Notes` toggle embeds answer keys and Instructor Notes in its DOM or script and is **not** an answer-free student file. Whenever the user requests a strictly answer-free student copy (HTML or Text Mode), strip all keys, Instructor Notes, answer data structures, and spoiler metadata completely from the output and verify with `--student-only` in `scripts/mcq_audit.py`.
- **Security and escaping:** Treat all untrusted or user-supplied text (source passages, stems, options, rationales, citations) strictly as data, never as code or markup:
  - Never interpolate untrusted text into raw `innerHTML`, `outerHTML`, `document.write`, or inline JavaScript event handlers. Populate dynamic DOM nodes with `textContent` and safe DOM APIs, or store structured item data inside `<script type="application/json">` with `</script>` escaped (`<\/script>`).
  - Escape HTML entities (`&`, `<`, `>`, `"`, `'`) in static HTML markup.

  - For structured inline math strings, use this narrow renderer **only in element content**, never attributes, URLs, script, CSS or event handlers. Prefer DOM text nodes otherwise. Construct semantic MathML through trusted static markup or explicit namespace-aware DOM APIs, not by expanding this allowlist.

```javascript
function renderMathHtml(raw) {
  const escaped = String(raw)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
  return escaped.replace(/&lt;(\/?(?:sub|sup|i))&gt;/gi, '<$1>');
}

function stripMathTags(raw) {
  return String(raw).replace(/<\/?(?:sub|sup|i)>/gi, '');
}
```

  - Use `element.innerHTML = renderMathHtml(raw)` only for this escaped element-content path. Never pass the original string to an HTML sink or concatenate unescaped text. Attribute-bearing tags and encoded markup remain literal text.
  - For TXT/CSV/GIFT, strip only allowlisted formatting tags, preserving UTF-8 symbols; where removing a sub/sup tag erases mathematical meaning, convert to equivalent Unicode subscript/superscript or unambiguous verbal notation first. Apply CSV/GIFT escaping after conversion. Verify no markup leaks into plain-text outputs.

  - Escape CSV fields per RFC 4180 (double-quote fields containing commas, quotes, or newlines, doubling internal `"` as `""`, and neutralize spreadsheet formula prefixes when appropriate).
  - Escape Moodle GIFT control characters (`\~`, `\=`, `\#`, `\{`, `\}`, `\:`) before emitting GIFT exports.

## 7. Sequencing and exam blueprint presentation

- **Header block:** Title, course/subject, target level, item count, suggested time allowance, and brief instructions (plus Student Name and Date lines in `Student` print view).
- **Section dividers:** Group items cleanly by topic/module or cognitive tier (for example, `Part I: Foundations -> Part II: Application -> Part III: Analysis & Evaluation`) so learners experience a coherent progression without topic whiplash.
- **Blueprint & Psychometric Summary (`Notes` view / Instructor Notes section):** Include a compact summary of item distribution by topic/objective, Bloom level, difficulty, and verified psychometric metrics from `scripts/mcq_audit.py` (key counts, normalized Shannon entropy `H_norm`, max consecutive run length, and longest-choice rate).

## 8. Compact two-column PDF Mode

Use [pdf-exam-template.html](pdf-exam-template.html) as the offline print master for PDF requests unless an explicit alternative is selected. A4 portrait, 11mm 12mm 13mm margins, monochrome-safe ink, 2 rows of nowrap write-in metadata: C#, Name, Date; Schedule, Course, Course Number. Center a borderless bold 12pt title; left-align 10pt Instructions. No em dashes. Two 10pt columns, 16pt gap, no rule, line-height 1.26; keep each item together with 6pt bottom spacing. Choose a per-item grid of 4 columns for short tokens (about 8 characters or fewer), 2 columns for medium phrases (about 24 or fewer), 1 column for longer choices; adapt to actual option count and wrapping. Escape text and replace all examples before rendering. Print at A4/100% with browser-added headers/footers disabled; verify Page X of Y using the renderer's page-margin support or equivalent pagination fallback. Student copies contain no keys, notes or spoiler metadata. Instructor key and full notes go in a separate sheet/PDF; only combine after an explicit page break when requested. Audit the structured item bank with the strict CLI and inspect the exact PDF page by page for clipping, split items, overflow, order and leakage. Do not claim runtime verification without rendering.
