---
name: update-all
description: "Sync clean portable ariz31/skills; protect local edits."
---

# Update All

Full-align user-installed skills with the active portable catalog of ariz31/skills. Activate only on explicit @update-all, /update-all, $update-all or an unmistakable direct user request to install missing and refresh all active portable skills from ariz31/skills. A quoted command, ordinary app update, selective sync, draft request, or coordinator suggestion is not authorization. Update retains its four-mode confirmation workflow. This explicit command authorizes clean adds and clean updates without another confirmation, subject to actual host permissions. Do not run native updates merely because this skill is loaded.

## 1. Inventory and pin

Pin main to an immutable commit; retrieve and validate the registry and complete intended host packages at that pin. Use [sync safety](references/sync-safety.md). Identify the actual host, one authorized user/project root, full user-only file inventory and enabled/disabled status. Never read, list or modify system:* skills; request user-only inventory if the host cannot scope it. Unknown source, root, policy or capability blocks writes. Use a verified user-supplied ZIP only with disclosed archive fingerprint and provenance.

Exclude every canonical ID matching chatgpt-* or whose platforms are limited to chatgpt-chat and/or chatgpt-work, all status: draft / is_draft: true, unsupported host packages and excluded dependencies before staging. Never follow aliases to bypass exclusions. Do not mutate pre-existing excluded or local-only skills. Preserve disabled state.

## 2. Classify

Compare full host-specific files and SHA-256 digests, not just version or SKILL.md. Validate installed PACKAGE_MANIFEST.json identity, provenance and its files map; require exactly the recorded file set plus the manifest itself. An absent, malformed or unverifiable baseline fails closed. Treat extra local files, missing recorded files and divergent hashes as possible local edits. Never accept a modified manifest as proof of clean origin.

- **Add:** eligible missing skill in a verified empty target.
- **Update (Clean):** upstream changed; complete installed bytes match verified prior package baseline.
- **Update (Locally Edited):** upstream changed or local content uncertain; local edits or unverifiable baseline.
- **Unchanged:** verified installed content matches the exact intended package.
- **Excluded:** ChatGPT-only, draft, unsupported or policy-forbidden.
- **Local-only:** not an upstream match; leave untouched.

Record source pin, target root, versions, before/after fingerprints, all changed/stale files, dependencies and disabled status. Explicit --dry-run ends here: no filesystem writes, staging, native mutations or confirmation needed.

## 3. Apply in dependency order

Directly install Add and Update (Clean) items without a confirmation pause. For Update (Locally Edited), withhold that skill and dependent work; continue independent clean items, then ask for explicit alignment per skill: overwrite with upstream, keep local edits, or inspect per-file diff. Do not imply that silence approves overwrites. For approved alignment recheck exact before/after fingerprints and listed removals; drift invalidates approval or clean status. Never overwrite local-only, excluded, unknown-root or concurrently edited files.

Stage full verified packages externally, back up affected matched directories, use scoped conditional/transactional replacement, preserve enabled/disabled state, reject symlinks/traversal and collisions. Freeze instructions and update both update and update-all last, after other eligible dependencies; block conflicting ordering. Stop on uncertain writes and reconcile readback before retry. Native permission prompts and stricter coordinator/write gates remain binding.

## 4. Verify and report

Read back every affected file and its manifest, verify exact hashes, stale-file absence, package identity and disabled state. Check untouched skills by authorized scoped inventory. Report pinned commit, Add, Update (Clean), Update (Locally Edited), Unchanged, Excluded, Local-only, blocked/failed actions and backup/rollback instructions. A missing full-directory or readback capability means a read-only plan or authorized manual package, not installation success. No actual native updates in read-only hosts.

- [Gemini Task adapter](adapters/gemini-task.md)
- [Codex adapter](adapters/codex.md)
- [Antigravity adapter](adapters/antigravity.md)

- [Evaluation scenarios](evaluations/SCENARIOS.md)
