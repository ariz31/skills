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
