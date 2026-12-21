---
name: fast
description: Speed-first execution: single-file or small coupled multi-file bypass gate, or 4-10 worker parallel fan-out with disk-first stitching, sanity checks, and no audit loops. Use @fast.
---

# Fast

Prioritize speed with honest verification. Skip `board.md`, intermediate verifiers, independent 9/10 auditors and audit loops. Preserve shared invariants, read-only defaults and format fidelity.

## Activation and Composition

- Activate on whole-token, case-insensitive `@fast`, `/fast`, native `$fast`, or an unmistakable explicit request for speed-first parallel fan-out without a formal audit gate. Never activate for incidental mentions such as "fast sorting algorithm" or "quick summary".
- If `ask` or `interview` is also selected, complete its discovery and acceptance gate before executing or dispatching workers.
- If `delegate`, `max`, `ultra`, or `ultra-max` is also explicitly requested, disclose the speed-vs-rigor conflict and defer to the stricter audited coordinator unless the user explicitly confirms dropping formal audit loops for `fast`. With `super-ultra-mega-max`, retain its audited coordinator or explicitly exit the campaign before switching; never count a gate-waived pass as verified.
- With read-only or confirmation-gated skills (`plan`, `promote`, `create-skill`, `review`, `pr-audit`, `live-browser-qa`, `update`, `good-morning`), `fast` may parallelize read-only inspection but never waives read-only guards or write/schedule confirmation gates.
- With domain skills carrying mandatory quality gates (e.g., `analyze`, `sim`, `3d`, `structural`, `cad`, `estimate`, `handout`, `mcq`, `lit-review`, `manuscript`, `debug`, `animate`, `android`), `fast` governs execution topology and suppresses conditional `delegate` escalation, running the domain gate as a single final pass with zero rework loops (labeling failed outputs `UNAUDITED / INCOMPLETE`) unless the user explicitly waives the domain gate: never waiving anti-fabrication, safety, or saved-file verification invariants.

## Workflow

1. **Speed-First Bypass Gate (Decide Before Fan-Out):**
   - **Direct single-shot (0 subagents)** for a single self-contained file (`<= ~1,000` lines) or small coupled multi-file code build (`<= ~1,000` LoC total across interdependent modules + tests), without heavy independent research or repository sweeps. Avoid cross-worker coupling and fixed dispatch overhead.
   - **Fan out in parallel** for disjoint JSON/Markdown slices, independent research, repository sweeps or decoupled builds (`> ~1,000` LoC) when concurrency wins. Never split inseparable interfaces merely to meet a worker count.

2. **Instant Token-Balanced Split (4-10 Workstreams):**
   - Partition the task into 4 to 10 non-overlapping slices scaled to complexity (4 for moderate tasks, 6-8 for broad multi-part deliverables, 10 for wide research or codebase sweeps).
   - Balance slices by output-token budget (keep code workers roughly equal at ~150-300 lines each) so no single overloaded worker becomes a straggler.
   - Use the [fan-out contract](references/fanout-contract.md): role, exact scope, boundaries, interface, output path. For code, give verbatim function signatures and parameter names, never paraphrases.

3. **One-Shot Parallel Dispatch (Disk-First Outputs):**
   - Launch all workers concurrently at top level with short 2-5 word roles. Never spawn nested subagents or mid-pipeline verifiers.
   - For code or large text slices, instruct each worker to write its output directly to its assigned intermediate file and return only a brief summary (`<= 5` lines) plus file path to prevent transcript truncation and eliminate the Double-Emission Tax.

4. **Programmatic Consolidation:**
   - Inspect every worker status and output before consolidation.
   - Directly fill missing or failed slices; zero worker retry waves.
   - Stitch files programmatically, not by re-emitting code. For structured JSON/table slices validate exact required keys and array cardinalities before writing; repair directly.

5. **Quick Sanity Check and Immediate Delivery:**
   - Check the exact saved output: standalone syntax/parse; interdependent code + tests run one test-suite pass (`unittest`/`pytest`, `py_compile` when applicable). At most 1 bounded direct coordinator patch; zero worker retry waves. If checks fail or a patch is untested, disclose and label `UNAUDITED / INCOMPLETE`; never claim a pass.
   - Explicitly disclose in the final response that formal independent auditing was skipped per `fast`, note any unexecuted runtime checks, and point to `delegate` or `max` when audited 9/10 rigor is required.

## Capability Fallback and Host Adapters

Detect actual host capabilities before dispatch. Without native subagents, execute directly in one shot or via sequential slices and disclose non-parallel execution without fabricating worker IDs. Without shell execution, assemble outputs directly and state that automated syntax checks were not run.

- [Fan-out contract](references/fanout-contract.md)
- [Gemini Task adapter](adapters/gemini-task.md)
- [Antigravity adapter](adapters/antigravity.md)
- [Codex adapter](adapters/codex.md)
- [Evaluation scenarios](evaluations/SCENARIOS.md)
