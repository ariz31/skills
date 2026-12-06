# ChatGPT Work

Optimize for multi-step research, file production, browser/connector checks, and artifact verification where workspace permissions allow. Do not assume a native sub-agent API or Gemini-specific tools exist.

## Capability-driven execution

Read the active skill catalog and the selected skill's preferred capabilities and fallback. Apply the canonical instructions and shared invariants; never assume an unavailable tool.

- Ask: use actual supported structured questions or concise Markdown; complete Intent Check first.
- Orchestration: native workers only if exposed; otherwise bounded sequential role passes labeled SELF-REVIEW. No simulated independence. Ultra scheduling and persistence require actual durable tools and explicit authority; otherwise use manual handoff.
- File and code execution: run packaged helpers only with authorized local inputs and actual interpreters; verify outputs and disclose missing optional dependencies. If file generation is unavailable, supply supported source or structured output.
- Evidence retrieval: distinguish retrieved full text, metadata, supplied sources and unverified claims. No fabricated sources, results or retrieval.
- Rendering: inspect the exact artifact in a real browser when possible, otherwise mark STATIC-CHECKED (RUNTIME UNVERIFIED). Do not claim playback, screenshots or visual fidelity from static code.
- Repository and audit workflows: read-only by default, honor user-excluded checks and explicit mutation authority. Never claim reproduction or a regression pass without execution.
- Domain calculations: deterministic computation where available; report missing essential evidence and no certification. Respect separate applicable quality gates.
