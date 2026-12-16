> Only explicit verification requests use the SHA-256, CRC, revision rechecks and reporting below.
> Default exports return only the ZIP link on success and disclose partial results with missing PR IDs.

# PR diff handoff contract

## Inventory

Use the user-authorized repository and scope. Search open PRs (including drafts) by repository; use a paginated list where available, or subdivide capped searches by nonoverlapping creation-time windows and reconcile overlaps/duplicates. Explicit historical scope may require many windows. A capped or unpageable result is not exhaustive. Record the snapshot time, exact PR numbers and observed revisions outside the deliverable; re-list and compare head/base SHAs if available. Never infer that missing numbers are missing PRs. A zero-result exhaustive query is valid; report zero, rather than inventing diffs.

## Raw transfer

Request raw unified diff format from the available authenticated connector for each PR. Keep the entire returned string and do not normalize whitespace or newline characters. GitHub text diffs may contain binary-file notices; preserve them verbatim and disclose that binary contents are not included by the source. If a response is visibly truncated, paginated, over the tool limit or otherwise incomplete, retrieve via an authorized full raw response or mark missing. An empty diff is valid only when independently confirmed by PR metadata/source.

Compute UTF-8 byte length and SHA-256 over original connector-returned text when possible before crossing into the file runtime. Transfer machine-readable records as a file, not via chat rendering. If the host has no native bridge, and the user authorizes private staging in their connected storage, use a reversible ASCII JSON representation (escape all non-ASCII code points and controls), split at safe boundaries if necessary, export bytes and check source hashes after decoding. Clean up only the staging object created for this task after verifying the final artifact. No public paste service, no external upload, no tokens, no hidden changes to repository or account settings. If no safe bridge exists, report that limitation.

## Helper input and output

The JSON object has `expected_prs` (list of unique positive integers) and `diffs` (array of records with `number`, `diff` and `sha256` of exact UTF-8 source text). For an independently verified empty diff use `empty_verified: true`. Keep failed IDs out of the records; use explicit partial mode if needed. The helper writes only root-level PR-numbered .diff members; inventory, source hashes and gaps remain outside the ZIP. The helper verifies CRC, exact names, and exact bytes after reopening the artifact. It cannot verify GitHub enumeration or server response completeness; these are runtime gates, not inferred from archive checks.

No upload to Gemini: deliver a local download for the user to attach in Gemini Chat. Do not include a handoff prompt or README inside the archive.
