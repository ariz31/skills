# Handout audit protocol

## 1. Exact-candidate audit

Freeze course level, objectives, scope, archetype, output, sources and artifact identity. Inspect actual saved candidate. Score each criterion from observed evidence, justify deductions, and never award unsupported points.

| Criterion | Points | Required evidence |
|---|---:|---|
| Content & Explanation | 30 | Accurate textbook-grade concepts, derivations, assumptions, limits and meaningful examples |
| Math & Unit Verification | 25 | Deterministic Python checks of each quantitative value, conversion, table and answer; dimensions, rounding, notation and diagram-equation agreement |
| Pedagogical Structure | 20 | Level, measurable objectives, canonical flow or justified compression, graded objective-mapped practice and synchronized keys |
| HTML/Print/Download Controls | 15 | Exact saved artifact, valid HTML/JS, rendered math, responsive screen/print, working export/toggle controls; equivalent checks for non-HTML |
| Grounding & References | 10 | Traceable verified sources, read-only instructor inputs, honest assumptions and non-certification framing |

## 2. Critical defect veto

PASS requires >=95/100, zero critical defects, and no unverified essential requirement. Wrong or unverified numerical answers, unit/symbol mismatches, missing required diagrams, diagram-equation contradictions, fabricated citations/formulas/proof, skeletal explanations, broken print/download controls, raw math delimiters, clipped figures, missing instructor mode, misleading answer exposure and strict-offline failure veto PASS. For non-HTML formats verify equivalent applicable requirements. For qualitative handouts justify nonapplicable numerical checks and assess factual/source accuracy; do not invent calculations.

## 3. Verification procedure

- Recompute numerical inputs/outputs, conversions, signs and solutions in Python; retain actual scripts/results and compare displayed values with tolerances. Cross-check figures and model/member IDs without modifying supplied verified results.
- Inspect objective-to-practice mapping, sequencing, citation evidence, answer IDs and untrusted-input safety.
- Test actual saved HTML initial load, math rendering, print, downloaded HTML reopening, optional Markdown, guided modes, answer visibility, viewport/print pagination, accessibility, overflow, figure labels, console and offline behavior. Static inspection is not runtime proof.
- For PDF/DOCX/Markdown inspect actual deliverable and applicable equation, figure, page layout, answer separation and integrity. Never claim compilation or browser execution that did not occur.

## 4. Remediation & Reporting

When Delegate, Max or Ultra is active, target listed defects to responsible workers, rebuild and reverify affected sections, figures and controls under the single coordinator's shared retry budget (<=3 outer rounds, Delegate <=3 cycles; never reset retry caps). Apply all gates conjunctively on exact final candidate, without averaging. Standalone targeted remediation is bounded to two rounds; deliver verified partial work and Gap Report if blocked.

Report **Score (X/100)**, **Verdict (PASS/FAIL)**, **Delegate / Coordinator Gate (>=9/10 if active)**, verification evidence (Python summary, diagram audit, HTML/DOM/print checks), artifact fingerprint and explicit capability disclosures: STATIC-CHECKED (RUNTIME UNVERIFIED) without browser, SELF-REVIEW without independent workers, and blocking quantitative PASS without Python. Report assumptions and limitations; never certify unexecuted essential checks.
