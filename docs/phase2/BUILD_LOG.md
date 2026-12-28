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
