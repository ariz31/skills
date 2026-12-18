# Fast Fan-Out Contract

Operational reference for `fast`: bypass-gate thresholds, token-balanced worker briefs, disk-first programmatic stitching, quick sanity checks, mandatory disclosure, and capability degradation.

## 1. Speed-First Bypass Gate Decision Matrix

| Task Profile | Route | Rationale |
|---|---|---|
| Single self-contained file `<= ~1,000` lines, no heavy web research or repo sweep | **Direct Single-Shot (0 subagents)** | Subagent planning, dispatch, and wakeup add ~35-45s fixed latency, making single-shot 2x-3x faster. |
| Small coupled multi-file code build `<= ~1,000` LoC total across interdependent modules + tests, no heavy independent research or sweep | **Direct Single-Shot (0 subagents)** | Preserve shared signatures and avoid coordination overhead. |
| Disjoint JSON/Markdown structured slices | **4-10 Worker Fan-Out** | Validate keys and cardinalities before writing. |
| Decoupled build or single file `> ~1,000` lines with cleanly separable modules (e.g., CSS/HTML shell vs. engine/data) | **4-6 Worker Fan-Out + Programmatic Stitch** | Token-balanced parallel generation beats single-stream output latency when slices are stitched on disk. |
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
Shared Interface Contract: <verbatim function signatures and parameter names, exact JSON keys/cardinalities, CSS vars or headings>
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
   - **Structured JSON / Table Merge:** Validate exact key sets and array cardinalities per slice before writing; use the agreed schema, not counts inferred from worker output. Example (adapt the expected keys and counts to each slice):
     ```python
     def validate_slice(data, expected_keys, array_counts):
         if not isinstance(data, dict) or set(data) != set(expected_keys):
             raise ValueError("unexpected slice keys")
         for key, count in array_counts.items():
             if not isinstance(data.get(key), list) or len(data[key]) != count:
                 raise ValueError(f"invalid array cardinality: {key}")
         return data

     # Parse every slice; reject invalid or missing slices before writing.
     # Example: validate_slice(json.loads(raw), {"topic", "items"}, {"items": 2})
     ```
     If rejected, directly repair within the single bounded coordinator patch or report incomplete; never schedule another worker wave. Plain Markdown/code concatenation stays lightweight.
   - **Direct File Verification:** Confirm the final output exists, is non-empty, and matches the expected format before presenting it.

## 4. Quick Sanity Check Floor & Mandatory Disclosure

Run the fastest applicable check on the exact saved output before delivery (no multi-cycle audit). A coupled build needs one test-suite pass, not just syntax. Never claim tests passed if the only pass failed or a later patch has not been tested. When composed with a domain skill carrying a mandatory quality gate, run that gate once with zero rework loops (label failed outputs `UNAUDITED / INCOMPLETE`) unless explicitly waived by the user:

| Deliverable Type | Minimum 1-Command Sanity Check |
|---|---|
| JavaScript / HTML with inline `<script>` | Extract script and run `node --check <tmp.js>`, plus check balanced `<script>`/`</html>` tags |
| Python (`.py`) | `python3 -m py_compile <file.py>` |
| Interdependent code + tests | `py_compile` when applicable, then one `python3 -m unittest discover` or `pytest` suite pass; at most 1 bounded direct coordinator patch, zero worker retry waves. Disclose failed checks and untested patches as incomplete. |
| JSON (`.json`) | `python3 -m json.tool <file.json> >/dev/null` |
| Markdown / Text (`.md`, `.txt`) | Verify non-empty file, expected top-level headings, and zero unresolved placeholders |
| CSV / TSV / Generated Binary (`.pdf`, `.docx`, `.xlsx`) | Verify non-zero byte size, header/row parse (`csv.reader` / `zipfile` / `pypdf`), and expected sheet/page count |

**Mandatory Skipped-Audit Disclosure Template (include in final response):**

> *Execution note (`fast`): Completed via [direct single-shot / N-worker parallel fan-out / sequential slices] with quick sanity check ([exact check run, or "static inspection only — shell unavailable"]). Formal independent 9/10 auditing and rework loops were intentionally skipped per `@fast`; use `@delegate` or `@max` if an audited quality gate is required.*

## 5. Capability Degradation Rules

- **No Native Subagents:** Execute directly in one shot (if small) or run sequential slices in the main session. Explicitly disclose non-parallel execution; never fabricate worker IDs or parallel logs.
- **No Shell / Python Execution:** Assemble slices directly via available file-write tools or structured response, perform static inspection only, and state clearly that automated syntax/runtime checks were not executed.
- **No Local Workspace File Tools:** Deliver concise structured chat output directly; never claim a file was written to disk or verified if no write tool ran.
