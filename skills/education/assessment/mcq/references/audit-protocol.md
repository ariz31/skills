# MCQ Audit Protocol

The mandatory `@ask` gate when MCQ specifications are missing is intentionally stricter than `handout` and `workbook`’s two-question standalone intake cap.

## 1. Exact-candidate audit and 100-point rubric

Freeze scope, level, item count, options per item (`k`), learning objectives, difficulty mix, output mode (`HTML Mode`, `PDF Mode`, `Text Mode`, or explicit alternative), sources, and artifact identity before scoring. Confirm `ask` intake was run whenever any required parameter was initially missing (unless the user explicitly gave a "just go ahead" override). Inspect the exact saved candidate, justify every deduction from observed evidence, and never award unsupported points.

| Criterion | Points | Required evidence |
|---|---:|---|
| Psychometric Quality & Anti-Bias | 30 | Non-trivial, self-contained stems; single defensible key; plausible misconception-based distractors; option length parity (zero longest-choice bias); concise non-over-explained options; grammatical parallelism; zero banned options or duplicate stems/options |
| Key Entropy & Randomization | 20 | Normalized Shannon entropy `H_norm >= 0.98` (`N >= 8`) or balanced counts `max - min <= 1` (`N < 8`), max consecutive identical key run `<= 2`, no periodic patterns, no topic/difficulty-to-key correlation |
| Sequencing & Blueprint Alignment | 15 | Deliberate topic/objective grouping, progressive Bloom/difficulty ramp (warm-up -> core -> stretch), smooth transitions, zero cross-item cueing |
| Instructor Notes & Content Grounding | 20 | Detailed explanation of the correct answer, complete step-by-step solution (or logical elimination chain), explicit per-distractor misconception diagnostics, practical teaching/debrief notes, factual accuracy, verified sources, and Python math verification for quantitative items |
| Output Formatting & Export Controls | 15 | HTML Mode: minimalist editorial layout, strictly single-row `flex-wrap: nowrap` top bar on desktop (`1280px`) and mobile (`375px`), safe escaping, clean print pagination, working `Student`/`Notes` toggle + `PDF` + `HTML`/`TXT`/`MD`/`CSV`/`GIFT` exports, zero student-only leakage. PDF Mode: compact A4 two-column template, adaptive choice grids, unsplit items, correct pagination, no em dashes, separated keys and notes. Text Mode: clean UTF-8 plain text, zero stray HTML/Markdown, clean numbering and section breaks |

## 2. Critical-defect veto list

`PASS` requires **>= 95/100**, **zero critical defects**, and **no unverified essential requirement**. Any single item below vetoes `PASS` immediately:

- Generating immediately without running `ask` intake when required specs (scope, level, item count, difficulty/blueprint, or output mode) were missing and no explicit override was given.
- Wrong answer key, ambiguous stem, low-effort/trivial filler items, or two defensible correct options.
- Systematic longest-choice bias (correct option is strictly longest in `> 1/k + 0.10` of items, e.g., `> 35%` for 4-option sets, or mean correct-option length exceeds mean distractor length by `> 15%`) or unaddressed per-item length-ratio outliers.
- Overly explained or verbose options (choices containing embedded rationale markers such as `because`, `since`, `therefore`, `which means`, `which ensures`, parenthetical justifications, or bloated multi-sentence text instead of concise choices).
- Banned option types (`All of the above`, `None of the above`, or combo-key crutches) or deceptive double-negative stems.
- Duplicate stems across the exam or duplicate options within any item.
- Skeletal or incomplete Instructor Notes (one-liner keys lacking detailed explanations, missing complete step-by-step solutions for computational/analytical items, missing per-distractor diagnostics, or missing teaching/debrief notes).
- Low key entropy (`H_norm < 0.95` for `N >= 8`), severely skewed letter counts (`max - min > 1` for `N < 8`), consecutive identical key run `>= 3`, or obvious periodic key patterns.
- Cross-item cueing (one item's stem or options give away another item's answer).
- Cluttered or wrapped multi-row HTML toolbar on desktop (`1280px`) or mobile (`375px`), redundant mode status badges, or verbose multi-word toolbar labels.
- Broken `PDF`, `Student`/`Notes` toggle, or `HTML`/`TXT`/`MD`/`CSV`/`GIFT` export controls; leaked answers in `Student` print view or a requested `--student-only` answer-free export; unsafe interpolation of untrusted text into raw `innerHTML` or executable JS.
- Malformed PDF layout (clipped/split items, wrong geometry, em dashes, leaked student keys/notes, broken pagination).
- Malformed Text Mode file (stray HTML tags, Markdown syntax such as `**bold**` or `# headings`, broken numbering, or merged answer keys inside student question blocks when not strict Aiken).
- Fabricated citations, quotes, or standards; unverified numerical answers on quantitative items.
- `raw_ascii_math_notation`: raw ASCII subscripts/caret exponents, comparison or multiplication operators, Greek names used as math symbols, or leaked LaTeX in stems, options or Instructor Notes. Explicit code spans are exempt; only an authorized ASCII-only legacy LMS export may bypass this gate.

## 3. Deterministic CLI audit (`scripts/mcq_audit.py`)

Whenever Python is available, run the package-local stdlib-only auditor directly against the exact final candidate instead of eyeballing metrics. An empty/unparseable bank cannot pass; HTML must provide embedded item JSON matching the rendered questions. Static or mismatched rendered content still requires separate inspection. The JSON report path must not refer to the input file:

```bash
python3 scripts/mcq_audit.py <input.json|input.html|input.txt> [--expected-count N] [--student-only] [--json-out <audit.json>] [--strict] [--allow-ascii-math]
```

### CLI flags

- `<input.json|input.html|input.txt>` — Exact saved candidate file to audit (structured JSON item bank, standalone HTML Mode exam, or Text Mode `.txt` file).
- `--expected-count N` — Verifies that the parsed item count equals `N` exactly (fails on mismatch).
- `--student-only` — Enables strict answer-free student copy verification (expects zero answer keys, zero Instructor Notes, and zero leaked answer data in DOM, JS, or plain text).
- `--json-out <audit.json>` — Writes the structured machine-readable audit report and metrics to `<audit.json>`.
- `--strict` — Returns a non-zero exit code if any warning or threshold breach is detected (recommended for final release gates).
- `--allow-ascii-math` — Explicit legacy ASCII-only LMS opt-out. Skips only math notation checks, records `math_notation_check_bypassed: true`, and does not suppress any other defect. Without it, notation defects fail both standard and strict audits.

### Automated checks and target thresholds

| Check | What `scripts/mcq_audit.py` verifies | Target threshold |
|---|---|---|
| Item Count & Structure | Exact item count (`--expected-count N`), consistent option count `k`, valid option letters, valid answer keys | Exact match, zero malformed items |
| Shannon Entropy (`H_norm`) | Normalized key entropy $H_{\text{norm}} = H / \log_2(k)$ and letter-count balance | `H_norm >= 0.98` (`N >= 8`, veto `< 0.95`); `max - min <= 1` (`N < 8`) |
| Max Consecutive Run | Longest streak of identical answer letters | `max_run <= 2` (veto `>= 3`) |
| Option Length Parity & Longest-Choice Rate | Per-item `key_len / distractor_mean` ratio and strictly-longest-choice rate | Longest-choice rate `<= (1 / k) + 0.08` (e.g., `<= 0.33` for `k = 4`, veto `> 0.35`); zero unaddressed ratio outliers (`\|ratio - 1.0\| > 0.15` when `\|key_len - distractor_mean\| > 12` chars) |
| Rationale-Marker Verbosity | Excessively long options (`> 24` words) and embedded rationale markers (`because`, `since`, `therefore`, `which means`, `which ensures`) | Zero flagged verbose options |
| Banned Options | `"All of the above"`, `"None of the above"`, and similar disallowed option crutches | Zero matches |
| Duplicate Stems & Options | Exact or normalized duplicate stems across items and duplicate options within any item | Zero duplicates |
| Instructor Notes Completeness | Non-student-only non-Aiken files must include Instructor Notes (`--strict` minor if omitted on all items); verifies substantive `explanation` (`>= 30` chars) and non-empty `distractor_diagnostics` when dict-structured (bypassed under `--student-only`) | 100% item coverage; zero missing diagnostics |
| Math Notation Hygiene | Scan stems, options and Instructor Notes (nested strings / complete TXT note bodies); exempt explicit backticks, code tags, URLs, currency and non-rendered MathML source annotations; report category, match, item ID and field in `metrics.math_notation_violations` | Zero violations unless explicitly bypassed |
| HTML Toolbar & Leakage | Static CSS checks for `flex-wrap: nowrap`, `@media print`, `break-inside: avoid`, zero external CDN dependencies, and zero leaked keys/notes when `--student-only` is set (interactive controls verified in Section 4) | Zero static CSS/CDN or leakage defects |
| Text Mode Markup Hygiene | Strict UTF-8 plain text with zero stray HTML tags, zero Markdown syntax (`**`, `#`, fenced blocks), clean numbering, and separated keys/notes (or zero keys/notes under `--student-only`) | Zero markup or leakage defects |

If any automated check fails, revise the affected options or permute option positions (updating answer keys and Instructor Notes synchronously), regenerate the artifact, and re-run `scripts/mcq_audit.py` until clean.

## 4. Qualitative and runtime verification procedure

Automated metrics do not replace pedagogical or browser verification:

- **Pedagogical & anti-cueing review:** Verify single defensible keys, objective-to-item coverage, progressive Bloom/difficulty sequencing per section, grammatical parallelism, distractor plausibility, zero cross-item cueing, and verified numerical computations.
- **HTML Mode runtime check (use `live-browser-qa` when available):** Render the exact saved HTML at both desktop (`1280px`) and mobile (`375px`) viewports. Confirm minimalist editorial styling, strictly single-row top bar (`<= 52px` tall, `flex-wrap: nowrap`, inline icons + short labels, zero second-row wrap), working `Student`/`Notes` toggle, clean print preview (`break-inside: avoid` per item, `break-before: page` for consolidated Notes, hidden chrome, zero leaked keys in `Student` view), and valid downloaded `HTML`, `TXT`, `MD`, `CSV`, and `GIFT` outputs. Static inspection is not runtime proof.
- **PDF Mode check:** Run `scripts/mcq_audit.py --strict` on the exact structured item bank; inspect every rendered A4 page for header layout, adaptive choices, clipping, item splits, pagination, em dashes and student-only leakage. Check instructor pages separately. Unrendered essential PDF checks block PASS.
- **Text Mode (`.txt` / Aiken) check:** Inspect the exact saved `.txt` file for strict UTF-8 plain text, clean line breaks, parser-clean Aiken blocks (when requested), and properly separated Answer Key and Instructor Notes sections.

## 5. Remediation and reporting

- **Bounded remediation:** Standalone remediation is bounded to at most 2 rounds; if still blocked, deliver verified partial work with an explicit Gap Report. When `delegate`, `max`, or `ultra` is active, route defects to responsible workers, rebuild, and reverify under the single coordinator's shared retry budget (`<= 3` outer rounds, `delegate` `<= 3` cycles; never reset retry caps). Apply all gates conjunctively on the exact final candidate without averaging.
- **Required Audit Report format:**

```text
MCQ Audit Report
- Artifact: <filename> | Mode: <HTML / PDF / Text / Aiken / Student-Only> | Items: <N> (k=<k>) | Fingerprint: <SHA-256 or byte size>
- Score: <X>/100 | Verdict: <PASS / FAIL>
- Coordinator / Delegate Gate: <X/10 PASS/FAIL | N/A>
- Criterion Breakdown: Psychometric <X>/30 | Entropy <X>/20 | Sequencing <X>/15 | Instructor Notes <X>/20 | Formatting/Exports <X>/15
- Psychometric & Script Metrics: H_norm=<val>, Key Counts=<dict>, Max Run=<int>, Longest-Choice Rate=<val>, Length-Parity Flags=<n>, Verbose Flags=<n>, Banned=<n>, Duplicates=<n>, MathViolations=<n>, MathCheckBypassed=<true/false>
- Instructor Notes & Sequencing: <Complete / Gaps> | <Progressive & Anti-Cueing Verified / Gaps>
- Critical Defects: <None | Bulleted list>
- Capability Disclosures: <None | STATIC-CHECKED (RUNTIME UNVERIFIED) | MANUAL-AUDIT (PYTHON UNAVAILABLE) | SELF-REVIEW>
```

- **Honest fallback disclosures (emit verbatim whenever applicable):**
  - `STATIC-CHECKED (RUNTIME UNVERIFIED)` — Live browser verification at `1280px` and `375px` (and runtime export downloads) could not be executed.
  - `MANUAL-AUDIT (PYTHON UNAVAILABLE)` — `python3 scripts/mcq_audit.py` could not be executed in the active runtime; metrics were computed manually.
  - `SELF-REVIEW` — Audit was performed by the authoring agent without an independent reviewer worker.
