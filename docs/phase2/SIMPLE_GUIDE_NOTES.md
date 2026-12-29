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

## Milestone 2: Hybrid retrieval, reranking, conflicts, and refusal
- What: Parsed 22 active documents into 66 metadata-rich chunks and indexed them in Qdrant.
- Dense search: Finds meaning, even when the question uses different words.
- BM25 search: Finds exact keywords, codes, numbers, and policy terms.
- Hybrid search: Runs dense and BM25 together and combines rankings with RRF.
- Reranker: Reads the question and top candidates together and reorders them. Better ranking, higher latency.
- Permission rule: Employee sees public/internal, manager also sees confidential, admin also sees restricted. Filtering happens inside search.
- Conflict rule: If active documents disagree, return conflict status with citations instead of silently choosing one rule.
- Refusal rule: If permitted evidence does not answer the question, refuse. Related evidence is not enough.
- Interview line: I measured dense, BM25, hybrid, and reranked retrieval instead of assuming hybrid was better, then added conflict and refusal checks so the system does not hide disagreement or answer from weak evidence.

## Milestone 3: FastAPI, Docker, and signed-token role
- What: FastAPI exposes health, search, and evidence endpoints. Docker Compose runs API plus Qdrant in the core profile.
- Why FastAPI: Validates inputs and gives UI, agent, and MCP tools one clean backend contract.
- Why Docker: Packages code and libraries so the service runs the same outside the laptop Python environment.
- Security fix: Role no longer comes from request body. Server derives role from a signed HS256 token.
- Attack tests: No token returns 401, forged token returns 401, employee sending role admin in body returns 422.
- Network rule: API and Qdrant ports bind to 127.0.0.1 for local demo, not the whole network.
- Tradeoff: Reranker pulls PyTorch through sentence-transformers, making the API image heavier. Keep it only if harder eval earns the latency and size.
- Interview line: I containerized the API and Qdrant, then removed caller-declared roles and proved permission bypass attempts fail with signed-token tests.
