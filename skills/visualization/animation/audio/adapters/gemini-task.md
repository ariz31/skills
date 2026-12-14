# gemini-task adapter: Audio

Inspect actual text_to_speech:generate_speech availability and signature; use neural TTS only when exposed. Stage WAV/MP3 in authorized temporary workspace (such as /tmp), then use execute_bash, ffmpeg/ffprobe and actual Chromium/Playwright if present. Follow the package-local pipeline and export contract linked in SKILL.md. Verify actual media streams, timing, signal and offline behavior; report unverified gates when runtime tools are absent. Keep source assets in authorized workspace and do not expose credentials.
