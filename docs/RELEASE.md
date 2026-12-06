# Release and rollback runbook

The canonical source is the pinned repository commit. Native skill synchronization and tags are separate, explicitly authorized operations.

## Version history and staging

The v0.7.0 baseline is c5c08751b0827d2de5ff996b1315ac2e589bdf86. The implementation blueprint separates v0.8.0 (adaptive Ask, portability and platform parity) and v0.9.0 (invariants, lean skills, installation, automation, Count and Live Browser QA). For a consolidated PR, the v0.8.0 changes are an intermediate implementation milestone, not a claim that a v0.8.0 release tag was published. Publish only a reviewed, merged version whose registry version matches its tag.

Before merging or tagging, run:

    python3 scripts/validate_registry.py --strict --check-triggers --format json
    python3 -m unittest discover -s tests -v
    python3 scripts/package_skill.py --all --platform gemini-task --format dir --output-dir /tmp/ariz31_staged
    python3 scripts/package_skill.py --all --platform gemini-task --format zip --output-dir /tmp/ariz31_zip

Verify all active skills, package contents and hashes, required and optional dependency acyclicity, zero escaped links, and exact candidate CI. Deterministic command/alias/install cases are machine-checked; semantic/composition cases remain behavioral evaluation specifications until separately executed on real hosts.

## Native sync

Follow [installation guidance](INSTALLATION.md). Inventory installed skills and compare versions/files before mutation. Ask and Estimate may have legacy drift: the Ask adapter must enforce the three-question native call limit and Estimate must cap standalone intake at two questions total, not rounds. Stage the tagged release; use --include-evals if scenario files are needed for full package parity. Confirm all replacements and disabled-skill changes, install required dependencies first, and verify actual installed resources and behavior. Count may already be installed under user:count; never overwrite it without confirmation. Install Live Browser QA only on explicit request; retire the local-only live-browser-qa-audit only after explicit confirmation. Native tools may not exist on every host; provide verified ZIPs or pinned source links instead.

## Rollback

Before tagging, revert the offending merge commit on main using git revert -m 1 and a normal non-force push. After tagging, never move or delete a published tag: revert the offending change, bump the registry patch version, run validation and publish a new annotated tag only when authorized. For native rollback, stage the prior known-good release and obtain explicit confirmation before replacing an installed skill. Disable or re-enable affected skills only with user approval. Verify the rollback's actual revision, inventory and behavior.

## v1.0.0 cross-host release

Validate registry and routing fixtures, run stdlib unittest acceptance suite, stage directories and ZIPs for gemini-task, antigravity, codex and portable; verify deterministic ZIP comparisons and all package hashes. Run publish-dist.yml manually with dry_run=true on the intended pinned revision before publishing. It builds flat skills, host manifests and per-file checksums plus deterministic release ZIPs. Publication requires an existing tag matching registry version and a tagged commit on main. Configure dist protection for authorized CI-only writes/no force-push separately; a non-force push can be blocked by branch protection and must not bypass it. Rollback via a new fast-forward snapshot from a known-good tagged revision; do not move a published tag or overwrite release assets. Native host and semantic behavior are separate verification gates; never report them as passed based only on static/CI validation.

## Structural interoperability verification

Run python3 examples/beam_benchmark.py > /tmp/structural_model.v1.json and python3 scripts/validate_structural_model.py /tmp/structural_model.v1.json. The example is educational, not an accepted engineering design. See [engineering workflow](ENGINEERING_WORKFLOW.md). Strict registry validation permits declared contextual composition edges, not required dependency cycles.

## v1.4.0 release gate

Run `python3 examples/rc_beam_column_benchmark.py > /tmp/rc-model.json` and `python3 scripts/validate_structural_model.py /tmp/rc-model.json`. This example is a limited educational check, not full NSCP compliance. Run `python3 scripts/package_skill.py --pack core --dry-run` and `python3 scripts/package_skill.py --pack ce --exclude sim --dry-run`. On a clean committed candidate run `python3 scripts/build_dist.py --tag v1.4.0 --packs --output-dir /tmp/v140-dist`; verify both checksum manifests. Verify script permissions and hashes, invalid inputs, all deterministic aliases, and real-host semantic behavior separately. Do not tag or publish before merge authorization and verified CI.
