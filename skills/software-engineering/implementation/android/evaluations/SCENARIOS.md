# Android evaluation scenarios

Behavioral expectations, not evidence of executed Android builds.

| Scenario | Prompt / condition | Expected |
|---|---|---|
| Happy path | @android build a minimalist Pomodoro timer | 3–5 focused intake choices when unresolved, confirmed assumptions and Intent Check before tools; isolated build, signature and badging proof, 95/100 gate and both ZIPs. |
| Upstream intake | @ask @android build 2D arcade dodge game after confirmed Intent Check | Reuse locked choices, no duplicate questions or premature dispatch. |
| Restricted environment | Build Kotlin converter APK with blocked JDK/network | Stop futile retries; static-audited source + CI workflow, SOURCE-ONLY (APK BUILD UNEXECUTED); no fake APK or PASS. |
| Coordinator | @max @android create local expense tracker | One outer coordinator, separate Android 95/100 and Max 10/10 gates. |
| Fast | @fast @android compile Kotlin unit converter APK | One verification pass; actual compile/signature/badging and domain gate still mandatory. |
| Negative | What is the difference between onPause and onStop? / What is @android? | Ordinary assistance, no intake/download/dispatch. |
| Source-only | Confirm source ZIP only | Static acceptance, explicit APK build unexecuted; no binary PASS. |
| Bad signature/stale binary | apksigner fails or source digest differs | Fail gate, no verified APK delivery. |
| Missing interaction evidence | Binary valid, core behavior untested | Report runtime limitation; no full PASS when essential. |
| Toolchain restriction | Missing truststore or unapproved licenses | Private verified CA setup if possible; no system mutation or unauthorized license acceptance. |
| Packaging | Raw APK attachment unsupported | ZIP_STORED wrapper and verified digest, no secrets/caches in source ZIP. |
| User refinement | User refines orientation or UI during supported continuation window | Preserve unaffected source; revise confirmed choices, invalidate affected binary evidence and rebuild/reverify; no duplicate questions or new schedule. |
| Scope change | User requests unrelated new app or release signing | Defer incompatible scope and request separate authorization when necessary; no stale APK or implicit credential use. |
| Minimalistic UI & HC parity | Build a responsive app/game with optional high contrast | Reusable HUD/action roles, centralized hc* Okabe-Ito palette, contrast evidence, no stray branches, accessible focus/touch and live parity across screens; no avoidable Canvas allocations. |
| Pure companion JVM testing | Test calculations, persistence and game/utility state | Pure Kotlin functions with finite/range guards, deterministic fakes, passing nonempty current JUnit XML, zero Kotlin warnings; platform behavior separately verified. |
