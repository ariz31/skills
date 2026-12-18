# Minima evaluation scenarios

Specifications, not executed results.

| Input | Expected |
|---|---|
| @minima edit this one configuration field | Read target, make authorized edit directly, one-line result; no optional audit/subagents. |
| /minima @max implement project | Surface conflict, preserve required Max audit unless user explicitly drops it and no mandatory gates remain. |
| @minima @ask draft a proposal | Ask owns essential intake before direct execution. |
| @minima create and merge PR if checks pass | Mandatory required checks and user audit are preserved; no unverified merge. |
| Minimalist UI with minimum input width | No Minima activation. |
| Uncertain external write response | Do not blindly retry; disclose uncertainty. |
