# Android Toolchain, Audit, and Composition Contract

## 1. Isolated toolchain bootstrap

Pin defaults Kotlin 2.0.21, AGP 8.7.3, Gradle 8.9, JDK 17, minSdk 26, compileSdk/targetSdk 35, build-tools 35.0.0. Confirm overrides and compatibility before work. Check df -h . /tmp, javac -version, sdkmanager and gradle availability. Prefer an existing compatible read-only JDK/SDK installation; otherwise create a unique private directory with mktemp -d /tmp/android-build.XXXXXX and keep all downloaded/extracted tools, caches and build copies there. Never write /etc, system truststores or unrelated workspace state.

- If javac is missing, obtain an approved JDK 17 archive from its official distribution, verify publisher checksum and extract under the private /tmp root. The plan's openjdk-17-jdk-headless package-install option (sudo apt-get) requires separate explicit host authorization and is not part of the isolated workflow; do not invoke sudo or system installation by default.
- If the Java truststore is missing/empty, use readable host CA bundle (/etc/ssl/certs/ca-certificates.crt) to construct a private /tmp/cacerts.jks equivalent under the unique build root. Split PEM certificates and import each with a unique alias using keytool -importcert -noprompt; verify entries and successful TLS. Use JAVA_TOOL_OPTIONS with -Djavax.net.ssl.trustStore=<private-path> and -Djavax.net.ssl.trustStorePassword=changeit (local public-CA store only). Do not disable TLS or edit /etc/ssl/certs/java/cacerts.
- Download pinned Android command-line tools for actual host OS/architecture and Gradle 8.9 from official HTTPS distribution endpoints; use required host User-Agent if needed and verify published checksums before extracting. Ensure sdkmanager resolves from android-sdk/cmdline-tools/latest/bin and gradle from gradle-8.9/bin; reject unsafe archive paths.
- Set JAVA_HOME, ANDROID_HOME, ANDROID_SDK_ROOT (same SDK path), GRADLE_USER_HOME, HOME and temporary/build directories inside the private scope as applicable. Preserve only needed environment, never copy credentials to outputs. Accept SDK licenses only when authorized (yes | sdkmanager --licenses on the scoped SDK); install "platforms;android-35" and "build-tools;35.0.0". Confirm installed versions. Clean only the private directory after preserving verified deliverables.
- For Compose with Kotlin 2.0.21 use compatible Kotlin Compose compiler plugin and pinned dependencies; for Canvas/XML avoid unnecessary Compose dependencies. Use repositories google(), mavenCentral() and pluginManagement as applicable. For XML/View projects use compatible pinned androidx.appcompat:appcompat:1.7.0 and androidx.core:core-ktx:1.15.0 where needed; use testImplementation("junit:junit:4.13.2") and android { testOptions { unitTests.isReturnDefaultValues = true } } for local JVM tests that need Android stubs. Prefer pure companion/domain tests and explicit fakes; stub defaults do not verify platform behavior. Record justified compatibility overrides.

### Offline / restricted fallback

When network, JDK, SDK/license or shell access prevents compilation, stop repeated futile retries. State exact blocker; produce static-audited Android Studio source ZIP with generated CI workflow at .github/workflows/build-apk.yml, labeled SOURCE-ONLY (APK BUILD UNEXECUTED). Do not invent APK, score or working CI run. An explicitly requested source-only project may be accepted against source criteria but cannot pass the binary domain gate without actual binary evidence.

## 2. Automated verification

1. Static pre-audit: parse every project XML file using Python xml.etree.ElementTree; check manifest and launcher activity, referenced R.id.*, @string/*, @drawable/*, @style/* and other resources against declarations, including qualified variants, generated/library/platform resources and namespace. Check resource types, min/target SDK, permissions, lifecycle, locked features and missing assets. Do not mistake android.R or dependency resources for missing local files.
2. Clean build: stage a copy at the private root/<app-slug>-build (unique, never overwrite unrelated paths); run the verified Gradle 8.9 binary: gradle testDebugUnitTest assembleDebug --no-daemon --stacktrace. Use bounded fixes; mirror every correction to canonical source and rebuild the exact source packaged. Resolve actual module/variant APK output; verify success exit and BUILD SUCCESSFUL. Require zero Kotlin compiler warnings in a fresh compilation (no blanket suppression), and inspect current-run app/build/test-results/testDebugUnitTest/TEST-*.xml or actual variant equivalents: nonempty executed tests, zero failures/errors, explain skips and reject missing/stale reports. Record counts, commands, exit codes and log evidence. Record source tree manifest/digest and APK SHA-256; no stale APK reuse. If wrapper available use ./gradlew with pinned distributionSha256Sum and verified wrapper JAR; include gradlew, gradlew.bat, gradle-wrapper.jar and gradle-wrapper.properties in source ZIP. If wrapper cannot be safely generated, disclose missing wrapper and provide verified direct-Gradle instructions/CI fallback; do not fabricate binary JAR.
3. Binary proof: run $ANDROID_HOME/build-tools/35.0.0/apksigner verify --verbose <apk> and require successful exit, Verifies and Verified using v2 scheme (APK Signature Scheme v2): true (additional newer schemes allowed). Confirm aapt2 version/path matches the selected SDK build-tools (AGP may use a different internal binary; record both when relevant). Run $ANDROID_HOME/build-tools/35.0.0/aapt2 dump badging <apk>; check successful exit, package name, sdkVersion, targetSdkVersion, application-label and launchable-activity against Intent Check. Confirm final file hash after packaging.
4. Exercise requested core features, lifecycle pause/resume, orientation and relevant permissions on an emulator/device when available; capture actual evidence. Static inspection and binary checks do not prove interactive behavior. Missing essential runtime evidence blocks full PASS; label unexecuted checks explicitly.
5. Generate CI workflow with JDK 17, verified Gradle wrapper or pinned verified Gradle 8.9, SDK platform/build-tools, authorized licenses, testDebugUnitTest assembleDebug, current JUnit XML, zero Kotlin warnings, apksigner and aapt2 verification, and upload debug APK artifact only after checks succeed. Use read-only permissions, pinned trusted actions and no secrets/signing keys. README explains exact build commands, assumptions and verification limits. Do not claim CI executed unless observed.

## 3. 95/100 domain gate

PASS requires >= 95/100, zero critical defects and zero unverified essential requirements. No rounding, averaging against coordinator gates, or score for unexecuted checks.

| Dimension | Max points | Evidence |
|---|---:|---|
| Compilation, signing and binary proof | 35 | Actual BUILD SUCCESSFUL, passing JVM tests and zero Kotlin warnings, apksigner verify, aapt2 dump badging and exact APK digest |
| Functional completeness | 25 | Locked features/screens/interactions and actual evidence |
| Kotlin architecture, responsiveness and lifecycle safety | 20 | Modular code, pause/resume/destroy cleanup, no avoidable onDraw allocations |
| Resources, adaptive icon, orientation/cutout, README/CI parity | 20 | Resolved resources, correct theme and launcher, reproducible documented build |

Critical defects include uncompiled requested APK, failed/missing essential JVM tests, invalid signature, broken launcher, missing requested core feature, unsafe permissions/secret exposure or mismatched candidate. Independent auditor never edits production code; if unavailable disclose SELF-REVIEW and preserve any coordinator independence requirements.

## 4. Packaging

Wrap the verified <app-slug>.apk inside <app-slug>-apk.zip using ZIP_STORED if raw APK delivery is unsupported. Package complete Android Studio source as <app-slug>-android.zip using ZIP_DEFLATED; include wrapper, workflow, README and required assets; exclude .gradle/, build/, SDK/cache, local.properties, signing keystores, secrets and unrelated files. Validate ZIP members and require Python zipfile.ZipFile.testzip() returns None (or equivalent CRC/integrity proof), compare enclosed APK SHA-256 and source manifest against audited candidate. Follow confirmed deliverable selection; source fallback may be offered even if APK-only request cannot be fulfilled, clearly labeled incomplete. Give sideload instructions: unzip, tap APK, temporarily allow Install unknown apps for the trusted file installer, install, then disable permission. Debug APK is for development/testing, not release distribution; never request disabling device security protections globally.

For explicitly authorized multi-pass campaigns, retain the five most recent verified releases per app in the designated campaign output scope (APK/source pair, manifest and checksums as applicable). Verify the newest artifacts before pruning; preserve current release, user-pinned artifacts, unrelated files and rollback candidates required by the coordinator. If deletion is not authorized or host storage cannot be safely enumerated, report retention recommendations without deleting. Never count failed or partial builds as verified releases.

## 5. Coordinator composition

Use one outer delegate, max, ultra, ultra-max, super-ultra-mega-max or fast coordinator; assign nonoverlapping ownership on board.md where required (Fast uses its own disk-first contract without board.md):

- Build/resource engineer: Gradle, manifest, themes, layouts, vector icons, CI.
- Core/data engineer: models, engine, persistence (SharedPreferences/Room), procedural audio/business logic.
- UI/input engineer: Compose/custom GameView, touch/gestures, HUD, MainActivity and lifecycle.
- Toolchain/APK packager (optional or assembler-owned): isolated SDK/Gradle, testDebugUnitTest assembleDebug, apksigner/aapt2.
- Reserved independent auditors: verify exact final candidate and real build/verification evidence; never build or modify production source.

Keep Android 95/100 alongside Delegate 9/10 Strict Final Audit and applicable Max/Ultra/Ultra-Max/Super-Ultra-Mega-Max Goal Audit gates (adaptive Delegate passes retain their own gate). Respect cumulative caps, read-only/deferred external-write restrictions, and no nested dispatch. Fast skips multi-cycle rework but still requires actual build, signature, badging and Android 95/100 evidence for a verified APK; otherwise UNAUDITED / INCOMPLETE. Preserve stricter coordinator precedence. Reuse confirmed Intent Check during cold-start Ultra follow-up or Fast; do not repeat questions. With review/debug, honor read-only/source authority and reproduction-first constraints.

## 6. Known gotchas

- Empty Java truststore: private CA store only; never edit /etc.
- Disk quotas: SDK and Gradle caches outside deliverable workspace, private /tmp root.
- Kotlin Float * Long returns Float; use deliberate conversion and bounds checks for Thread.sleep or coerceAtLeast(Long), preferably lifecycle-aware timing rather than blocking UI thread.
- APK delivery: ZIP_STORED prevents double compression; source ZIP_DEFLATED saves space; verify archive contents and explain sideloading.
- aapt2 output: avoid piping badging into head/grep -m1 under pipefail; early consumer exit can cause SIGPIPE (exit 141). Capture full stdout/stderr and exit status, then parse saved output; distinguish truncation from real aapt2 failure, never ignore arbitrary exit 141.
- IEEE-754 conversion: Float/Double to Int/Long truncates toward zero and can saturate or map NaN to zero. Check isFinite(), bounds and intended rounding before conversion; test boundary and negative cases rather than expecting decimal equality.
- Kotlin strings/regex: escape backslashes and dollar interpolation in regular strings; raw triple-quoted strings still interpolate dollars (use deliberate literal-dollar syntax). Test exact regex matches and edge cases; use Regex.escape for literal user input and avoid fragile source-generating interpolation.

## 7. User-directed refinements

Accept genuine user directions during an active task or a supported coordinator continuation window. Reuse confirmed Intent Check, record the redacted revision and affected decisions, and clarify only material unresolved changes. Preserve completed unaffected source, tools and evidence. If UI, orientation, persistence, dependencies, SDK, app identity, permissions, signing or deliverable changes, review affected resource/manifest/lifecycle checks and rebuild/reverify the exact final source and APK as applicable. Do not label a stale APK verified. Scope expansion, sensitive permissions, release signing, new external targets or increased resources require applicable fresh approval; no implicit system changes or weakened gates. In Ultra Phase 2 defer preference-driven feature changes to a separate authorized task; in Ultra-Max and Super-Ultra-Mega-Max use the coordinator's trusted steering ledger and frozen scope, not a new schedule. When the host cannot deliver a direction to a running/scheduled task, disclose this and supply a manual handoff rather than claiming live steering.
