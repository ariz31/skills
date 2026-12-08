# MCQ: gemini-task adapter

Use exposed Gemini Task tools (`execute_bash`, `view_file`, `write_to_file`, `ask_question`, `google:show_file`, and browser tools where available).

When required intake specs are missing, use `ask_question` (`ask` intake) before drafting. Run `scripts/mcq_audit.py` via `execute_bash` on the exact saved deliverable, inspect HTML Mode screen/print and single-row toolbar layout with browser tools or `live-browser-qa` when available, and deliver the final file via `google:show_file`. Use native subagents only under a single top-level `delegate`, `max`, or `ultra` coordinator budget with no nested dispatch.

If browser rendering is unavailable, label static checks `STATIC-CHECKED (RUNTIME UNVERIFIED)`. If Python is unavailable, disclose `MANUAL-AUDIT (PYTHON UNAVAILABLE)`. Without native delegation, run sequential passes labeled `SELF-REVIEW`.
