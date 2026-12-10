# Fast Fan-Out Contract

Operational reference for `fast`: bypass-gate thresholds, token-balanced worker briefs, disk-first programmatic stitching, quick sanity checks, mandatory disclosure, and capability degradation.

## 1. Speed-First Bypass Gate Decision Matrix

| Task Profile | Route | Rationale |
|---|---|---|
| Single self-contained file `<= ~1,000` lines, no heavy web research or repo sweep | **Direct Single-Shot (0 subagents)** | Subagent planning, dispatch, and wakeup add ~35-45s fixed latency, making single-shot 2x-3x faster. |
| Single file `> ~1,000` lines with cleanly separable modules (e.g., CSS/HTML shell vs. engine/data) | **4-6 Worker Fan-Out + Programmatic Stitch** | Token-balanced parallel generation beats single-stream output latency when slices are stitched on disk. |
| Multi-file repo sweep, 4+ independent research topics, or multi-deliverable suite | **4-10 Worker Fan-Out** | Concurrent I/O and bounded slices cut wall-clock time while avoiding context bloat. |
| Host lacks native subagents | **Direct or Sequential Slices** | Never fabricate parallel dispatch; disclose sequential execution honestly. |

## 2. Token-Balanced Slice Sizing & Reusable Worker Brief Schema

| Complexity Tier | Workers | Target Output Budget per Worker |
|---|---|---|
| Moderate multi-part task | 4 | ~150-300 LoC or 1-2 focused sections |
| Broad multi-section report or multi-file build | 6-8 | ~150-300 LoC or 1 bounded module/section |
| Wide research or repository sweep | 10 | Disjoint directory, topic, or file batch |

Because `fast` skips `board.md`, every worker brief must be 100% self-contained:

```text
Role: <2-5 word role, e.g., "UI Shell Builder">
Owns: <exact files, sections, or research targets>
Must Not Touch: <out-of-scope files, shared config, or other slices>
Shared Interface Contract: <exact function names, JSON keys, CSS vars, or heading levels>
Intermediate Output Path: <disjoint scratch file path in workspace>
Done Criteria: <concrete completion check; no nested subagents; no audit loops>
Return Format: Write full output to Intermediate Output Path; return only file path + <=5-line summary.
```

## 3. Anti-Double-Emission Programmatic Stitching Protocol

Never have parallel workers return large code blocks in chat text only for the coordinator to rewrite every line autoregressively (**Double-Emission Tax**). Instead:

1. **Inspect All Workers on Wakeup:** Concurrent completions can coalesce into a single wakeup. Check every worker status before stitching.
2. **Direct Gap-Fill (Zero Retry Loops):** If a worker fails, stalls, or writes an incomplete slice, author or repair that missing slice directly in the coordinator—do not re-dispatch a retry wave.
3. **Programmatic Assembly Patterns:**
   - **Ordered Markdown/Code Concatenation:**
     ```python
     from pathlib import Path
     parts = ["01_head.html", "02_style.css", "03_body.html", "04_script.js", "05_tail.html"]
     out = "\n".join(Path(base, p).read_text(encoding="utf-8") for p in parts)
     Path(dest).write_text(out, encoding="utf-8")
     ```
   - **JSON / Findings Merge:** Parse each worker's JSON/Markdown slice programmatically, validate required keys/sections, and write the unified output file in one deterministic script.
   - **Direct File Verification:** Confirm the final output exists, is non-empty, and matches the expected format before presenting it.

## 4. Quick Sanity Check Floor & Mandatory Disclosure

Run the fastest applicable check on the exact saved output before delivery (no multi-cycle audit). When composed with a domain skill carrying a mandatory quality gate, run that gate once with zero rework loops (label failed outputs `UNAUDITED / INCOMPLETE`) unless explicitly waived by the user:

| Deliverable Type | Minimum 1-Command Sanity Check |
|---|---|
| JavaScript / HTML with inline `<script>` | Extract script and run `node --check <tmp.js>`, plus check balanced `<script>`/`</html>` tags |
| Python (`.py`) | `python3 -m py_compile <file.py>` |
| JSON (`.json`) | `python3 -m json.tool <file.json> >/dev/null` |
| Markdown / Text (`.md`, `.txt`) | Verify non-empty file, expected top-level headings, and zero unresolved placeholders |
| CSV / TSV / Generated Binary (`.pdf`, `.docx`, `.xlsx`) | Verify non-zero byte size, header/row parse (`csv.reader` / `zipfile` / `pypdf`), and expected sheet/page count |

**Mandatory Skipped-Audit Disclosure Template (include in final response):**

> *Execution note (`fast`): Completed via [direct single-shot / N-worker parallel fan-out / sequential slices] with quick sanity check ([exact check run, or "static inspection only — shell unavailable"]). Formal independent 9/10 auditing and rework loops were intentionally skipped per `@fast`; use `@delegate` or `@max` if an audited quality gate is required.*

## 5. Capability Degradation Rules

- **No Native Subagents:** Execute directly in one shot (if small) or run sequential slices in the main session. Explicitly disclose non-parallel execution; never fabricate worker IDs or parallel logs.
- **No Shell / Python Execution:** Assemble slices directly via available file-write tools or structured response, perform static inspection only, and state clearly that automated syntax/runtime checks were not executed.
- **No Local Workspace File Tools:** Deliver concise structured chat output directly; never claim a file was written to disk or verified if no write tool ran.
