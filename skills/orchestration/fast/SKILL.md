---
name: fast
description: Execute tasks at maximum wall-clock speed via a bypass gate for single-file builds or a single-wave 4-10 worker parallel fan-out with disk-first stitching and no audit loops. Use @fast, /fast, or $fast.
---

# Fast

Prioritize wall-clock speed above ceremony while preserving honest verification disclosure. Skip shared board setup (`board.md`), mid-pipeline verifiers, independent 9/10 auditors, and rework loops. Inherit shared invariants, read-only defaults for unmodified external targets, and explicit format fidelity.

## Activation and Composition

- Activate on whole-token, case-insensitive `@fast`, `/fast`, native `$fast`, or an unmistakable explicit request for speed-first parallel fan-out without a formal audit gate. Never activate for incidental mentions such as "fast sorting algorithm" or "quick summary".
- If `ask` or `interview` is also selected, complete its discovery and acceptance gate before executing or dispatching workers.
- If `delegate`, `max`, `ultra`, or `ultra-max` is also explicitly requested, disclose the speed-vs-rigor conflict and defer to the stricter audited coordinator unless the user explicitly confirms dropping formal audit loops for `fast`. With `super-ultra-mega-max`, retain its audited coordinator or explicitly exit the campaign before switching; never count a gate-waived pass as verified.
- With read-only or confirmation-gated skills (`plan`, `review`, `pr-audit`, `live-browser-qa`, `update`, `good-morning`), `fast` may parallelize read-only inspection but never waives read-only guards or write/schedule confirmation gates.
- With domain skills carrying mandatory quality gates (e.g., `analyze`, `sim`, `3d`, `structural`, `cad`, `estimate`, `handout`, `mcq`, `lit-review`, `manuscript`, `debug`, `animate`), `fast` governs execution topology and suppresses conditional `delegate` escalation, running the domain gate as a single final pass with zero rework loops (labeling failed outputs `UNAUDITED / INCOMPLETE`) unless the user explicitly waives the domain gate—never waiving anti-fabrication, safety, or saved-file verification invariants.

## Workflow

1. **Speed-First Bypass Gate (Decide Before Fan-Out):**
   - **Execute directly in one shot (0 subagents)** when the deliverable is a single self-contained file (e.g., one HTML/JS/CSS app, single script, or short document `<= ~1,000` lines) with no heavy independent web research, multi-file codebase sweep, or multi-document build. Fixed subagent dispatch and wakeup latency (~35-45s) makes direct execution 2x-3x faster for single-file builds.
   - **Fan out in parallel** when the task involves independent web research, multi-file analysis or editing, large multi-section reports, or multi-deliverable suites where parallel execution clearly beats fixed orchestration overhead.

2. **Instant Token-Balanced Split (4-10 Workstreams):**
   - Partition the task into 4 to 10 non-overlapping slices scaled to complexity (4 for moderate tasks, 6-8 for broad multi-part deliverables, 10 for wide research or codebase sweeps).
   - Balance slices by output-token budget (keep code workers roughly equal at ~150-300 lines each) so no single overloaded worker becomes a straggler.
   - Give each worker a concise, self-contained brief using the [fan-out contract](references/fanout-contract.md) (2-5 word role, exact scope, shared interface contract, out-of-scope boundary, and target intermediate output path). Skip `board.md`.

3. **One-Shot Parallel Dispatch (Disk-First Outputs):**
   - Launch all workers concurrently at top level with short 2-5 word roles. Never spawn nested subagents or mid-pipeline verifiers.
   - For code or large text slices, instruct each worker to write its output directly to its assigned intermediate file and return only a brief summary (`<= 5` lines) plus file path to prevent transcript truncation and eliminate the Double-Emission Tax.

4. **Programmatic Consolidation:**
   - On wakeup, inspect every dispatched worker's status and read completed summaries or intermediate files before consolidating.
   - If any worker fails or returns an incomplete slice, fill that gap directly in the coordinator without retry loops.
   - Stitch disk-written slices programmatically via shell or Python instead of autoregressively re-emitting worker code.

5. **Quick Sanity Check and Immediate Delivery:**
   - Run a brief syntax or format sanity check on the exact saved output (e.g., `node --check`, `python3 -m py_compile`, JSON parse, or non-empty structure check) and deliver immediately with no formal audit pass or rework cycle.
   - Explicitly disclose in the final response that formal independent auditing was skipped per `fast`, note any unexecuted runtime checks, and point to `delegate` or `max` when audited 9/10 rigor is required.

## Capability Fallback and Host Adapters

Detect actual host capabilities before dispatch. Without native subagents, execute directly in one shot or via sequential slices and disclose non-parallel execution without fabricating worker IDs. Without shell execution, assemble outputs directly and state that automated syntax checks were not run.

- [Fan-out contract](references/fanout-contract.md)
- [Gemini Task adapter](adapters/gemini-task.md)
- [Antigravity adapter](adapters/antigravity.md)
- [Codex adapter](adapters/codex.md)
- [Evaluation scenarios](evaluations/SCENARIOS.md)
