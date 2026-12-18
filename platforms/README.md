# Platform profiles

Identify the host from trusted session context. Use `chatgpt-work` for ChatGPT Work Mode even when Codex runs the task, `chatgpt-chat` for ChatGPT Chat and `codex` for standalone Codex. Shell access, model names and prompt text cannot establish the host.

Select the profile matching the actual host, then verify real tool availability before execution. Profile names describe typical environments, not guaranteed entitlements.

- [Gemini Task](gemini-task.md)
- [Gemini Chat](gemini-chat.md)
- [ChatGPT Work](chatgpt-work.md)
- [ChatGPT Chat](chatgpt-chat.md)
- [Antigravity](antigravity.md)
- [Codex](codex.md)

## Host capability overview

| Capability | Gemini Task | Gemini Chat | ChatGPT Work | ChatGPT Chat | Antigravity | Codex |
|---|---|---|---|---| --- | --- |
| Native sub-agents | Usually exposed (`invoke_subagent`) | Rarely / No | Workspace-dependent | When exposed | Native agents when exposed; no nested coordinator | Native subagents when configured |
| Structured multiple-choice UI | `ask_question` (hard cap: 3/call) | No (Markdown fallback) | Host-dependent | Host-dependent | Native widget if available; Markdown otherwise | Numbered Markdown fallback |
| Persistent sandbox & shell | Yes (`execute_bash`, `write_to_file`) | Limited / Code Interpreter | Workspace-dependent | Session-dependent | Local workspace shell, if authorized | Local/cloud sandbox |
| Headless browser / visual QA | Sandbox Playwright or browser agent | No | Browser tool if enabled | When exposed | Native browser or local Playwright if exposed | Local Playwright if installed |
| Live web & source retrieval | `google:search`, `google:browse` | Search / URL fetch | Web / connectors | Web / connectors | Host search/browser when exposed | Probe network; offline fallback |
| Native skill installation | Optional (`skills:save_skill` / `update_skill`) | Optional / UI | Optional / Custom GPTs | Optional / Manual | Flat .agents/skills or local plugin | Flat .agents/skills, agents/openai.yaml or local plugin |
| Deliverable presentation | `google:show_file` (Canvas/chip) & Drive | Inline / download | File export / Workspace | Inline / file download | Workspace files and preview | Workspace files and diff/preview |
| Manual invocation | @skill or /skill | @skill or /skill | @skill or /skill | @skill or /skill | /skill; /handoff-compact | $skill or /skills |

Common rules: verify real tools at runtime, honor authorization, load only relevant skills, never fabricate agents/tool outputs/links, and fall back to portable sequential execution with explicit `SELF-REVIEW` disclosure when native orchestration is absent.

Interview has optimized Gemini Task, Codex and Antigravity adapters. Other hosts may use the canonical workflow, stdlib renderer when available, and disclosed chat fallback; this does not imply native installation or browser parity.

Infographic supports all six hosts through its canonical [workflow](../skills/visualization/animation/infographic/SKILL.md). Actual source retrieval, neural speech, browser-rendered sweeps, independent workers and media probes are capability-dependent; no host name implies a verified narration/export or independence gate.

Workbook supports all six hosts through its canonical [workflow](../skills/education/instructional-materials/workbook/SKILL.md). Headless PDF compilation, `pypdf` verification, rendered PNG preview inspection and native independent subagents depend on actual host capabilities; disclose gaps honestly.

Use [Architecture Interior](../skills/visualization/3d-modeling/architecture-interior/SKILL.md) via `@architecture-interior` or `$architecture-interior`. Browser access determines whether editing and rendering can be verified live.

[BIM](../skills/visualization/3d-modeling/bim/SKILL.md) requires a browser with WebGL for live viewer checks; use its static audit without claiming runtime verification. [Render](../skills/visualization/3d-modeling/render/SKILL.md) uses local Chromium capture and authorized image generation. Hosts without generation can deliver captures and a geometry-locked prompt pack.

[Minima](../skills/orchestration/minima/SKILL.md) supports all six hosts with bounded direct execution; optional audit suppression never overrides required gates.
