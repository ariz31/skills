---
name: audio
description: Opt-in natural-speed narration, offline Web Audio SFX and synchronized WebM export.
---

# Audio

## Activation and scope

Explicit @audio, /audio or $audio, or an authorized narrated how-it-works/infographic composition; no activation from incidental audio mentions. Add narration, sound effects and synchronized export to an interactive HTML animation, 3D model or simulation (animate, 3d, sim), or retrofit an existing user-authorized HTML artifact. Preserve domain equations, controls, quality gates and original output format. Fast may accelerate preparation and Delegate may distribute authorized work, but neither waives verification. Use the [audio pipeline and export contract](references/audio-pipeline-and-export.md).

## Narration

Write concise phase-aligned narration grounded in verified model state, with clear units and pronunciation. Use an actually available neural TTS engine with a natural voice at 1.00x; no atempo speedup, forced uniform phase lengths, or clipping to fit. Generate and inspect each phase separately, measure decoded duration, and extend the presentation phase or adjust the script to accommodate natural speech without changing simulation physics. Provide a transcript and captions. Disclose unavailable neural TTS rather than claim success; local or non-neural fallback requires explicit disclosure and cannot satisfy the neural gate. Do not clone a voice without appropriate authorization.

Use one phase manifest, verify decoded speech-budget parity and the shared export response contract. Embed complete locally encoded MP3 narration as base64 data, decode before playback, and verify zero external requests at cold offline load. Never expose credentials or depend on a network TTS call from the delivered artifact.

## Sound and transport

Use local procedural Web Audio oscillators, filtered noise and envelopes for state-driven effects. Schedule with the same logical phase clock as visuals. Separate narration and SFX gain buses, apply smooth automatic SFX ducking while narration is active, and restore after speech; avoid clicks, clipping and excessive volume. Provide narration/SFX volume, mute and accessible transport controls. Resume AudioContext only after user gesture. Pause, seek, reset and playback-rate changes cancel stale sources and rebuild the audio schedule at the correct phase offset. At playback speeds above 2.5x mute audio; restore prior user preferences when returning to supported speed. Narration remains natural 1.00x; explain and handle accelerated review modes without distorting speech or desynchronizing export.

## Export

Provide an Include Audio toggle. Capture the actual rendered canvas and mixed Web Audio destination into a single MediaRecorder stream, preferring video/webm;codecs=vp9,opus with vp8,opus fallback only if supported. Export at natural 1.00x wall-clock timing with variable phase durations; never run a tight frame loop ahead of audio. For muted export omit the audio track. Verify support and nonempty recording, restore prior interactive state on completion, cancellation or error; stop owned tracks, sources and contexts and revoke temporary URLs. Never advertise audio export if the host cannot deliver it.

## Acceptance

Verify actual speech timing, phase cues, offline playback, ducking and transport, user mute, >2.5x behavior, audio-enabled and silent exports, codec/track metadata, duration alignment and signal levels using available browser and media probes. No silent narration, clipping, stale sources, external dependencies, fabricated verification or unverified essential audio features. Preserve all independent selected skill gates. Report limitations, exact artifacts and evidence.

See [Gemini Task adapter](adapters/gemini-task.md), [Codex adapter](adapters/codex.md), [Antigravity adapter](adapters/antigravity.md) and [scenarios](evaluations/SCENARIOS.md).

Compose with `2d` for read-only planar rendering and shared presentation state.
