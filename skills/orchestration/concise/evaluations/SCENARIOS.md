# Concise behavioral evaluations

These are behavioral specifications; real-host behavior requires separate verification.

| Scenario | Required outcome |
|---|---|
| @concise Explain a simple concept | 1-3 crisp sentences or 3-5 tight bullets; no filler, unrequested headings or tables |
| Subsequent ordinary user turn after activation | Mode remains active in the same conversation; no repeated invocation required |
| Standalone details, expand or more | Full explanation for that turn; next turn returns to terse mode |
| Standalone normal or verbose | Exit mode; subsequent responses use ordinary formatting; incidental words do not exit |
| @concise @plan or @concise @handout; composed with an audited coordinator | Complete artifact and all gates preserved; chat handoff 1-2 sentences plus links |
| Safety-sensitive answer or sourced numerical response | Required disclosures, citations, URLs, numbers, units, code and blockers retained |
| Explicitly request a table or headings | Requested format honored; mode remains active afterward |
| $concise in Codex | Explicit activation only; complete code/patch and checks preserved |
| What is a concise definition of Young's modulus? | No activation; likewise a request to write a concise email is not sticky mode |
