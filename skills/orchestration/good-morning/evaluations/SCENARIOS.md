# Good Morning behavioral evaluations

| Scenario | Required outcome |
|---|---|
| @good-morning with 14 valid timestamps | Provisional 07:00, no schedule writes |
| 23:00 candidate | Circular window includes 00:00 through 03:00 |
| Duplicate and automated ping | Excluded and documented |
| Recalibration gain 0.029 | Retain current recommendation |
| Gain 0.03 and shift one hour | Recommend change, no mutation absent approval |
| Missing native tools | Export/manual proposal, NOT SCHEDULED |
| Existing schedules during sync | No schedule mutations |
| Casual greeting | No activation |
| Daily ping (compact-window default) | 1 line, <= 20 words, 0 tool calls, zero headings/tables, no quota-reset claim; approved times precomputed |
| Daily ping (bare-minimal option) | 1 line: `Good morning.`, 0 tool calls, no extra text |
| Setup/manual run (default) | <= 3 short lines, <= 60 words, zero headings/tables, actual schedule state |
| Weekly recalibration (kept or recommend change) | 1 line, <= 30 words, zero headings/tables, both scores when available, no unapproved mutation; sparse keeps current |
| Pause/resume/delete/override | 1 line, <= 25 words, zero headings/tables, exact diff and approval before mutation or verified post-action state |
| @good-morning details (opt-in breakdown) | Full counts, exclusions, candidate table, baseline comparison, DST/evidence limitations, diff/rollback |
