# Release and rollback runbook

The canonical source is the pinned repository commit. Native skill synchronization and tags are separate, explicitly authorized operations.

## Version history and staging

The v0.7.0 baseline is c5c08751b0827d2de5ff996b1315ac2e589bdf86. The implementation blueprint separates v0.8.0 (adaptive Ask, portability and platform parity) and v0.9.0 (invariants, lean skills, installation, automation, Count and Live Browser QA). For a consolidated PR, the v0.8.0 changes are an intermediate implementation milestone, not a claim that a v0.8.0 release tag was published. Publish only a reviewed, merged version whose registry version matches its tag.

The v1.1.0–v1.3.x development series expanded the skill catalog, composition and engineering interoperability before the v1.4.0 baseline; verify actual published tags separately.

### Historical migration notes (v0.9.0)

Ask and Estimate legacy adapters required question-budget reconciliation. Existing `user:count` and local-only `live-browser-qa-audit` installations needed explicit review before replacement or retirement. These are historical migration considerations, not new installation requirements.

Before merging or tagging, run:

    python3 scripts/validate_registry.py --strict --check-triggers --format json
    python3 -m unittest discover -s tests -v
    python3 scripts/package_skill.py --all --platform gemini-task --format dir --output-dir /tmp/ariz31_staged
    python3 scripts/package_skill.py --all --platform gemini-task --format zip --output-dir /tmp/ariz31_zip

Verify all active skills, package contents and hashes, required and optional dependency acyclicity, zero escaped links, and exact candidate CI. Deterministic command/alias/install cases are machine-checked; semantic/composition cases remain behavioral evaluation specifications until separately executed on real hosts.

## Pull request readiness

Opening a PR starts verification; a first red run does not end the task. Inspect the failed job and step, fix the cause on the existing authorized PR branch, rerun affected checks, and verify the full required CI and audit on the new head. Repeat until the exact current revision is merge-ready or a concrete blocker requires the owner's input. Do not weaken checks, rerun deterministic failures unchanged, treat mergeability as passing CI, or reuse results from a superseded head. Report readiness separately from merging; follow any instruction to leave the PR unmerged. Tags and native sync remain separate.

## Native sync

Follow [installation guidance](INSTALLATION.md). Inventory installed skills and compare versions/files before mutation. Check current question budgets against canonical skill and adapter contracts. Stage the tagged release; use --include-evals if scenario files are needed for full package parity. Confirm all replacements and disabled-skill changes, install required dependencies first, and verify actual installed resources and behavior. Never overwrite or retire local skills without confirmation. Native tools may not exist on every host; provide verified ZIPs or pinned source links instead.

## Rollback

Before tagging, revert the offending merge commit on main using git revert -m 1 and a normal non-force push. After tagging, never move or delete a published tag: revert the offending change, bump the registry patch version, run validation and publish a new annotated tag only when authorized. For native rollback, stage the prior known-good release and obtain explicit confirmation before replacing an installed skill. Disable or re-enable affected skills only with user approval. Verify the rollback's actual revision, inventory and behavior.

## v1.0.0 cross-host release

Validate registry and routing fixtures, run stdlib unittest acceptance suite, stage directories and ZIPs for gemini-task, antigravity, codex and portable; verify deterministic ZIP comparisons and all package hashes. Run publish-dist.yml manually with dry_run=true on the intended pinned revision before publishing. It builds flat skills, host manifests and per-file checksums plus deterministic release ZIPs. Publication requires an existing tag matching registry version and a tagged commit on main. Configure dist protection for authorized CI-only writes/no force-push separately; a non-force push can be blocked by branch protection and must not bypass it. Rollback via a new fast-forward snapshot from a known-good tagged revision; do not move a published tag or overwrite release assets. Native host and semantic behavior are separate verification gates; never report them as passed based only on static/CI validation.

## Structural interoperability verification

Run python3 examples/beam_benchmark.py > /tmp/structural_model.v1.json and python3 scripts/validate_structural_model.py /tmp/structural_model.v1.json. The example is educational, not an accepted engineering design. See [engineering workflow](ENGINEERING_WORKFLOW.md). Strict registry validation permits declared contextual composition edges, not required dependency cycles.

## v1.4.0 release gate

Run `python3 examples/rc_beam_column_benchmark.py > /tmp/rc-model.json` and `python3 scripts/validate_structural_model.py /tmp/rc-model.json`. This example is a limited educational check, not full NSCP compliance. Run `python3 scripts/package_skill.py --pack core --dry-run` and `python3 scripts/package_skill.py --pack ce --exclude sim --dry-run`. On a clean committed candidate run `python3 scripts/build_dist.py --tag v1.4.0 --packs --output-dir /tmp/v140-dist`; verify all applicable checksum manifests. Verify script permissions and hashes, invalid inputs, all deterministic aliases, and real-host semantic behavior separately. Do not tag or publish before merge authorization and verified CI.

## v1.5.0 audit remediation candidate

The v1.4.1 hardening work and v1.5.0 compatibility changes are staged in one reviewable PR. No intermediate release is implied. Run strict registry validation, the full acceptance suite on writable and read-only source, both educational schema benchmarks, platform package smoke checks, byte-for-byte ZIP reproducibility, and complete distribution dry-run. The registry owns pack and policy definitions. Verify the four full ZIPs, twenty pack ZIPs, all three checksum manifests, and five distinct pack plugin IDs. Require the manual `publish-dist.yml` dry run before tagging. Real-host semantic evaluations are separate from deterministic fixture validation.

Compatibility changes: package output must be external to the checkout; BOQ inputs require explicit VAT; invalid structural models and inconsistent manuscript numeric text are rejected; quiz shading requires explicit override of audit flags; pack IDs become suffixed. See [installation migration](INSTALLATION.md). Never force-push or move published tags.

## v1.6.0 Interview gate

Interview v1.0.0 adds a stdlib HTML renderer, explicit discovery routing, three host adapters and core pack coverage. Check strict registry and trigger validation, two-round fixtures, XSS encoding, conditional visibility and conflict/acceptance logic, generated manifest/invariants, and browser smoke tests where supported. A passing static or browser test is not proof of semantic host behavior. Tagging, publishing and native skill installation remain separate.

## v1.6.0 alignment gate

25 active skills. Preserve the existing Interview renderer and discovery taxonomy; add Good Morning and Plan, upgrade Ultra to 1.1.0 with ten Cycle-1 and ten follow-up roles, retain replay/drift protection. Verify strict registry and trigger checks, unit tests, structural benchmarks, deterministic Gemini packages and all-platform distribution checksums. The native Gemini definitions were not available for exact comparison of Good Morning score components; the reference marks provisional operational definitions. No tag, native install or existing schedule changes without separate authorization.

## v1.8.0 Update gate

28 active skills. Verify strict registry and trigger checks, unit tests and staged Update packages for supported platforms, including manifest hashes and bundled invariants. Evaluate all Update scenarios on actual hosts separately; dry-run must never mutate installed skills. Merge does not publish a tag or authorize native installation.

## v1.10.0 Fast gate

30 active skills. Require strict V1–V21 registry and trigger validation with zero errors and warnings and `codex_catalog_chars <= 6400`; run `test_v1100_fast_routes_contracts_and_packaging` and `test_v1100_fast_negative_validator_regressions` on writable and read-only archived source. Verify deterministic ZIPs across five platforms and all checksums from a clean committed `python3 scripts/build_dist.py --packs --tag v1.10.0` build. Confirm Fast appears in full and core-pack archives. Behavioral scenarios remain specifications until exercised on real hosts. Merge does not authorize tagging, publishing or native installation.

## v1.11.0 Concise gate

31 active skills; 13 core skills. Require strict registry and trigger validation with zero errors and warnings, writable and read-only acceptance suites including the two Concise regression methods, deterministic ZIP packaging across all five supported platforms, full/core archive inclusion and distribution checksum and artifact round-trip verification. Sticky state, one-turn expansion, exits and composition scenarios are behavioral specifications pending real-host verification. Merging does not authorize tagging, publishing or native installation.

## v1.26.0 Drafts gate

Require 52 active and 10 draft skills; Codex catalog 6,269 characters, zero validation errors or warnings. Run strict registry and trigger checks, all unit tests (writable and read-only), CAD/MCQ regression tests, and the four permit schema checks. Exercise explicit named draft packages with and without opt-in; bulk packs and release ZIPs must contain no draft entry, metadata or skill files. Validate promotion in a temporary checkout (including failure rollback); do not promote the real ten drafts. After a clean candidate commit, run the deterministic distribution build and verify all SHA256SUMS manifests. Require green exact-head CI before merge. A tag, production release, and native installation each require separate authorization.
