# Skill authoring standard

## Package

Every active skill has a globally unique lowercase kebab-case ID and a SKILL.md with YAML frontmatter containing name (matching its ID) and a useful description stating what it does and when to use it. Keep SKILL.md at most 800 words (authoring warning above 750). Inherit docs/INVARIANTS.md; state domain-specific deltas and keep intra-package links valid. Use references/ for optional details, adapters/ for platform-specific instructions, and evaluations/ for test scenarios. Do not require network calls, scripts or special tools without a documented fallback or explicit capability requirement.

## Required content

- Purpose and activation criteria, including when not to use the skill.
- Inputs, constraints, assumptions and expected deliverables.
- Ordered execution procedure with evidence requirements.
- Quality gates, critical defects, fallback and failure recovery.
- Platform differences only where material. Adapters are host deltas: invocation/tools, execution limits, conditional fallback. Never repeat the shared invariant preamble.
- References and dependencies using canonical skill IDs for cross-skill dependencies and package-local relative paths.

For engineering skills, require units, governing equations, applicability, assumptions, independent numerical checks where feasible, and authoritative standards/edition when relevant. Never fabricate clauses or claim professional certification. Educational skills must specify learner level, objectives, accuracy and alignment of assessments. Artifact skills must validate the actual output, not merely its description.

## Registry contract (schema version 1)

Each skill entry includes id, name, version, status, category, subcategory, path, description, triggers, tags, outputs, required_dependencies, optional_dependencies, capabilities, platforms, references, adapters, and optional scripts (registered Python (.py) or Node.js (.js) helper paths). Paths are repository-relative. Versions use semantic versioning. Status is active, draft, or deprecated. Only active skills are selectable; required dependencies of active skills must also be active. Category and subcategory must exist in categories. Dependency IDs must exist; required dependency graph must be acyclic. Platform keys must correspond to documented profiles. No duplicated IDs or broken paths. Registry-owned packs declare descriptions and active skills; policies define explicit-only invocation, shared contracts, contextual composition and optional pack exemptions.

## ChatGPT Chat-only namespace

Canonical IDs beginning with `chatgpt-` are reserved for live ChatGPT Chat use. Declare exactly `platforms: [chatgpt-chat]`, no Codex metadata or other-host adapters. All current and future matching IDs automatically bypass distribution pack coverage and cross-host coordinator coverage, without an entry in `pack_exempt`; they must not be included in any native or portable distribution or in cross-platform dependencies. Standard frontmatter, references, scripts, triggers, acceptance tests and integrity requirements still apply.

## Maintenance checklist

1. Read the current registry and related skills; avoid duplication.
2. Create or update the skill and related references, update registry and version.
3. Verify paths, frontmatter, triggers, dependency graph and platform fallback.
4. Evaluate positive and negative activation scenarios, capability degradation and output correctness.
5. Record meaningful limitations and never label unexecuted checks as tests passed.

Native installation is optional and user-controlled. The portable source is canonical. Do not make a native installation a prerequisite to library invocation.

## Cross-host portability

Agent Skills frontmatter: name <=64 characters, description 1–1024 characters; aim for <=220 characters for new catalog entries. Registry schema 1 permits additive codex metadata (display_name, short_description, optional default_prompt, allow_implicit_invocation, openai_yaml). V13 verifies adapter/platform alignment, V15 verifies metadata parity and explicit-only policy, V16 checks the 8,000-character catalog budget (80% warning; this is a local estimate, host context framing varies). V12 rejects escaped, repo-root and broken local links, including reference-style Markdown and repo-governance paths in prose. Use package-local references; central invariants are injected at packaging. Packaging supports antigravity and codex, --exclude with --all, --layout flat/plugin, optional invariant and YAML emission, and SHA-256 manifests.

V17 validates pack coverage and registry policy consistency. V18 checks Ultra catalog coverage; V19 checks Gemini Task matrix and coordinator parity; V20 requires canonical optional dependency mentions; V21 requires package-local links to every registered reference and script. V13 rejects unconditional verbatim fallback and duplicated invariant preambles. Trigger evaluations distinguish deterministic routes from schema-only behavioral cases.

## Registered drafts

Incubating skills have `status: draft` and reside below `drafts/<category>/<id>/`. Register all packaged assets, and keep draft-only contracts in the dedicated policy. Drafts do not enter default routing, packs, or coordinator coverage. Promotion requires a validated canonical package under the active taxonomy. Preview the transition with `python3 scripts/promote_draft.py --id <id> --pack <pack> --dry-run`; apply only in a separately authorized execution task.

A promotion PR must add routing fixtures for the promoted skill and reconcile release-specific acceptance counts and version references where applicable. A successful helper run certifies strict registry validation only, not the full repository CI suite.

Gemini Task packages must not contain `.mjs` or `.cjs` files (V22). Use the `gemini-task` package profile for upload.
