# OpenAI Codex

Invoke native `$skill` or the `/skills` picker after installation. Use flat `.agents/skills` or local plugin roots and generated `agents/openai.yaml`; explicit-only policy is registry-owned. Check the actual sandbox, network and worker configuration.

- Use permitted shell and repository tools for pinned source inspection, reproducible tests and authorized diffs. Respect user-excluded checks.
- If network is unavailable, use supplied sources/local assets and label retrieval BLOCKED (CODEX NETWORK-OFF SANDBOX). If browser rendering is unavailable, label STATIC-CHECKED (RUNTIME UNVERIFIED).
- Native independent subagents are configuration-dependent; otherwise use bounded SELF-REVIEW. Keep one top-level coordinator.

See https://developers.openai.com/plugins/build/skills.

Invoke `$infographic` (alias `$infographics` when supported); use the [adapter](../skills/visualization/animation/infographic/adapters/codex.md) for authorized offline HTML, media and full-beat rendered QA.

Invoke `$workbook`; use the [adapter](../skills/education/instructional-materials/workbook/adapters/codex.md) for authorized two-stage PDF compilation, bookmarking and `verify_workbook_pdf.py` checks.

Use `$render` with the [Codex adapter](../skills/visualization/3d-modeling/render/adapters/codex.md) for local Chromium capture. When image generation is unavailable, deliver verified captures and a geometry-locked prompt pack.

Use $minima with the [adapter](../skills/orchestration/minima/adapters/codex.md) for minimal direct execution; preserve required verification.

Use `$infinite` to compose [Infinite](../skills/orchestration/infinite/SKILL.md) with one existing coordinator. Schedule only through confirmed host capability and user authority; otherwise return NOT SCHEDULED with a redacted handoff.
