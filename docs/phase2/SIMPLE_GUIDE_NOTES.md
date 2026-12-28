# Phase 2 Simple Guide Notes

## Step 1: Preflight
What: Checked Docker, disk, repo, Python, Git, and Ollama.
Why: Find machine problems before building.
Interview line: I verified the local runtime and kept personal and university
GitHub accounts separate before starting Phase 2.

## Step 2: Corpus plan
What: Planned 30 messy documents across 6 departments.
Why: Clean documents do not prove enterprise readiness.
Interview line: I designed the corpus around stale versions, conflicts,
tables, duplicates, and restricted access.

## Milestone 1: Messy corpus and safe ingestion
- What: Built 30 synthetic documents across 6 departments in Markdown, PDF, DOCX, CSV, and HTML.
- Why: Enterprise RAG fails on old versions, conflicts, tables, restricted files, and mixed formats, not only clean text.
- Manifest: The register that records owner, department, access, version, effective date, status, format, path, and hash before search.
- Quarantine: New or suspicious files wait in isolation and never enter the live index directly.
- Staging: Approved files are checked and prepared in a test area before publishing.
- Result: 30 accepted to staging, 22 active, 8 superseded history-only, 0 rejected, 2 redaction warnings, 3 poisoned candidates quarantined.
- Interview line: I upgraded from 12 clean documents to a messy versioned corpus, then added quarantine and staging validation so bad documents cannot break or poison live answers.
