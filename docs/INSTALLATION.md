# Invocation and optional installation

## Dynamic invocation (read-only default)
Use the README prompt; pin the default-branch commit and retrieve ROUTER.md, registry.json, docs/INVARIANTS.md and selected skills/references. Runtime invocation never calls native save/update without explicit authorization of a concrete reconciliation plan, except directly invoked Update All for verified clean adds and updates. `@update`, `/update` and `$update` select the Update skill; command selection is not consent to write. No installation is required.

## Explicit install, sync, and update commands
Commands are case-insensitive. Only explicit user requests trigger writes:
- install ariz31/skills: all eligible portable active skills.

Before inventory reconciliation, dependency resolution or staging, exclude every canonical ID matching `chatgpt-*` and every skill whose platforms are limited to `chatgpt-chat` and/or `chatgpt-work` from all native installation, sync and update targets, regardless of host or selected mode. These skills are live invocation only. Reject explicit selections (including aliases), never copy raw directories or offer manual import as a bypass, and report pre-existing matching installed entries as excluded without changing or removing them. Recheck the exclusion before each write; unknown host or inconsistent metadata fails closed.
- install ariz31/skills <id> (space/comma-separated IDs or aliases): selected skills and transitive required dependencies; ask whether relevant optional dependencies should be installed.
- sync ariz31/skills: inventory missing and drifted active skills; show missing-install and drift-update lists plus the local-versus-remote diff; obtain one explicit confirmation of the reconciliation plan before writes. Leave local-only skills untouched.
- update ariz31/skills [id]: refresh matching already-installed skills only; show local vs remote version/commit/content and obtain confirmation.

## Interactive Update skill

[Update](../skills/orchestration/update/SKILL.md) offers current-only, full alignment, selective and dry-run modes. Show Add, Update, Unchanged and Local-only plus exact stale-file removals before approval. Use the pinned canonical source and the appropriate host package (including generated manifest and bundled invariants where supported); compare actual package bytes, not just versions. Protect local-only skills, exclude system skills at the inventory boundary, keep disabled skills disabled and apply Update itself last. If full-directory replacement cannot be verified, provide a manual package rather than claiming synchronization. No mutation in dry-run mode.

## Direct Update All

[Update All](../skills/orchestration/update-all/SKILL.md) is an explicit full alignment via `@update-all`, `/update-all` or `$update-all`. Missing eligible and unmodified upstream skills apply directly; local edits or unverifiable PACKAGE_MANIFEST.json provenance require an alignment choice for each affected skill, while independent clean work continues. Compare complete host-specific digests, preserve disabled state and local-only skills, exclude ChatGPT-only and drafts, update both sync skills last and verify full readback. `--dry-run` is read-only. This narrow exception does not authorize ordinary Update or install/sync/update to skip confirmation.

## Duplicate protection and dependency order
Inventory installed user:<id> before writes. For existing skills or already_exists, stop for that skill and present ID, local file/version state, pinned remote version and key differences. Ask Update, Skip or Install under a user-supplied alternate name. Never auto-overwrite except directly invoked Update All verified clean refreshes; never re-enable disabled skills or delete local-only skills. Report disabled status and seek separate explicit permission before enabling. If removal is requested and no delete tool exists, direct the user to the host Skills Manager. Install required dependencies first in topological order. Conditional Animate dependencies are resolved at runtime (see its SKILL.md). For alternate names use --rename <new_name> with one selected skill. Retire superseded local browser QA only on explicit confirmation, through available enable/disable tools or host UI.

## Gemini Task native installation
Inspect actual signatures. Single-file packages: skills:save_skill(content=...), or confirmed skills:update_skill(name=..., content=...). Multi-file: python3 scripts/package_skill.py --skill <id> --platform gemini-task --format dir --output-dir /tmp/ariz31_staged; use its resolved absolute skill_dir with skills:save_skill or confirmed skills:update_skill(name=..., skill_dir=...). Bundle invariants by default. Check response status: created/updated record ID, version, commit and files; already_exists stop and confirm; error disclose exact error and fallback. Verify installed contents, enabled status and version using real inventory tools (lookup_skills/get_skill_resources where exposed); never claim parity without checking.

## ChatGPT and manual ZIP fallback
If native tools unavailable, python3 scripts/package_skill.py --skill <id> --platform portable --format zip --output-dir /tmp/ariz31_staged (or --all, preferably with --bundle-invariants). Deliver verified ZIP for manual host import/Project Files/Custom GPT Knowledge, not a claim of native installation. If shell unavailable, provide pinned raw.githubusercontent.com/ariz31/skills/<commit_sha>/<path> URLs for SKILL.md, invariants, adapters and references. Host support varies. Dynamic read-only invocation remains available.

## Antigravity and Codex

Stage from a pinned checkout and inspect existing local copies before replacing. Project path .agents/skills; user path ~/.agents/skills for Codex. Antigravity IDE/App also documents ~/.gemini/config/skills and CLI ~/.gemini/antigravity-cli/skills; check the host's installed version. Move legacy ~/.codex/skills copies only after reviewing and backing up duplicates. Choose one installation strategy, not all three.

```sh
# Antigravity-only (collision-safe)
STAGE=$(mktemp -d)
python3 scripts/package_skill.py --all --exclude compact --exclude ultra --exclude ultra-max --platform antigravity --output-dir "$STAGE"
python3 scripts/package_skill.py --skill compact --rename handoff-compact --platform antigravity --output-dir "$STAGE"
# Codex-only
python3 scripts/package_skill.py --all --platform codex --output-dir "$STAGE"
# Shared tree
python3 scripts/package_skill.py --all --platform portable --bundle-invariants --output-dir "$STAGE"
```

The collision-safe renamed Compact installation above excludes Ultra and Ultra-Max, which require the canonical Compact ID. To install Ultra or Ultra-Max, use the canonical full package and invoke Compact by explicit natural-language skill mention rather than the colliding built-in command; do not pretend a renamed dependency satisfies canonical resolution.

Use /handoff-compact in the optional collision-safe Antigravity subset, $compact in Codex, and explicit natural-language skill mention for canonical compact in the shared tree. Delegate, Max, Ultra, Ultra-Max, Fast, Estimate, Review, Compact, Update and Update All have explicit-only Codex invocation policy. The host's own configuration and tool availability remain controlling. Complete release ZIPs retain all eligible portable canonical IDs, including Compact and Ultra, and exclude ChatGPT-only skills. Release ZIPs provide local plugin roots with .codex-plugin/plugin.json or .antigravity-plugin/plugin.json; unpack and verify checksums, then use the documented host install UI or CLI. The shared dist branch retains canonical compact and both manifests; avoid native /compact collision. Never overwrite local-only folders or update native user:compact without comparing the diff and explicit confirmation.

Official references: https://antigravity.google/docs/skills, https://antigravity.google/docs/plugins, https://developers.openai.com/plugins/build/skills, https://developers.openai.com/plugins/build/plugins.

The packager refuses foreign or locally modified managed directories, and --all --exclude fails if it would omit a required dependency. Keep native installation confirmation separate from generating a staging tree.

### v1.5.0 pack and output-path migration

The packager rejects the canonical checkout, its descendants and ancestors, including direct `.agents/skills` output in that checkout. Use a fresh external staging directory, inspect manifests and hashes, and then install into the host's authorized skill directory. Do not copy over local modifications. Full plugins retain `ariz31-skills`; pack plugin IDs are `ariz31-skills-<pack>` (for example, `ariz31-skills-teaching`). Inventory existing installations before replacing an old unsuffixed pack. All release pack ZIPs have independent checksums in `PACKS-SHA256SUMS.txt`.

### Interview installation
Stage `python3 scripts/package_skill.py --skill interview --platform gemini-task --output-dir /tmp/interview-stage`; the packager emits the manifest and bundles shared invariants. Compare the installed record and diff before any native update; use the verified absolute staged interview directory rather than the canonical source directory. For Antigravity, a thin optional workflow may invoke the installed skill by canonical ID; do not install wrappers without approval. Codex uses the generated agents/openai.yaml. Never claim a native install based on staging alone.

## Explicitly installing a named draft

Opt in with `install ariz31/skills --include-drafts <id>` or use Update Mode 3 for named draft selections. Verify the pinned package and approve the exact DRAFT diff before installing. Package only an individually named draft: `python3 scripts/package_skill.py --skill <id> --include-drafts --output-dir <directory>`. Inspect the package manifest for `status: draft` and `is_draft: true`; no implicit invocation, bulk opt-in, or ChatGPT-only native install is permitted. A manifest flag does not guarantee host enforcement. On hosts lacking an enforceable explicit-only mechanism, use the package manually outside native skill discovery; do not install it into an automatically scanned skill directory.
