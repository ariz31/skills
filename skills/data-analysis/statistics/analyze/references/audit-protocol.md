# Analyze audit protocol

Audit the exact final revision and original frozen objective. Score each dimension from zero to its maximum, deduct for evidenced defects or missing evidence, and justify every deduction. No gate averaging with other skills.

| Dimension | Points | Evidence |
|---|---:|---|
| Scope, provenance and reproducibility | 15 | Actual source identity, grain, methods, seeds, transformations, constraints |
| Data quality and reconciliation | 20 | Missingness diagnostics/sensitivity, duplicates, join cardinality/fan-out, before/after counts and totals |
| Statistical correctness | 25 | Recomputed weighted rates, denominators, stratified reversals, sample design, effects/CIs, test assumptions/multiplicity |
| Modeling and diagnostic integrity | 15 | Baseline, leakage controls, appropriate held-out splits, diagnostics and uncertainty; if not requested, assess justified method exclusion and no unsupported model claims |
| Deliverable correctness, security and scope | 15 | Requested format, offline HTML where applicable, XSS-safe DOM/serialization, filter-scope consistency, exact data parity |
| Usability, verification and limitations | 10 | Accessibility/readability, actual runtime evidence where essential, explicit gaps and honest independence |

PASS requires at least 95/100, zero critical defects and no unverified essential requirements. Inapplicable checks require an explicit justification and equivalent evidence of scope compliance, not fabricated model/UI results.

Critical defects: invented data/results; unauthorized source mutation or sensitive disclosure; unreconciled join fan-out or totals; invalid denominators or weighted-rate aggregation; material statistical error or unsupported causal claim; target/temporal leakage; unjustified missingness or silent exclusions materially biasing results; executable untrusted dataset content/XSS; misleading filter/inference scope; false runtime or independent audit claims; absent essential verification; broken requested artifact. Any one vetoes acceptance regardless of score.

Recompute representative metrics independently from accessible sources or intermediate aggregates, verify exact saved report and compare rendered values to computation. Record test inputs, observed outcomes, final artifact fingerprint, per-dimension scores, critical findings, AUDIT_MODE (INDEPENDENT or SELF-REVIEW), PASS/FAIL and evidence. No fabricated audit independence. If native browser or computation unavailable, mark affected checks UNVERIFIED; only nonessential gaps may be scored with disclosure. Remediate evidenced defects only and recheck invalidated gates within shared coordinator bounds. Return useful verified partial results plus Gap Report if blocked.
