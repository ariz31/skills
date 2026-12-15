# Local skill quality checklist

Before saving, verify each item and report any unresolved failures.

- Goal and repeatable workflow are supported by authorized evidence; assumptions are labeled.
- ID is lowercase kebab-case, unique across accessible user IDs, aliases and normalized paths, and not system-reserved.
- Existing user skills are not overwritten without an explicit update decision; recheck immediately before writing.
- Frontmatter name matches the ID; description is concise (<=220 characters); Codex short description <=64 characters if applicable.
- SKILL.md <=750 words (hard cap 800); no em/en dashes; blank line before lists; all relative references resolve inside the package.
- Trigger examples cover explicit use, definitions, incidental wording, upstream promotion and sync exclusions.
- Steps declare prerequisites, expected outputs, failure handling, capability fallbacks and measurable acceptance.
- No raw transcripts, private paths, credentials, personal identifiers, or fabricated tools/evidence.
- Manifest lists files and verified digests when available; no claimed hashes or native installation without evidence.
- Verify actual saved content, clean only owned staging, and report exact scope and limitations.
- No remote writes, schedules, system skill access or automatic Promote/Update handoff.

For an existing skill update, preserve unrelated files, review changes before applying, and verify readback after applying. If collision checks or safe persistence are unavailable, provide the portable bundle instead.
