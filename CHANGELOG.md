# Changelog

## 1.17.0

- Harden portable Persist and Improve to v1.1.0. Persist defaults to unanimous >=9.8/10; Improve remains >=9.6/10. Existing stricter authorized gates remain in force.
- Add fast local pre-checks and capacity-aware fresh auditor dispatch, including 2 + 1 and 1 + 1 + 1 staggering and rejected-spawn recovery.
- Trigger an authorized, idempotent five-minute continuation after two failed waves or admission failure, with manual handoff when unsupported.
- Preserve Delegate's separate applicable gates while preventing its single auditor from substituting for the final three; retain outer coordinator intervals and ChatGPT-only namespace isolation.
- Add trigger and contract regression coverage. Live host smoke verification is separate from repository CI.
