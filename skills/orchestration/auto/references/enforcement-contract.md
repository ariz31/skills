# Load-before-act contract

1. Validate the ordered stack against active, host-compatible catalog metadata. Retain required dependencies and narrow authorization to the current task. If the validator cannot run, apply the same checks manually and report the limitation.
2. Load every skill and required dependency from the current trusted source. Record the exact route, source or version where available, and the actual load result. A mention, CLI recommendation or package path alone is not evidence of loading.
3. On load failure, disclose the failed skill and why. Substitute only an unpinned skill with a compatible verified capability, revalidate and load it. If a pin cannot load or required verification cannot be met, halt and report the blocker. Do not work around permission or safety gates.
4. After a valid stack is fully loaded, execute in role order. Do not pause for routing approval alone; active intake, authorization and verification gates still apply. Only one coordinator controls work. Optional modifiers cannot create or broaden permissions, dispatch or scheduling.
5. Close with:

| Order | Skill | Role | Load Status | Gate / Outcome Summary |
|---|---|---|---|---|

Statuses: LOADED, SUBSTITUTED, FAILED. The substitution entry names both skills and reason. Do not report a gate as passed without its evidence.
