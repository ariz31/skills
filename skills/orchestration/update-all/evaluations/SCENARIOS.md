# Update All behavioral specifications (not real-host execution results)

| Situation | Expected disposition |
|---|---|
| Explicit @update-all, verified missing skill | Add directly; verify exact readback. |
| Installed verified prior package with upstream change | Update (Clean) without extra alignment, preserve enabled state and back up. |
| Changed nested file, missing file, extra local file, malformed/missing manifest or unverifiable origin | Update (Locally Edited); withhold pending explicit alignment, continue independent clean items. Never trust edited manifest alone. |
| Local changes after inventory but before write | Invalidate clean status or prior approval; do not overwrite. |
| Exact target package matches | Unchanged; no write. |
| ChatGPT-only, draft, local-only, system or unsupported host | Excluded/Local-only or blocked; no writes, no system enumeration. |
| --dry-run with unknown baseline | Read-only diff, zero staging or native writes. |
| Native save or update only supports single file, no readback, or MIME rejected | Block affected skill and dependents; continue independent clean work, no false native parity. |
| Both sync skills need refresh | Freeze instructions and update update/update-all last. |
| Ordinary @update or quoted @update-all command | Preserve ordinary approval or no activation, respectively. |
