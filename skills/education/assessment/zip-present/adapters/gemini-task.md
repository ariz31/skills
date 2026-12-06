# Zip Present: gemini-task adapter

Use exposed Gemini Task workspace tools (execute_bash, view_file, write_to_file, google:show_file and search where applicable).

Execute `scripts/audit_and_shade.py` for bias audit and calibrated key shading; inspect the 16:9 student HTML separately from the instructor key.

If OpenCV or verified bubble coordinates are unavailable, return the stdlib quiz audit and block shading only. If browser rendering is unavailable, label STATIC-CHECKED (RUNTIME UNVERIFIED).
