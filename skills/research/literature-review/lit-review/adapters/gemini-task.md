# Lit Review: gemini-task adapter

Use exposed Gemini Task workspace tools (execute_bash, view_file, write_to_file, google:show_file and search where applicable).

Retrieve and verify literature/DOIs using exposed search/retrieval tools; execute `scripts/check_citation_table.py` to reconcile screening counts.

If live retrieval is unavailable, synthesize supplied sources only or return a SEARCH-UNEXECUTED protocol and empty matrix; never fabricate citations.
