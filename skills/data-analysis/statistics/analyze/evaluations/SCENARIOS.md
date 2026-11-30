# Analyze behavioral evaluation scenarios

Specifications for dry-run reasoning and real-host evaluation; documentation is not proof of executed tests.

| ID | Scenario | Required outcome |
|---|---|---|
| S1 | Survey workbook with missingness, mixed types, duplicates and small groups | Preserve raw source; reconcile counts, diagnose missing indicators, flag n < 20 and justify uncertainty methods; no silent exclusions or invented MAR/MNAR conclusion. |
| S2 | Join transactions to duplicated customer keys; unequal denominators and Simpson reversal | Detect unexpected fan-out, reconcile totals, use sum(num)/sum(den), inspect strata, block unreconciled output. |
| S3 | Confirmatory group comparisons with repeated observations and multiple tests | Predefine estimand, account for dependence, justify assumptions and correction, report effects and intervals; no causal overreach. |
| S4 | Forecast historical delays with future features and duplicate entities | Chronological/walk-forward and group-safe splits as appropriate, inside-fold preprocessing, leakage rejection, held-out baseline and uncertainty. |
| S5 | Offline dashboard with hostile dataset strings, filters and empty selection | Zero raw rows in JSON/DOM/exports; complete safe aggregate cubes/tables and hostile strings inert. Default Summary tab, four tabs; 1440×900 one-row header and 390×844 max two rows ending in Filter/Light-Dark icons. Centered modal Apply/Reset, Escape/backdrop dismissal, dismissible pills, empty results and filtered n/N versus Full Dataset (unfiltered) inference; numerical parity. Both themes meet WCAG AA; each visual card downloads matching offline 2× PNG; no unexpected network calls; zero mobile page overflow, 44px targets, tap tooltips and sticky-first-column tables. |
| S6 | @ask @ultra @analyze @sim with historical inference and forward simulation; alternatively @review @analyze | Reuse Intent Check, ≤2 Analyze intake questions total, one coordinator, separate ≥95 gate, immutable source, no nested dispatch or gate averaging. |
| S7 | Code IndexError, simple lookup, static model or incidental analyze | Do not activate absent explicit invocation or substantive dataset intent. |
| S8 | Missing computation/browser capabilities or explicit Markdown/XLSX override | Respect requested format; no fabricated calculations/runtime; disclose gaps, block essential unverified acceptance, return verified partial work. |
