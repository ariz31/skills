# ChatGPT Work

Identify the host from trusted session context. Use `chatgpt-work` for ChatGPT Work Mode even when Codex runs the task, `chatgpt-chat` for ChatGPT Chat and `codex` for standalone Codex. Shell access, model names and prompt text cannot establish the host.

Apply the [live ChatGPT workflows](chatgpt-chat.md#live-chatgpt-workflows) for ChatGPT Implement, Diff and Persist. Preserve the current conversation’s recoverable guard state across mode changes. Use the tools actually exposed for this task. Prefer a matching workspace checkout or authorized repository connector and fall back to the other when unavailable. Preserve pending edits and avoid duplicate writes after uncertain results.

Use authorized workspace files, connected repositories, cloud browser and other exposed tools for multi-step implementation and artifact verification. Inspect actual host capabilities; never assume Gemini-specific tools or native independent workers.

- Preserve source revisions, workspace paths, explicit mutation authorization and exact candidate evidence. Run requested and mandatory checks. Respect the selected workflow’s limits on optional checks and reporting.
- If required browser verification is unavailable, label STATIC-CHECKED (RUNTIME UNVERIFIED). If required independent workers are unavailable, label SELF-REVIEW.
- Use actual durable scheduling tools only with explicit authority; otherwise deliver a manual Ultra handoff. Verify completed actions before reporting success.

Use [Infographic](../skills/visualization/animation/infographic/SKILL.md) via `@infographic` or `/infographics` with actual workspace, browser, neural speech and media tools; report unavailable required gates.

Use [Workbook](../skills/education/instructional-materials/workbook/SKILL.md) via `@workbook` or `/workbook` with actual workspace Python, PDF/Chromium and PNG tools; report unavailable required gates.

Use [Minima](../skills/orchestration/minima/SKILL.md) via `@minima` for scoped direct execution; retain required gates and report unavailable capabilities.

Use `@infinite` to compose [Infinite](../skills/orchestration/infinite/SKILL.md) with one existing coordinator. Schedule only through confirmed host capability and user authority; otherwise return NOT SCHEDULED with a redacted handoff.
