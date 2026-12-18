# Gemini Task adapter

Inspect exposed tool signatures before use. Load and persist confirmed render preferences via `memory_view` / `memory_save` under `workflows/render_preferences` and display the Active Render Preferences summary in chat. Run `scripts/capture_html_views.py` via `execute_bash` (requires `websockets` + headless Chromium), inspect captured HUD-free PNGs with `view_file`, and generate geometry-locked photorealistic renders via `image_gen:generate_image` passing each viewport PNG in `image_references`. Deliver verified outputs via `google:show_file`. If headless Chromium or image generation is unavailable, deliver verified partial artifacts and disclose the missing gate without simulating renders.

For BIM-composed renders, pass matching frozen runtime QA with `--bim-qa qa/qa_metrics.json`; require all upstream domain gates, unchanged source/layer state, live capture metrics and visually compare each shot.
