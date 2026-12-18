# Skill taxonomy

Categories and subcategories organize the library; they are not executable instructions. Skills are independently installable leaf directories with SKILL.md. The registry is the authoritative list of implemented skills.

| Category | Active Subcategories (Implemented Skills) | Planned / Reserved Subcategories (Not Implemented) |
|---|---|---|
| `core` | `discovery` (`interview`, `create-skill`) | — |
| `orchestration` | `delegation` (`delegate`), `planning` (`ask`, `plan`, `intent`, `promote`), `execution` (`max`, `ultra`, `ultra-max`, `super-ultra-mega-max`, `update`, `fast`, `minima`, `concise`), `session-handoff` (`compact`), `scheduling` (`good-morning`) | — |
| `civil-engineering` | `construction-management` (`estimate`), `structural` (`structural`) | `geotechnical`, `hydraulics`, `surveying`, `transportation`, `materials-testing`, `environmental` |
| `visualization` | `3d-modeling` (`3d`, `architecture-walkthrough`), `animation` (`animate`, `audio`, `infographic`), `image-analysis` (`count`), `interactive-simulations` (`sim`), `2d-illustration` (`process`, `2d`), `cad` (`cad`) | — |
| `artifact-production` | `presentations` (`msdeck`) | `html`, `documents`, `spreadsheets`, `pdf` |
| `quality-assurance` | `artifact-audit` (`review`), `technical-audit` (`live-browser-qa`) , `code-audit` (`pr-audit`) | `remediation` |
| `education` | `instructional-materials` (`handout`, `how-it-works`, `workbook`), `assessment` (`mcq`, `zip-present`) | `curriculum`, `pedagogy` |
| `research` | `literature-review` (`lit-review`), `methodology` (`manuscript`) | `source-verification` |
| `data-analysis` | `statistics` (`analyze`) | `data-cleaning`, `data-visualization` |
| `software-engineering` | `debugging` (`debug`), `implementation` (`android`) | `architecture`, `performance` |

## Storage and composition

Use skills/<category>/<skill-id>/SKILL.md for broad skills, or skills/<category>/<subcategory>/<skill-id>/SKILL.md when specialization warrants another folder. Keep globally unique stable skill IDs regardless of directory depth. A single canonical skill can have many tags and serve several categories. Do not duplicate Three.js instructions across civil engineering, architecture and teaching.

Example: a future interactive RC beam teaching simulation could combine reinforced-concrete-design, instructional-materials, threejs, html-artifact and delegate. These illustrative IDs are not registered implementations yet.

## Execution coordinators

Ultra → Max → Delegate: use Delegate for scoped worker execution, Max for a single primary two-cycle adversarial delivery, and Ultra for selective multi-skill composition with ten Cycle-1 roles and one bounded ten-role fresh verification pass. Super-Ultra-Mega-Max owns explicitly authorized continuous improvement with adaptive engine selection and host-budget pause controls. Ultra-Max owns bounded multi-pass scheduled local-first campaigns. Fast owns explicit speed-first direct execution or single-wave 4-10 worker parallel fan-out without formal audit loops. Compact supports checkpoint extraction; it is not another coordinator. Concise modifies chat reply formatting only, not execution coordination or artifact quality.

## Expansion

Add new subcategories to registry.json as needed. Prefer separate skills when the execution contract, prerequisites or deliverable materially differs; use references for variants that share the same workflow. Avoid category-level catch-all skills containing unrelated procedures.


10 categories, 43 subcategories: 25 active and 18 planned/reserved.

The civil-engineering category also contains two draft incubator subcategories:
`mepf` (electrical, plumbing, mechanical, electronics) and `permitting`
(code-check, permit-pack). Draft subcategories do not increase the active
catalog or release pack counts.

Minima owns explicit current-turn direct execution with minimal calls and no optional audits; it never replaces mandatory verification or an audited coordinator.
