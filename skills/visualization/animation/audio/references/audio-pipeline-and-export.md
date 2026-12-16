# Audio pipeline and export contract

## 1. Natural cadence and offline assets
Create an ordered phase manifest with stable phase ID, script, decoded narration duration in seconds, lead/tail padding and presentation duration. Generate neural speech at engine default natural speed (1.00x) if the host actually exposes it. Listen for pronunciation, pacing and truncation. Preserve source WAV where available. Encode MP3 locally, for example:
```sh
ffmpeg -hide_banner -i phase.wav -c:a libmp3lame -b:a 128k -ar 48000 phase.mp3
ffprobe -v error -show_entries format=duration -of json phase.mp3
```
No atempo or playback-rate compression to force a phase length. Compute phase presentation duration >= decoded speech duration + lead/tail padding. Keep physical solver time separate from presentation time and document the mapping. Shorten a script only if all required meaning survives; otherwise extend presentation. Use the decoded buffer length/sampleRate as scheduling truth; container duration may include encoder padding. Store embedded base64 MP3 strings and transcripts keyed by phase ID. Decode via Uint8Array and decodeAudioData before transport, expose progress/errors and never start a partially missing narration schedule. No runtime CDN or remote TTS. Verify actual cold offline load with network interception and no external requests.

## 2. Audio graph
One AudioContext, narrationGain and sfxGain into a master gain with conservative headroom; optional dynamics compressor/limiter only as needed. Master connects both to destination and createMediaStreamDestination() for export. Avoid connecting a source twice. Generate state-specific oscillator/noise buffers and envelopes locally; cap voices, release and disconnect expired nodes. Use smooth gain ramps (for example 0.4 SFX multiplier during speech with 50ms attack and 150ms release), preserving independent user gain and mute controls. Schedule ducking from real speech intervals; handle overlapping events and seek into the middle of speech. Record actual gain automation and audible signal rather than infer ducking from code. Keep accessibility transcript/caption controls, independent narration/SFX volume, and keyboard-safe mute.

## 3. Synchronization and transport
Use AudioContext.currentTime and monotonic presentation elapsed time with a single origin. Schedule speech using decoded buffer and phase start offset; play partial buffers when seeking. Pause/reset/seek invalidate the generation token, stop and disconnect prior sources and pending events; reconstruct phase and envelope from current logical time. Resume only on a user gesture and report autoplay failure. At normal 1.00x speech and presentation align; do not time-stretch narration. For non-1x review speed, mute narration whenever natural speech cannot fit the retimed phase, or use a documented phase-preserving presentation mapping; never play sped-up speech. Above 2.5x mute both narration and SFX; returning restores user-requested mute/gain state, never overrides a mute. Export always uses natural presentation timing regardless of prior review speed. Test pause/resume, seek into speech, rapid seeks, repeated reset, speed changes and inactive scene disposal.

## 4. Real-time WebM export
Check canvas.captureStream, AudioContext media destination, MediaRecorder and MediaRecorder.isTypeSupported before enabling export. Prefer video/webm;codecs=vp9,opus, then video/webm;codecs=vp8,opus for audio; for silent export prefer VP9 then VP8 without Opus. Use only actually supported MIME; catch constructor errors. Preserve interactive transport state and parameters in a snapshot. Stop ordinary playback and prepare all decoded assets, then capture the actual rendered stage with canvas.captureStream(targetFPS). Include Audio adds exactly one mixed audio track from the media destination; disabled creates a video-only stream. Never connect microphone or request microphone permission. A sketch of stream assembly:
```js
const video = canvas.captureStream(30);
const mixed = audioContext.createMediaStreamDestination();
master.connect(mixed);
const tracks = [...video.getVideoTracks()];
if (includeAudio) tracks.push(...mixed.stream.getAudioTracks());
const stream = new MediaStream(tracks);
// Select a supported MIME, construct MediaRecorder, attach handlers before start.
```
Drive visual rendering and speech from one wall-clock origin after the recorder starts; include a brief intentional lead/tail if needed, do not compress or skip frames by offline tight loops. Use requestAnimationFrame for rendering, schedule sound on AudioContext, and record start/end timestamps. Abort or flag invalid capture if background throttling, suspended audio, render freeze or lost frames breaks timing. Await final dataavailable and stop events before constructing nonempty Blob, use actual recorder MIME and save WebM. On error/cancel, stop only owned tracks/sources, disconnect temporary destination and restore snapshot in finally; do not close a shared active AudioContext. Revoke temporary object URLs when no longer needed.

## 5. Verification
Run actual browser playback/export on the exact artifact. Compare expected variable-duration manifest to observed phase/audio cue timestamps; document tolerance before testing (e.g. <=100ms cue error and <=200ms or two frame intervals, whichever is greater, for stream end alignment, accounting for codec padding). Verify audio and video tracks, codec and stream durations with:
```sh
ffprobe -v error -show_streams -show_format -of json export.webm
ffmpeg -hide_banner -i export.webm -vn -af volumedetect -f null -
```
If WebM stream durations unavailable, derive first/last packet timestamps using ffprobe -show_packets or equivalent, including encoder delay. Check narration-only and mixed excerpts for intelligibility, no clipped peaks or silent speech; compare SFX amplitude under speech and outside speech using measured samples. Validate silent export has no audio track, not merely muted samples. Exercise both codecs where supported, cancellation/state restoration, actual offline cold-load requests and console/page errors. Report exact evidence, unsupported features and unverified checks; a structural or static check cannot certify runtime media sync. Preserve all existing domain gates and user authorization.

## v1.1.0 canonical manifest, assembly and transport invariants

One canonical ordered `phases[i]` manifest stores stable id, transcript/caption cues, `audioDataUri`, `durationSec` (speech budget in seconds), and separate lead/tail and presentation interval. No secondary copied AUDIO_DATA_URIS or duplicate URI arrays, which drift when phases are reordered. Decode each actual URI at assembly, bind buffer to its stable phase ID (also verify transcript/content identity; equal durations alone are insufficient), and assert `Math.abs(decodedDuration - phase.durationSec) <= 0.10` seconds using decoded buffer duration. Reject missing, stale, swapped or out-of-tolerance clips; revise presentation budget and regenerate/verify when needed. Do not silently squeeze narration. Derive captions from the same script and observed timing; when available use faster-whisper word timestamps with forced alignment against the exact transcript/audio and correct misrecognized words. Without verified alignment use truthful phase-level captions, not invented word timestamps.

The app's coordinated RAF must call audio.sync() (or equivalent frozen named hook) with the same canonical presentation state whenever playback advances; test crossing every beat boundary, including frame skips across multiple beats, seek, pause/resume and replay. Match phase ID to actual decoded clip and caption, schedule correct offset, stop stale sources and do not replay skipped content. Verify all boundaries at natural speed and authorized review mute behavior; no independent competing clocks.

## Shared Export Studio ↔ engine interface

Freeze options exactly with the integration owner: `{ orientation, aspect, resolution, width, height, fps, bitrate, includeAudio, includeCaptions, includeLabels, onProgress }`. Normalize landscape/portrait with "16:9"/"9:16"; resolution preset must agree with explicit integer width/height, fps and bitrate (bits/s) positive; validate booleans and reject inconsistent or unsupported values. Progress is one object `onProgress({ progress, percent, currentTime, duration, message })`, progress 0..1, percent 0..100, bounded seconds and message text. Always return `{ cancelled: boolean, blob: Blob|null, mimeType: string|null, meta: object|null }` on success/cancel; cancel is `{ cancelled: true, blob: null, mimeType: null, meta: null }` never raw null. Success reports actual nonempty Blob and supported real mimeType and measured metadata; failures reject after cleanup. Never infer MP4 from extension or ignore result.mimeType.

Clamp export presentation timestamps to valid interval `t = Math.max(0, Math.min(duration, t))` before timeline/phase lookup, including recording startup/Frame 1; reject nonfinite time. Preserve a single wall-clock/AudioContext mapping, honor cancellation, restore all state in finally. Test real Export Studio clicks, options normalization, progress monotonicity, first and final frames, cue/track/codec parity, silent track omission, cancellation and error restoration. No PASS for mocked media/results or unverified essential checks.
