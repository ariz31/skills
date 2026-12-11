# Gemini Task adapter: Delegate

Before dispatch, reserve the canonical auditor slots and deduct them from available host capacity; launch auditors only on an exact candidate. Separate per-turn concurrency from cumulative session/pass limits; record both and actual launches/identities. Use bounded waves without resetting caps. No filler or fabricated independence. Stage 1 static/contract/focused unit checks precede authorized Stage 2 targeted runtime/visual/WebGL checks. Respect repository/user prohibitions; missing essential evidence blocks PASS.

Use these mappings only when the actual tool interface exposes them. Do not invent tools or parameter schemas; inspect available signatures and adapt accordingly.

| Portable operation | Gemini Task tool from the supplied workflow |
|---|---|
| Launch worker, assembler, auditor | invoke_subagent (role, self-contained prompt) |
| Inspect all worker statuses on wakeup | conversations:list with only_return_subagents: true |
| Read completed worker outputs | conversations:read |
| Re-task an existing worker | send_message |
| Replace failed worker | invoke_subagent |
| Deliver a workspace file | google:show_file or available Workspace link |

Launch 3-6 adaptive workers in bounded waves when appropriate; reserve the fresh auditor slot before dispatch and launch the auditor after assembly. Keep the coordinator responsible for dispatch and retry loops; no nested delegation. Provide file paths to the assembler rather than importing all drafts. On every wakeup inspect all dispatched workers. If a named tool is unavailable, use a real equivalent or the canonical sequential fallback. Do not claim an independent audit if the host cannot supply it.
