---
name: android
description: Build, sign and verify Kotlin Android APKs (@android, /android).
---
# Android

Build native Kotlin Android apps and games; deliver a verified debug-signed APK and Android Studio source project by default. Read the [toolchain and audit contract](references/toolchain-and-audit-contract.md) and [architecture and UI patterns](references/architecture-and-ui-patterns.md) before implementation or verification. Inherit shared invariants.

## Activation and scope

Use @android, /android, $android or substantive requests to create, port or compile native Android apps, games or installable APKs. Exclude conceptual Android questions, requests explaining this skill, troubleshooting without creation and web/PWA builds.

## Step 1: Mandatory intake

Before writing source, downloading SDK tools or dispatching workers, resolve material unknowns through 3-5 focused multiple-choice questions when needed; never pad or repeat decisions. Reuse confirmed ask or interview requirements and question budgets; complete only missing choices.

1. Core goal: utility, 2D Canvas game, local CRUD/tracker, calculator/visualizer or custom.
2. UI: Jetpack Compose or XML/custom Canvas View; portrait, landscape or adaptive.
3. Data/device: local SharedPreferences/Room, audio/haptics/sensors or network/API; high-contrast and handedness options when relevant.
4. Deliverable: APK + source ZIP (default), APK only or source only.

Disclose overrideable assumptions: AGP 9.5.0 with built-in Kotlin, Gradle 9.6.0, JDK 17, minSdk 26, targetSdk/compileSdk 36, Build Tools 36.0.0, debug signing APK Scheme v2+, adaptive vector icon and no missing assets. Lock confirmed Intent Check (Goal, Key Choices, Assumptions, Deliverable); respect host question limits. Accept explicit user refinements at safe boundaries, update affected choices, and invalidate/reverify affected build evidence; do not repeat unaffected intake. Source-only selection does not require building but cannot receive verified APK status.

## Step 2: Toolchain

Probe shell, disk, JDK, SDK, network and authorization; isolate SDK, Gradle cache and build artifacts in a private /tmp directory. Never modify /etc or system certificate stores. Use verified distributions and scoped license acceptance as described in the contract. If build prerequisites are unavailable, stop futile retries; deliver static-audited source ZIP including CI build workflow, labeled SOURCE-ONLY (APK BUILD UNEXECUTED), with precise blocker and unverified gate.

## Step 3: Architecture

- Gradle: settings.gradle.kts, build.gradle.kts, gradle.properties, complete Gradle wrapper, app/build.gradle.kts, app/proguard-rules.pro, CI build workflow and README.
- Manifest, strings, themes, vector adaptive/round launcher icons, layouts/drawables as applicable. Modular Kotlin under app/src/main/java/<package>/ for configuration, domain/engine, persistence, audio/input, UI/rendering and MainActivity.
- Use vector drawables and procedural AudioTrack where appropriate; no unnecessary permissions or missing binary assets. Pause loops/sensors in onPause(), resume in onResume(), release resources in onDestroy(); avoid allocations in onDraw(). Respect orientation, cutouts, accessibility and consent. Handle system-bar and cutout insets for mandatory Android 16 edge-to-edge. Apply minimalist UI, centralized hc* palette, pure Kotlin companion tests, reusable Canvas/atlas and static hygiene per the patterns reference.

## Step 4: Audit and delivery

1. Static XML/resource pre-audit; build the exact staged source in isolated /tmp with gradle testDebugUnitTest assembleDebug --no-daemon --stacktrace. Synchronize fixes and rebuild final source.
2. Check actual BUILD SUCCESSFUL, passing nonempty JUnit XML and zero Kotlin warnings, apksigner verify --verbose (v2+) and aapt2 dump badging; verify package, SDKs, label and launchable activity. Test requested interactions on emulator/device if available; disclose unexecuted checks.
3. Apply the contract's 95/100 gate, zero critical defects and no unverified essential requirements. Never invent runtime evidence or call debug signing release-ready.
4. Deliver verified APK (or <app-slug>-apk.zip with ZIP_STORED) and <app-slug>-android.zip per confirmed scope; verify saved artifacts and give concise safe sideload instructions.

## Composition

delegate, max, ultra, ultra-max, super-ultra-mega-max and fast use one outer coordinator, shared board/retry budgets and nonoverlapping ownership. Preserve Android's independent 95/100 gate alongside selected gates. Under fast run a single verification pass, not multi-cycle loops; never waive actual APK compile/signature proof for verified delivery. With review or debug preserve read-only/reproduction constraints; fixes require authorization. See the [contract](references/toolchain-and-audit-contract.md).

- [Antigravity adapter](adapters/antigravity.md)
- [Codex adapter](adapters/codex.md)
- [Gemini Task adapter](adapters/gemini-task.md)
- [Evaluation scenarios](evaluations/SCENARIOS.md)
