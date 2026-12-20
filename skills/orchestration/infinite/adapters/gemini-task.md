# Infinite · Gemini scheduled task

Use the active parent campaign and run Pass 0 in a caller-owned durable workspace. Before every pass, check authorized new steering and validate exact candidate/revision; give stop and pause priority. After acceptance persist the candidate, audit result and steering revision. If the host supports authorized one-off scheduling, reserve exactly one wake for completion plus five minutes and retain its confirmation. Never install recurring cron or parallel wakes. No unsupported cadence claims; emit a redacted DEFERRED-HANDOFF / NOT SCHEDULED instead.

Optionally retain five superseded, reproducible scratch bundles when the user authorized cleanup; never prune source data, the current candidate, last verified rollback, or user files. Otherwise report disk pressure and pause. Keep state and outputs outside the skill package.
