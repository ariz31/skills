# ariz31/skills

A portable, composable skill library for civil engineering analysis, university teaching, research, technical visualization and artifact production, optimized for Gemini Chat/Task, ChatGPT Chat/Work, Google Antigravity and OpenAI Codex.

## Invoke the library

In any supported chat or work environment, say:

> Use ariz31/skills to complete my request. Read ROUTER.md and registry.json from the current default branch, discover the relevant skills automatically, and follow their instructions using the capabilities actually available.

The repository is not an automatically installed plugin. The assistant must have repository access (GitHub connector or web retrieval), or the user must provide the files. Invocation is a conversational convention, not a guarantee of execution or persistent installation.

- [Router](ROUTER.md): selection, composition, execution and fallback.
- [Invariants](docs/INVARIANTS.md): shared execution, honesty, fallback and security rules.
- [Registry](registry.json): machine-readable catalog of available skills.
- [Taxonomy](docs/TAXONOMY.md): categories and planned specialization.
- [Authoring standard](docs/SKILL_STANDARD.md): contracts and contribution requirements.
- [Platform profiles](platforms/README.md): capability-aware execution.
- [Release runbook](docs/RELEASE.md): verification, staged version history and rollback.
- [Ask](skills/orchestration/ask/SKILL.md): intent clarification, multiple-choice disambiguation, explicit assumptions, and pre-implementation verification. Invoke with `@ask`, `/ask`, ideation prompts, or high-ambiguity requests.
- [Delegate](skills/orchestration/delegate/SKILL.md): multi-agent coordination and strict auditing.
- [3D](skills/visualization/3d-modeling/3d/SKILL.md): source-grounded interactive 3D models with a 95/100 technical quality gate. Invoke with `@3d`, `/3d`, 3D, Three.js, threejs or related modeling terms. The former skill name `threejs-modeling` remains an invocation alias.
- [Animate](skills/visualization/animation/animate/SKILL.md): phase-based animations and simulations with deterministic playback, minimal fullscreen UI and a 95/100 audit. Invoke with `@animate`, `/animate` or animation requests; conditionally composes with Delegate for complex animation and 3D for spatial models.

- [Ultra](skills/orchestration/ultra/SKILL.md): top-level multi-skill execution, bounded cold-start verification and drift-safe handoff; `@ultra`, `/ultra` or `$ultra`.
- [Max](skills/orchestration/max/SKILL.md): two coordinated Delegate cycles, holistic 10/10 goal audit and bounded remediation. Invoke with `@max` or `/max`.
- [MSDeck](skills/artifact-production/presentations/msdeck/SKILL.md): minimalist interactive 16:9 HTML learning presentations with step navigation, simulations and zoomable media. Invoke with `@msdeck` or `/msdeck`.
- [Review](skills/quality-assurance/review/SKILL.md): read-only adversarial review and evidence-based scoring with interactive HTML dashboard or requested report format. Invoke with `@review`, `/review`, `@reviewer` or `/reviewer`.

- [Estimate](skills/civil-engineering/construction-management/estimate/SKILL.md): construction cost estimates, BOQ/BOM, unit pricing, Philippine permit/VAT planning and zero-variance reconciliation with mandatory Delegate. Invoke with `@estimate` or `/estimate`.

- [Count](skills/visualization/image-analysis/count/SKILL.md): verified image object counts and numbered overlays; @count or /count.
- [Live Browser QA](skills/quality-assurance/technical-audit/live-browser-qa/SKILL.md): read-only live browser evidence; @live-browser-qa or /browser-qa.

- [Compact](skills/orchestration/compact/SKILL.md): lossless-for-execution checkpoint; @compact, /compact or $compact; Antigravity /handoff-compact.
- [Sim](skills/visualization/interactive-simulations/sim/SKILL.md): interactive numerical simulation and benchmark validation; @sim or $sim.
- [Analyze](skills/data-analysis/statistics/analyze/SKILL.md): deterministic EDA, statistical/predictive analysis and mobile-friendly summary-first HTML reports with modal filters, PNG export and a 95/100 audit; `@analyze`, `/analyze`, `@analysis`, `/analysis` or `$analyze`.
- [Handout](skills/education/instructional-materials/handout/SKILL.md): print-ready university lecture handouts, worked-example packets, formula sheets, and guided notes as self-contained HTML with deterministic diagrams and a 95/100 audit; `@handout`, `/handout` or `$handout`.
- [Structural](skills/civil-engineering/structural/structural/SKILL.md): deterministic structural analysis, sizing and engineering figures; @structural or $structural.

## Optional installation and sync

The invocation above is read-only. Explicit native commands:

| Command | Intent |
|---|---|
| `install ariz31/skills` | Install all active skills |
| `install ariz31/skills <id>` | Install selected skills and required dependencies |
| `sync ariz31/skills` | Reconcile missing/drifted skills |
| `update ariz31/skills [id]` | Refresh existing skills only |

See [installation guidance](docs/INSTALLATION.md). Overwrites require explicit confirmation.

## Status

The active skills are Ask, Delegate, Max, Ultra, 3D, Animate, Count, MSDeck, Review, Live Browser QA, Estimate, Compact, Sim, Structural, Analyze and Handout (16 active skills). Other categories and subcategories are reserved for future specialized skills; they are not implemented merely by being listed. Platform functionality is capability-dependent and must be checked at runtime.

## Execution coordinators

```text
Ultra → Max → Delegate (two cycles + Goal Audit)
      → Compact (redacted handoff)
      → relevant domain skills (independent AND gates)
      → one bounded cold-start verification
```

## Design principles

Canonical skills are small, independently executable and composable. A hierarchical taxonomy organizes them; metadata enables cross-category discovery. Load only relevant instructions. Verify actual deliverables, disclose blockers and never fabricate tool execution or independent review.

## Cross-host distribution

Use pinned release ZIPs or the flat dist branch for local plugin installation. Canonical main retains nested taxonomy. See [installation](docs/INSTALLATION.md) and [release runbook](docs/RELEASE.md); verify native host compatibility separately.
