# v1.4.0 implementation and acceptance plan (revised)

Baseline: 212106405f595a253714b1641acde9289ca5a6d3. Target: 22 active skills, 21 of 41 subcategories, catalog at or below strict 6400-character warning threshold. Measure actual catalog size instead of asserting estimated description lengths. Four logical phases are consolidated in one review branch; release and tag remain separate operations.

## Improvements to original plan
- Metadata is canonical; deterministic command/alias/install tests verify selection only. Runtime conditional delegation and semantic exclusions are separate evaluation scenarios, not claims of executed host tests.
- Bump minor versions for changed execution contracts, not just executable additions. Maintain explicit-only Codex policy separately from conversational semantic routing.
- No original upstream source files were available for process, zip-present or pr-audit; these are new implementations based on the provided behavioral specifications, not byte-for-byte imports. Review upstream parity before claiming it.
- Script paths must be Python files within the skill scripts directory; include hashes and executable mode in both per-skill and release archives. Preserve required dependency closure for packs, reject excluded required dependencies, and test deterministic pack ZIPs independently.
- Helpers validate declared inputs and arithmetic only. DOI syntax is not network verification, a mapped claim is not proof that every manuscript number was mapped, a numbered overlay is not object recognition, and shaded bubbles are not scanner verification. Do not claim these checks passed without external evidence.
- RC benchmark explicitly limited to educational beam flexure and tied-column concentric strength. No full code, P-M interaction, seismic, serviceability or construction certification. Keep analysis status incomplete.
- Acceptance: strict registry checks, executable tests, packaging hashes/modes, deterministic releases/packs, educational benchmark, and actual host behavioral evaluations where possible. No publish or merge with failed or unverified essential gates. Record remaining gaps rather than fabricate a score.
