# ariz31/skills

A portable, composable skill library for civil engineering analysis, university teaching, research, technical visualization and artifact production, optimized for Gemini Chat/Task, ChatGPT Chat/Work, Google Antigravity and OpenAI Codex.

## Invoke the library

Skills with canonical IDs beginning `chatgpt-` are exclusively for live ChatGPT Chat and Work invocation, including Codex-backed sessions, and are automatically exempt from cross-platform distribution and coordinator coverage. They are never included in native install packs.

In any supported chat or work environment, say:

> Use ariz31/skills to complete my request. Read ROUTER.md and registry.json from the current default branch, discover the relevant skills automatically, and follow their instructions using the capabilities actually available.

The repository is not an automatically installed plugin. The assistant must have repository access (GitHub connector or web retrieval), or the user must provide the files. Invocation is a conversational convention, not a guarantee of execution or persistent installation.

- [ChatGPT Persist](skills/orchestration/chatgpt-persist/SKILL.md): sticky conversation-scoped completion guard; recovers requirements, verifies actual results, continues authorized work, optionally schedules a bounded continuation, and reports truthfully. Commands: `@chatgpt-persist`, `/chatgpt-persist`. ChatGPT Chat and Work.
- [ChatGPT Implement](skills/software-engineering/implementation/chatgpt-implement/SKILL.md) applies a plan in ChatGPT Chat or Work with a 45-word report. Use `@chatgpt-implement` or `/chatgpt-implement`.
- [ChatGPT Diff](skills/software-engineering/implementation/chatgpt-diff/SKILL.md): ChatGPT-only raw PR diff ZIP export for manual Gemini analysis. Commands: `@chatgpt-diff`, `/chatgpt-diff`, `@pr-diffs`, `/pr-diffs`. Live invocation only; excluded from native distribution packs and unavailable on other hosts.
- [Router](ROUTER.md): selection, composition, execution and fallback.
- [Invariants](docs/INVARIANTS.md): shared execution, honesty, fallback and security rules.
- [Registry](registry.json): machine-readable catalog of available skills.
- [Taxonomy](docs/TAXONOMY.md): categories and planned specialization.
- [Authoring standard](docs/SKILL_STANDARD.md): contracts and contribution requirements.
- [Platform profiles](platforms/README.md): capability-aware execution.
- [Release runbook](docs/RELEASE.md): verification, staged version history and rollback.
- [Intent](skills/orchestration/intent/SKILL.md): explicit zero-question preflight, concise goal/deliverable/assumptions summary and approval pause; optional sticky mode. Commands: `@intent`, `/intent`, `$intent`.
- [Ask](skills/orchestration/ask/SKILL.md): intent clarification, multiple-choice disambiguation, explicit assumptions, and pre-implementation verification. Commands: `@ask`, `/ask`.
- [Interview](skills/core/discovery/interview/SKILL.md): exhaustive multi-round offline HTML questionnaires, locked decisions, conflict resolution and copyable prompts. Commands: `@interview`, `/interview`, `$interview`. Use Ask for concise clarification, Interview for deep requirements discovery.
- [Good Morning](skills/orchestration/good-morning/SKILL.md): authorized timestamp-based five-hour anchor recommendation and recalibration. Commands: `@good-morning`, `/good-morning`.
- [Create Skill](skills/core/discovery/create-skill/SKILL.md): explicitly convert repeatable conversations or procedures into audited, collision-safe local workflow skills or portable Markdown bundles. Commands: `@create-skill`, `/create-skill`, `$create-skill`.
- [Promote](skills/orchestration/promote/SKILL.md): read-only conversation-to-skill/workflow promotion planning, live main and PR collision checks, canonical paths and ten-section blueprint. Commands: `@promote`, `/promote`, `$promote`.
- [Plan](skills/orchestration/plan/SKILL.md): read-only ten-section implementation blueprints. Commands: `@plan`, `/plan`.
- [Delegate](skills/orchestration/delegate/SKILL.md): 3-6 adaptive workers, 1 reserved independent auditor, strict 9/10 gate. Commands: `@delegate`, `/delegate`.
- [3D](skills/visualization/3d-modeling/3d/SKILL.md): source-grounded interactive 3D models with a 95/100 technical quality gate. Commands: `@3d`, `/3d`, `@threejs-modeling`, `/threejs-modeling`.
- [Architecture Interior](skills/visualization/3d-modeling/architecture-interior/SKILL.md) builds editable 3D interior layouts with furniture, live clearances and parametric openings. Use `@architecture-interior`.
- [Architecture Walkthrough](skills/visualization/3d-modeling/architecture-walkthrough/SKILL.md): interactive walkable architecture and landscapes, CAD-free by default, 95/100 gate. Commands: `@architecture-walkthrough`, `/architecture-walkthrough`.
- [BIM](skills/visualization/3d-modeling/bim/SKILL.md): multi-discipline 3D BIM HTML5 viewer with X-ray ghost modes, instanced rebar, MEPF builders, six-check rebar audit, SAT clash/positive-clearance verification, runtime QA and 95/100 audit. Commands: `@bim`, `/bim`, `$bim`.
- [Render](skills/visualization/3d-modeling/render/SKILL.md): headless CDP capture of 3D HTML viewer angles into geometry-locked photorealistic renders with a 95/100 gate. Commands: `@render`, `/render`, `$render`.
- [Audio](skills/visualization/animation/audio/SKILL.md): opt-in natural-speed narration, procedural SFX and ducking, offline assets and synchronized WebM export. Commands: `@audio`, `/audio`, `$audio`.
- [Animate](skills/visualization/animation/animate/SKILL.md): deterministic technical animations, dual Landscape/Portrait framing, Dark/Light themes, leader labels, phase focus and video export. Commands: `@animate`, `/animate`.
- [2D](skills/visualization/2d-illustration/2d/SKILL.md): parametric SVG/Canvas technical schematics with automated layout audit. Commands: `@2d`, `/2d`.
- [Infographic](skills/visualization/animation/infographic/SKILL.md): narrated 3D/2D motion explainers with dual framing, natural cadence, offline HTML and a 95/100 gate. Commands: `@infographic`, `/infographics`, `$infographic`.
- [How It Works](skills/education/instructional-materials/how-it-works/SKILL.md): adaptive mechanism explainers with synchronized narration and a 95/100 gate. Commands: `@how-it-works`, `/how-it-works`.

- [Ultra](skills/orchestration/ultra/SKILL.md): top-level multi-skill execution, 5-8 adaptive workers and 2 reserved independent auditors per phase, cap separation and drift-safe cold-start verification. Commands: `@ultra`, `/ultra`.
- [Super-Ultra-Mega-Max](skills/orchestration/super-ultra-mega-max/SKILL.md): explicitly authorized continuous improvement, adaptive Delegate/Max/Ultra passes, default 15-pass cap (+10 per explicit continuation; optional unbounded), 10-minute post-completion one-offs, verified milestones and scoped writes within host limits. Commands: `@super-ultra-mega-max`, `/super-ultra-mega-max`, `$super-ultra-mega-max`.
- [Ultra-Max](skills/orchestration/ultra-max/SKILL.md): explicit local-first multi-pass campaign, uninterrupted five passes with each continuation 10 minutes after the preceding pass completes by default, 5-8 adaptive workers and 2 reserved independent auditors per pass, Pass-3-only independent 10/10 early stop and final external-write approval. Commands: `@ultra-max`, `/ultra-max`, `$ultra-max`.
- [Max](skills/orchestration/max/SKILL.md): two coordinated Delegate cycles, 4-7 adaptive workers, 2 reserved independent auditors, holistic 10/10 goal audit and bounded remediation. Commands: `@max`, `/max`.
- [MSDeck](skills/artifact-production/presentations/msdeck/SKILL.md): minimalist interactive 16:9 HTML learning presentations with step navigation, simulations and zoomable media. Commands: `@msdeck`, `/msdeck`.
- [Review](skills/quality-assurance/review/SKILL.md): read-only adversarial review and evidence-based scoring with interactive HTML dashboard or requested report format. Commands: `@review`, `/review`, `@reviewer`, `/reviewer`.

- [Estimate](skills/civil-engineering/construction-management/estimate/SKILL.md): construction cost estimates, BOQ/BOM, unit pricing, Philippine permit/VAT planning and zero-variance reconciliation with conditional Delegate. Commands: `@estimate`, `/estimate`.

- [Count](skills/visualization/image-analysis/count/SKILL.md): verified image object counts and numbered overlays. Commands: `@count`, `/count`.
- [Live Browser QA](skills/quality-assurance/technical-audit/live-browser-qa/SKILL.md): read-only live browser evidence. Commands: `@live-browser-qa`, `/live-browser-qa`, `@browser-qa`, `/browser-qa`.

- [Compact](skills/orchestration/compact/SKILL.md): lossless-for-execution checkpoint. Commands: `@compact`, `/compact`, `@handoff-compact`, `/handoff-compact`.
- [Sim](skills/visualization/interactive-simulations/sim/SKILL.md): interactive numerical simulation and benchmark validation. Commands: `@sim`, `/sim`, `@simulate`, `/simulate`.
- [Analyze](skills/data-analysis/statistics/analyze/SKILL.md): deterministic EDA, statistical/predictive analysis and mobile-friendly summary-first HTML reports with modal filters, PNG export and a 95/100 audit. Commands: `@analyze`, `/analyze`, `@analysis`, `/analysis`.
- [Handout](skills/education/instructional-materials/handout/SKILL.md): print-ready university lecture handouts, worked-example packets, formula sheets, and guided notes as self-contained HTML with deterministic diagrams and a 95/100 audit. Commands: `@handout`, `/handout`.
- [Workbook](skills/education/instructional-materials/workbook/SKILL.md): print-first A4 PDF workbooks and training manuals with accompanying visuals, hands-on labs, 1-page worksheets, pull-out cheat sheets, clickable bookmarks and a 95/100 audit. Commands: `@workbook`, `/workbook`, `$workbook`.
- [Structural](skills/civil-engineering/structural/structural/SKILL.md): deterministic structural analysis, sizing and engineering figures. Commands: `@structural`, `/structural`.

- [Process](skills/visualization/2d-illustration/process/SKILL.md): Map end-to-end system lifecycles into single-file interactive ISO/ANSI SVG flowcharts with clickable step specs, orthogonal routing and progress tracking. Commands: `@process`, `/process`.
- [Zip Present](skills/education/assessment/zip-present/SKILL.md): Build offline 16:9 classroom quiz HTML slideshows with no embedded answers, length-bias audits, dark/light themes and optional ZipGrade key shading. Commands: `@zip-present`, `/zip-present`, `@zipresent`, `/zipresent`.
- [PR Audit](skills/quality-assurance/code-audit/pr-audit/SKILL.md): Audit the last five merged PRs or recent merged changes directly on the codebase without browser use, score a 10-point rubric and produce a fix plan below 9/10. Commands: `@pr-audit`, `/pr-audit`, `@praudit`, `/praudit`.
- [Lit Review](skills/research/literature-review/lit-review/SKILL.md): Conduct systematic or scoping literature reviews with verified DOIs/URLs, PRISMA-lite screening, synthesis matrices and a 95/100 audit. Commands: `@lit-review`, `/lit-review`, `@litreview`, `/litreview`.
- [Manuscript](skills/research/methodology/manuscript/SKILL.md): Draft IMRaD research manuscripts with numerical reconciliation, verified citations, APA/IEEE formatting and a 95/100 audit. Commands: `@manuscript`, `/manuscript`.
- [Android](skills/software-engineering/implementation/android/SKILL.md): native Kotlin apps and games, confirmed intake, isolated build, debug-signed APK and source ZIP, 95/100 verification gate. Commands: `@android`, `/android`, `$android`.
- [Debug](skills/software-engineering/debugging/debug/SKILL.md): Diagnose software defects through reproduction-first hypothesis logs, root-cause isolation, minimal patches, async/PWA race checks and regression verification. Commands: `@debug`, `/debug`.

- [CAD](skills/visualization/cad/cad/SKILL.md): verified DXF/DWG drafting, plotted sheets and CAD scripts. Commands: `@cad`, `/cad`, `$cad`.
- [MCQ](skills/education/assessment/mcq/SKILL.md): bias-audited HTML, compact two-column A4 PDF, and Text Mode assessments, Instructor Notes and exports. Commands: `@mcq`, `/mcq`, `$mcq`.

- [Update](skills/orchestration/update/SKILL.md): four-mode installed user skill reconciliation with explicit diff confirmation. Commands: `@update`, `/update`, `$update`.
- [Update All](skills/orchestration/update-all/SKILL.md): direct full alignment of clean portable skills; prompts only for local edits or unverifiable baselines. Commands: `@update-all`, `/update-all`, `$update-all`.

- [Auto](skills/orchestration/auto/SKILL.md): explicitly select, validate and load an ordered multi-skill stack with one coordinator. Commands: `@auto`, `/auto`, `$auto`.
- [Megacook](skills/orchestration/megacook/SKILL.md): seven worker lanes, one rolling independent auditor, and one pass by default. Commands: `@megacook`, `/megacook`, `$megacook`.
- [Infinite](skills/orchestration/infinite/SKILL.md): explicit 5-minute continuation modifier with a separate 7/10 critic; preserves technical gates and host limits. Commands: `@infinite`, `/infinite`, `$infinite`.
- [Minima](skills/orchestration/minima/SKILL.md): minimal-tool-call direct execution, no optional tests/audits or workers; mandatory gates remain. Commands: `@minima`, `/minima`, `$minima`.
- [Fast](skills/orchestration/fast/SKILL.md): speed-first execution via a single-file or small coupled multi-file (<= ~1,000 LoC total) bypass gate or single-wave 4-10 worker parallel fan-out with disk-first programmatic stitching and no audit loops. Commands: `@fast`, `/fast`, `$fast`.

- [Concise](skills/orchestration/concise/SKILL.md): sticky ultra-terse chat replies with one-turn detail expansion; preserves full deliverable depth. Commands: `@concise`, `/concise`, `$concise`.

Codex invokes all 52 portable active skills via `$<id>` (for example, `$structural`). See the registry for semantic triggers and platform-specific collision handling.

## Optional installation and sync

The invocation above is read-only. Explicit native commands:

| Command | Intent |
|---|---|
| `install ariz31/skills` | Install all active skills |
| `install ariz31/skills <id>` | Install selected skills and required dependencies |
| `sync ariz31/skills` | Reconcile missing/drifted skills |
| `update ariz31/skills [id]` | Refresh existing skills only |
| `@update` / `/update` / `$update` | Interactive four-mode reconciliation; read-only until plan confirmed |
| `@update-all` / `/update-all` / `$update-all` | Direct clean full alignment; locally edited or unverifiable skills require alignment; excludes drafts and ChatGPT-only |

See [installation guidance](docs/INSTALLATION.md). Overwrites require explicit confirmation except clean verified upstream updates explicitly requested via Update All.

Preset bundles: `python3 scripts/package_skill.py --pack teaching --platform codex --output-dir /tmp/teaching`, or `--pack ce --exclude sim`. Available packs: core, ce, dev, research, teaching. Required dependencies cannot be excluded. Release publishing includes pack ZIPs and `PACKS-SHA256SUMS.txt`; local builds enable them with `build_dist.py --packs`.

## Status

v1.25.0 adds BIM v1.2.0 and Render v1.1.0 for multi-discipline BIM viewers and geometry-locked architectural renders.

v1.23.0 adds Architecture Interior and scale-adaptive rendering for 3D and Architecture Walkthrough.

v1.21.0 adds Workbook v1.0.0: print-first A4 PDF workbooks and training manuals with a canonical 5-part flow, three-tier embedded visuals, 1-page Master Worksheets and Pull-Out Cheat Sheets, two-stage integer TOC sync, clickable `pypdf` bookmarks, deterministic PDF verifier and a conjunctive 95/100 gate. Existing domain and coordinator gates are unchanged.

v1.20.0 adds Infographic v1.0.0 and hardens 3D v2.4.0, Animate v1.6.0, Audio v1.1.0, Delegate v1.2.2 and Improve v1.1.1: realistic hero geometry/materials, dense Z-fighting checks, synchronized interfaces/audio, zero idle frames, full-beat visual audits and worker headroom. Independent gates are preserved.

v1.19.0 adds 2D v1.0.0, How It Works v1.0.0, Animate v1.5.0 and Create Skill v1.0.0. Create Skill provides explicit-only local workflow skill authoring, collision confirmation, secret removal, verified persistence or portable fallback. Existing domain and coordinator gates are unchanged.

v1.18.0 adds explicit-only Audio v1.0.0 (natural neural narration, offline procedural SFX and synchronized WebM export) Intent v1.0.0 (zero-question 3-5 line approval pause with optional sticky mode), and Promote v1.0.0 (read-only skill/workflow promotion blueprint with live duplicate checks). Existing domain and coordinator gates are unchanged.

v1.17.0 hardens Persist and Improve (both v1.1.0): unanimous >=9.7/10 and >=9.4/10, capacity-safe fresh auditors, two-failure continuation, three-hop and plateau/oscillation/external-blocker circuit breakers, and seven composition cases. Minimalist UI v1.0.0 adds an explicit-only accessible responsive overlay with a >=95/100 DOM gate. Existing stricter authorized gates and campaign intervals are preserved.

v1.14.1 also upgrades Android to v1.1.0 with reusable minimalist UI, centralized Okabe-Ito high-contrast accessibility, pure Kotlin JVM tests, pooled rendering/audio, verified packaging and rolling release retention. v1.14.1 hardens Three.js runtime animation and multi-agent interface contracts (Animate v1.4.1, 3D v2.3.2, Delegate v1.2.1): validated texture slots, reusable hot-loop resources, shader pre-warming, idle draw gating, scientific label/mobile hygiene, phase-by-phase runtime evidence, coupled kinematics/contact, spatial mass conservation and deterministic load response. v1.14.0 adds Architecture Walkthrough and universal 3D Z-fighting prevention; Animate v1.4.0 standardizes a minimalist movable sidebar, pill-free editorial captions, adjustable typography and Video Export Studio, while 3D v2.3.1 adds anti-spike wheel zoom and complete enclosed interiors with auto-cutaway. v1.13.0 adds Android app/APK delivery and activates the software implementation subcategory. v1.12.0 introduced adaptive orchestration, upfront auditor reservations, separate turn/session caps, static-first two-stage audits, and the bundled compact MCQ PDF template. Ultra-Max requires at least five planned passes, with early success only after three full passes and an independent 10/10 Pass-3 audit.

The registry contains 57 active skills (54 portable and three ChatGPT-only) in 26 active subcategories. Other categories and subcategories are reserved for future specialized skills; they are not implemented merely by being listed. Platform functionality is capability-dependent and must be checked at runtime.

## Execution coordinators

- [Persist](skills/orchestration/persist/SKILL.md): explicit unanimous >=9.7/10 fresh three-auditor loop, local pre-check, capacity-aware dispatch and bounded authorized five-minute continuation after two failures or spawn rejection.
- [Improve](skills/orchestration/improve/SKILL.md): explicit unanimous >=9.4/10 fresh three-auditor loop with mandatory skill compliance, local pre-check, capacity-aware dispatch and bounded authorized continuation.
- [Minimalist UI](skills/artifact-production/html/minimalist-ui/SKILL.md): opt-in movable sidebar, editorial type scale, removable legend, dual themes, mobile drawer and >=95/100 zero-overlap DOM gate; use @minimalist-ui.
- [Investigate](skills/quality-assurance/investigate/SKILL.md): read-only five-lens causal investigation, concise first and evidence expansion on request.

Use `@persist` for the portable audit loop and `@chatgpt-persist` for the separate sticky ChatGPT completion guard. The two are not aliases.

**Window steering:** During Ultra-family post-completion intervals (10 minutes by default), genuine user directions can reprioritize existing authorized scope when the host supports durable delivery. The next claim captures the accepted revision without duplicating or delaying the schedule. Protected gates, budgets, write restrictions and cancellation semantics remain in force; unsupported hosts use manual handoff. Android refinements reuse confirmed intake and invalidate affected build evidence.

```text
Ultra → Max → Delegate (two cycles + Goal Audit)
      → Compact (redacted handoff)
      → relevant domain skills (independent AND gates)
      → one bounded cold-start verification

Ultra-Max → Max / Delegate / Compact / selected domain skills
          → up to five local passes (10-minute post-completion one-off interval, configurable)
          → independent Pass-3 early stop or final pass
          → explicit approval before external promotion

Super-Ultra-Mega-Max → adaptive Delegate / Max / Ultra
                    → 10-minute post-completion one-off loop, no score-based early stop
                    → verified milestones, scoped authorized writes, pause/stop controls

Fast → Bypass Gate (single-shot for self-contained files or coupled modules + tests <= ~1,000 LoC total)
     → OR single-wave 4-10 token-balanced workers (disk-first programmatic stitch)
     → syntax/format or one test-suite sanity pass; structured stitch key/cardinality checks (no audit loops; single-pass domain gate if composed)
```

## Design principles

Canonical skills are small, independently executable and composable. A hierarchical taxonomy organizes them; metadata enables cross-category discovery. Load only relevant instructions. Verify actual deliverables, disclose blockers and never fabricate tool execution or independent review.

## Cross-host distribution

Use pinned release ZIPs or the flat dist branch for local plugin installation. Canonical main retains nested taxonomy. See [installation](docs/INSTALLATION.md) and [release runbook](docs/RELEASE.md); verify native host compatibility separately.

## Draft incubation

See [Drafts](drafts/README.md) for explicit single-skill opt-ins and the [local promotion helper](scripts/promote_draft.py). Drafts are not active skills, included in distribution, or eligible for default installation.
