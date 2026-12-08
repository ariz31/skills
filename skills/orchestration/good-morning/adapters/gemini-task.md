# Good Morning — Gemini Task

Inspect actual tool signatures. If exposed and authorized, use conversations:list for timestamp-only history, schedules:list for inventory, and schedules:create_time_based or schedules:update_time_based for explicitly approved changes. schedules:pause, schedules:resume and schedules:delete are separate destructive/state-changing operations requiring specific authorization; never use during skill sync. Verify returned IDs and recurrence. If unavailable, request exported timestamps and give a proposal; never fabricate provider quota behavior.
