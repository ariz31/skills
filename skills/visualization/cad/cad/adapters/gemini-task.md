# CAD: gemini-task adapter

Use exposed Gemini Task tools (`execute_bash`, `view_file`, `write_to_file`, `google:show_file`, and search/Drive reads when needed); inspect tool signatures first and never expose raw sandbox paths in chat.

Run Python `ezdxf` (install without `sudo` if missing) and `scripts/cad_audit.py` via `execute_bash`, inspect rendered PNG/PDF sheets with `view_file`, and deliver final `.dxf`, plotted `.pdf`, and optional `.dwg`/`.lsp`/`.scr` artifacts via `google:show_file`.

If ODA File Converter or LibreDWG (`dxf2dwg`) is absent, keep the verified R2018 `.dxf` and plotted `.pdf` as primary outputs, disclose the fallback, and never rename `.dxf` to `.dwg`. If sheet rendering is unavailable, run geometric `ezdxf` checks and label output `STATIC-CHECKED (VISUAL UNVERIFIED)`.

For multi-sheet (`>= 3` sheets) sets under `delegate`, use native subagent tools (`invoke_subagent`, `conversations:list` with `only_return_subagents: true`, `conversations:read`, `send_message`) without nesting subagents; under `max` or `ultra`, share the coordinator's outer remediation budget.
