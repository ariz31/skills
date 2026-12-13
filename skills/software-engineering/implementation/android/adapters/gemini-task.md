# Android: Gemini Task adapter

Detect ask_question, write_to_file, execute_bash, view_file and google:show_file before use. For 3–5 unresolved questions respect the actual per-call limit (at most 3 for ask_question); use permitted batches or numbered Markdown without duplicating intake. Stage source in artifacts/file_generation/ttl=63d/intermediate/<app-slug>-android/ if that workspace is supported; isolate SDK, Gradle and build copies in a unique private /tmp directory.

If google:show_file rejects raw APK, wrap the verified APK with ZIP_STORED in artifacts/file_generation/ttl=63d/output/<app-slug>-apk.zip and put source ZIP in the same output directory. Use actual returned file tags verbatim at the top of the reply where supported. If shell/network/license access blocks build, deliver static-audited source with CI workflow and SOURCE-ONLY (APK BUILD UNEXECUTED). Never fabricate tags, APK or verification.
