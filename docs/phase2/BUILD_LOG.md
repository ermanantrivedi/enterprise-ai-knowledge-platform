# Phase 2 Build Log

## 2026-12-28 Step 1 preflight
- Docker 29.9.2 and Compose v5.6.1 running.
- Docker allocation: 8 CPUs, about 7.7 GiB memory.
- Disk free: 614 GiB.
- Phase 1 repo clean on main through github-personal.
- Issue: Ollama server 0.40.26, client 0.31.1.
- Decision: fix Ollama version mismatch before model-routing work.
- Decision: Langfuse locked for tracing, observability profile only.
- Fallback: MLflow if Langfuse is too heavy locally.

## 2026-12-28: Milestone 1 complete pending push verification
- Corpus: 30 documents, 5 each for HR, IT Security, Procurement, Customer Support, Operations, and Compliance.
- Formats: Markdown 12, PDF 6, CSV 4, HTML 4, DOCX 4. Total generated size: 27,121 bytes.
- Access: internal 13, confidential 8, restricted 4, public 5.
- Versions: 22 active, 8 superseded, 8 old/new version pairs.
- Messy cases: 10 documents with tables, 8 documents in 4 conflict groups, synthetic personal data, and one clearly fake secret.
- Validation: metadata, allowlisted formats, size, SHA-256 hash, duplicate hash, readable text, prompt-injection patterns, and sensitive patterns.
- Result: 30 accepted to staging, 0 rejected, warnings for SU-105 and CO-104, 3 poisoned candidates quarantined, live index untouched.
- Decision: Superseded documents remain available for history, audit, and rollback, but only active documents enter the live index.
- Decision: Sensitive patterns in confidential/restricted documents create a redaction warning. The same pattern in a public/internal document is an error.

## 2026-12-28: Milestone 2 complete pending push verification
- Chunking: 22 active documents produced 66 chunks. Eight superseded documents were excluded from live indexing.
- Redaction: Email, phone, and fake secret patterns were replaced before indexing. Three redactions total.
- Issue: First parse produced 67 chunks because a wrapped PDF owner line created a spurious Operations chunk.
- Fix: Join wrapped PDF lines before chunking. Final result was 66 chunks with 66 unique IDs.
- Index: Qdrant core Docker profile, 66 points, dense MiniLM 384-dimension vectors, sparse BM25 vectors with IDF, payload indexes for access, department, status, document ID, and conflict group.
- Retrieval eval: 25 questions. All methods reached Recall@5 1.000.
- Dense: MRR 0.953, Top-1 0.920, average 8.8ms, p95 8.9ms.
- BM25: MRR 1.000, Top-1 1.000, average 4.0ms, p95 6.8ms.
- Hybrid RRF: MRR 0.960, Top-1 0.920, average 12.2ms, p95 17.2ms.
- Hybrid plus reranker: MRR 1.000, Top-1 1.000, average 59.7ms, p95 182.7ms.
- Honest finding: BM25 alone was perfect and fastest on this small exact-term corpus. Hybrid plus reranking is kept for paraphrases and messy enterprise language, with measured latency cost.
- Permission result: Employee search had 0 confidential/restricted leaks.
- Evidence tests: 7/7 passed after one fix. Conflict groups C1, C2, C3, and C4 were detected.
- Issue: Employee CISO question first returned answer_ready from related severity evidence that did not mention CISO.
- Fix: Acronyms in the question must appear in permitted evidence. Employee CISO and stock-price questions now refuse correctly.

## 2026-12-29: Milestone 3 complete pending push verification
- API: GET /health, POST /search, POST /evidence with request ID and latency headers.
- Initial API tests: 5/5 passed, 66 indexed points, employee top result HR-102-C1, manager refund conflict C2, employee CISO refusal, bad role 422.
- Docker: API and Qdrant run in core profile. API reaches Qdrant by service name. Non-root app user and healthcheck included.
- Issue: Compose failed with undefined model_cache volume because patch check matched the service reference and skipped the top-level volume declaration.
- Fix: Add top-level model_cache volume and validate Compose config before startup.
- Security issue: First API accepted role from caller, so any caller could claim admin.
- Fix: Signed HS256 token, server-derived role, extra request fields forbidden, localhost port binding.
- Auth tests: 7/7 passed. No token 401, forged token 401, body role attack 422, manager conflict C2, employee CISO refusal.
- Issue: Docker curl first ran while health was starting and returned empty reply.
- Fix: Wait for health before dependent checks.
- Honest limit: Local demo secret and synthetic corpus. Real deployment needs SSO/OIDC, managed secrets, HTTPS, and real ACL sync.

## 2026-12-29: Milestone 4 harder eval
- Questions: 20 written by Manan before retrieval changes; labels checked before running.
- Dense: Recall@5 1.000, MRR 0.943, Top1 0.929, conflict-pair 1.000, avg 8.0ms, p95 13.8ms.
- Hybrid: Recall@5 1.000, MRR 0.929, Top1 0.857, conflict-pair 1.000, avg 8.0ms, p95 9.3ms in first run.
- BM25: Recall@5 0.929, MRR 0.871, Top1 0.857, conflict-pair 0.333, avg 3.1ms.
- Hybrid plus reranker: Recall@5 0.929, MRR 0.871, Top1 0.857, conflict-pair 1.000, avg 39.6ms, p95 50.1ms.
- Decision: Reranker failed the keep rule and was removed from API/evidence default path; sentence-transformers moved to requirements-eval.txt.
- Evidence before fix: 8/20. After hybrid evidence, dense threshold, restricted rule, acronym synonyms: expected 19/20 with Q10 false conflict retained.
- Permission leaks: 0. Original evidence tests 7/7. API auth tests 7/7.

## 2026-12-29: Milestone 4 harder eval
- Questions: 20 written by Manan before retrieval changes; labels checked before running.
- Dense: Recall@5 1.000, MRR 0.943, Top1 0.929, conflict-pair 1.000, avg 8.0ms, p95 13.8ms.
- Hybrid: Recall@5 1.000, MRR 0.929, Top1 0.857, conflict-pair 1.000, avg 8.0ms, p95 9.3ms in first run.
- BM25: Recall@5 0.929, MRR 0.871, Top1 0.857, conflict-pair 0.333, avg 3.1ms.
- Hybrid plus reranker: Recall@5 0.929, MRR 0.871, Top1 0.857, conflict-pair 1.000, avg 39.6ms, p95 50.1ms.
- Decision: Reranker failed the keep rule and was removed from API/evidence default path; sentence-transformers moved to requirements-eval.txt.
- Evidence before fix: 8/20. After hybrid evidence, dense threshold, restricted rule, acronym synonyms: expected 19/20 with Q10 false conflict retained.
- Permission leaks: 0. Original evidence tests 7/7. API auth tests 7/7.

## Milestone 5 evidence
- Tool tests: 7/7. Employee search cited HR-102-C1, CISO refused, restricted IT-104 version forbidden for employee and visible to admin, restricted citation draft forbidden, forged token unauthorized.
- Audit log stores subject, role, tool, outcome, and detail hash; raw query text is not stored.
- MCP SDK pinned mcp>=2,<3; installed 2.4.1. Generic dict outputs produced structured_content=None, fixed with typed Pydantic output models. MCP tests: 4/4.
- LangGraph pinned >=1,<2; installed 1.3.6. SQLite checkpointer package 3.2.0.
- Agent tests: 6/6. Approval paused before execution, employee self-approval denied, manager approval executed once, retry created no duplicate, conflict/refusal created no draft.
- Answer router first run: both 1B and 3B failed citation format, extractive fallback after 6.48s. Fixed with Ollama structured JSON output and citation-ID enum restricted to permitted evidence.
- Corrected answer tests: 6/6. Remote-work answer from llama3.2:1b in 2.30s, 245 prompt tokens, 53 output tokens, $0, no escalation/fallback.
- Refund conflict showed SU-104-C3 and SU-102-C1 with no LLM call. CISO and stock refusals made no LLM call and returned no citations.
- Honest limits: local demo secret, synthetic corpus, simulated ticket store, Ollama client/server version mismatch still present (client 0.31.1, server 0.40.26).

## Milestone 6 evidence
- Presidio analyzer/anonymizer 2.2.366 with spaCy en_core_web_sm.
- First policy run failed: built-in recognizer missed synthetic SSN. Custom US_SSN recognizer fixed it without weakening test.
- Policy tests 5/5: normal allowed; person/email/phone/card/SSN redacted; API secret and prompt injection blocked.
- Attack tests 8/8: poisoned ingestion report, injection search, secret answer with no LLM, PII draft redaction, secret draft, restricted citation, forged token, restricted knowledge refusal.
- FastAPI injection returns 403 locally and in Docker; Docker health 66 indexed points.
- MCP tests 4/4 with 0 tracebacks after ToolError conversion.
- Existing tools/agent/answer tests remained 7/7, 6/6, 6/6.
- Honest limit: pattern-based injection detection is not complete; production needs layered detection, real SSO/ACL sync, and monitored false positives/negatives.

## Milestone 7 evidence
- Step 30 CI gate passed in GitHub after fixing guessed JSON keys to answer_recall_at_5 and conflict_pair_recall_at_5.
- Step 31 DuckDB report: 120 audit events, hard evidence 19/20, permission leaks 0.
- Step 32 pinned Trivy action by SHA and scanner v0.77.0; duplicate job from rerun removed.
- CI success on ac38d54.
- Honest limit: answer/Ollama tests are local only because GitHub runner has no local models.
