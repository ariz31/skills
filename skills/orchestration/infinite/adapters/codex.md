# Infinite · Codex

Invoke explicitly with `$infinite` and the intended parent/domain. Run Pass 0 using the installed package script and explicit absolute inputs:

```bash
python3 scripts/preflight_guard.py --workspace /absolute/workspace \
  --state /absolute/workspace/state.json --campaign-id CAMPAIGN \
  --base /absolute/workspace/candidate --sha256 SHA256_HEX \
  --require-tool python3
```

Repeat `--require-tool` for required executables, or omit it when none are needed. State and candidate must both be inside the workspace. The guard validates prescribed paths and hashes without writing state or running executables. Use one authorized parent process and verify the technical and critic gates separately.

Codex CLI alone is not a durable scheduler. If the host has no explicitly authorized compatible scheduler, output a redacted DEFERRED-HANDOFF / NOT SCHEDULED and let the owner or approved external runner resume. Re-read current steering and reverify workspace and candidate on resume; do not install cron, publish or grant external rights.
