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
