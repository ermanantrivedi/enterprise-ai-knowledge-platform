# Build Log — Enterprise AI Knowledge and RAG Evaluation Platform

Purpose: track everything built, every issue faced, how it was solved, decisions and tradeoffs, and measured results, so Manan can answer interview questions from real evidence. Updated at every milestone. A copy will live in the GitHub repo created 2026-12-27: https://github.com/ermanantrivedi/enterprise-ai-knowledge-platform (first push done) as docs/BUILD_LOG.md.

## How each entry is recorded
- Date / milestone
- What we built or decided
- Issue faced (exact error or risk, if any)
- Root cause
- How we solved it
- Evidence it works (output, test, metric, screenshot)
- Interview story: how to explain it in 30-60 seconds
- Open follow-up

## Entries

### 2026-12-27 — Project selection
- Decision: Build Enterprise AI Knowledge and RAG Evaluation Platform for AI PM + FDE interviews, alongside Manan's 9+ years experience.
- Issue/risk: Job criteria ask for 6-10 years PM in AI stack layers 1-3 and enterprise-scale shipping. A free project cannot create that experience.
- Solution: Honest positioning. Project proves LLMs, embeddings, vector retrieval, RAG, evaluation, knowledge management, regulated-industry and 0-to-1 platform thinking. Never claim enterprise production scale.
- Interview story: "I already had enterprise CRM/automation/analytics experience. I built this to prove the AI platform layer hands-on, with evaluation and governance, not just a chatbot demo."

### 2026-12-27 — Cost and time audit
- Decision: $0 stack only: Python, DuckDB, sentence-transformers, Ollama local LLM, Streamlit local, GitHub Free.
- Issue/risk: Paid APIs/hosting and free-tier limits could create surprise cost or a dead demo.
- Solution: Everything runs locally. No paid API, hosting, dataset, or course in scope. Fallbacks defined for LLM and embeddings.
- Time: Exact time cannot be guaranteed. Budget 26-42 focused hours, planning number about 30.

### 2026-12-27 — Vector search design
- Issue found in pre-flight: DuckDB VSS/HNSW index persistence is experimental; crash recovery can corrupt the index.
- Solution: Store FLOAT[384] embeddings in DuckDB and use exact cosine search. Correct and fast for hundreds/thousands of chunks.
- Evidence: Core logic tested 2026-12-27; permission-filtered retrieval returned public doc and excluded admin doc with identical vector.
- Interview story: "I chose exact search over ANN at this scale for correctness and simplicity, and I can explain when HNSW/pgvector becomes necessary and what recall/latency tradeoff it introduces."

### 2026-12-27 — Step 0 machine check
- Machine: M3 MacBook, 24GB RAM, 1TB storage, 624Gi free, macOS 27.2.1, Python 3.14.6, Git 2.54.0. GitHub: ermanantrivedi.
- Issue: VS Code not installed (only Xcode.app). Python 3.14 is new, package compatibility risk.
- Solution: Install VS Code free from official site in Step 1. Checked sentence-transformers 6.2+ supports Python 3.14 and PyTorch has macOS Apple Silicon 3.14 wheels; M1 install test will verify all packages in a venv before building.

### 2026-12-27 — FDE fit
- Decision: Same project for FDE; no separate project.
- Added inside docs milestone: customer scenario, discovery questions, deployment/onboarding runbook, failure modes, 5-minute demo script. Optional FastAPI endpoint only if time remains.


### 2026-12-27 — Domain and model/vendor decisions
- Domain decision (Manan): Do not repeat healthcare and do not restrict to healthcare/finance. Platform is domain-agnostic; synthetic sample corpus spans enterprise departments with configurable taxonomy, usable in any interview/industry.
- Model question: Everyone asks for Claude/OpenAI; our $0 default is local Llama 3.2 3B via Ollama.
- Honest answer: Llama 3.2 3B is not equivalent to frontier Claude/OpenAI models. Do not claim it is best/equivalent.
- Solution / no vendor lock-in: Provider interface + config. Ollama built/tested free; OpenAI/Claude plug in through same interface with customer key/cost. Retrieval, permissions, evaluation, UI unchanged. Prove model swapping by evaluating 1B vs 3B on same 50 questions (accuracy, citation, latency, cost).
- Interview story: "I designed the platform model-agnostic. Local model for privacy/cost-constrained or regulated deployment; Claude/OpenAI when quality justifies API cost and data policy allows. The evaluation harness decides with numbers, not vendor preference."

## Milestone tracker
- [x] Pre-flight audit (cost, time, risks, fallbacks, definition of done)
- [x] Step 0 machine check
- [x] M1 Setup COMPLETE 2026-12-27: first push succeeded (main -> main via github-personal SSH alias). VS Code installed (Manan reported done 2026-12-27), project folder + venv created/verified 2026-12-27 (Python 3.14.6, .venv path correct), install test PASSED 2026-12-27 (duckdb, streamlit, sentence-transformers, pandas, requests import OK on Python 3.14.6), Ollama + Llama 3.2 3B PASSED 2026-12-27 (LOCAL AI OK), GitHub repo created 2026-12-27: https://github.com/ermanantrivedi/enterprise-ai-knowledge-platform (first push done)
- [ ] M2 Synthetic documents + ingestion + metadata/taxonomy/access
- [ ] M3 Chunking + embeddings + DuckDB permission-filtered retrieval
- [x] M4 RAG answers + citations + refusal COMPLETE 2026-12-27, pushed; llama3.2:1b downloaded for eval comparison
- [x] M5 50-question evaluation + metrics COMPLETE 2026-12-27, committed and pushed (Manan confirmed done) + failure analysis
- [x] M6 Streamlit dashboard COMPLETE 2026-12-27, committed and pushed
- [ ] M7 README, PRD, personas, architecture, roadmap, risks, FDE runbook/demo
- [ ] M8 Resume bullets, interview Q&A, final verification

## Metrics to record when measured (never invent)
- Documents / chunks ingested:
- Retrieval accuracy (top-k):
- Citation accuracy:
- Refusal accuracy:
- Median / p95 latency:
- Tokens per answer / local cost:
- Top failure categories and fixes:

### 2026-12-27 — Issue: GitHub push permission denied (403)
- What happened: first commit succeeded locally (0f067b9, 3 files). Push failed: "Permission to ermanantrivedi/enterprise-ai-knowledge-platform.git denied to manantrivedi-usf."
- Root cause: two GitHub accounts. Repo created under ermanantrivedi; Mac Terminal is authenticated as manantrivedi-usf, which has no write access to that repo.
- Fix in progress: add manantrivedi-usf as collaborator on the repo (or switch Terminal credentials). "remote origin already exists" on retry is harmless.
- Interview story: identity/access mismatch, diagnosed from the error naming both accounts; least-privilege fix instead of sharing passwords.
- Update 2026-12-27: manantrivedi-usf is Manan's Graduate Assistant work account, used daily; it must not be disrupted. Personal account ermanantrivedi is for this project. Fix must be per-repo only, never a global credential switch.
- Fix applied 2026-12-27: separate SSH key id_ed25519_personal_github + Host alias github-personal added to personal account ermanantrivedi; ssh -T git@github-personal authenticated as ermanantrivedi. USF account/config untouched. Push pending remote switch in this repo only.

- Resolution 2026-12-27: push succeeded via github-personal alias; branch main tracks origin/main. M1 complete. Lesson: per-repo identity (SSH alias + local git config) keeps personal/professional accounts separate with zero impact on daily GA work.

### 2026-12-27 — Issue: smart punctuation corrupted pasted files
- What happened: Step 7 files created (taxonomy + HR-001, HR-002, IT-001, IT-002), but Terminal output showed curly quotes in taxonomy.json and em dashes instead of --- frontmatter delimiters.
- Root cause: macOS/chat smart punctuation converted straight quotes and --- during copy-paste.
- Fix: normalize files with perl unicode replacements, then validate JSON with python -m json.tool. Going forward, validate every pasted file (syntax check) before moving on; ingestion parser will also normalize.
- Interview story: data quality at ingestion starts before embeddings; validate and normalize source files, never assume clean input.
- Correction 2026-12-27: screenshot proved files were correct ('---\n', valid JSON). Chat pasted-text rendering converted --- to an em dash and straight quotes to curly. No file corruption. Lesson: verify with screenshot or byte check before "fixing"; Manan prefers screenshots for output.
- 2026-12-27: 12 synthetic documents created (2 per department: HR, IT Security, Procurement, Customer Support, Operations, Compliance; public/internal/restricted mix) + config/taxonomy.json with guest/employee/admin role mapping. Verified by screenshot (count 12).
- 2026-12-27: ingestion verified by screenshot: INGESTED 12 documents, 2 per department, access internal 7 / public 2 / restricted 3. src/ingest.py validates required fields, taxonomy department/access, duplicate doc_id; stores in DuckDB documents table.
- 2026-12-27: first indexing run: embedding dimension 384, 12 chunks from 12 documents at MAX_CHARS=500 (each synthetic doc fits one chunk). HF unauthenticated warning is harmless; no token needed. Decision: reduce MAX_CHARS to 300 for finer citation precision on this corpus; chunk size is a tunable tradeoff (precision vs context), to be stated honestly in docs.
- 2026-12-27: re-indexed at MAX_CHARS=300: 15 chunks from 12 documents, embedding dimension 384.
- 2026-12-27 retrieval demo verified: employee PTO query HR-002-C1 top score 0.7060. Employee incident query returned NO restricted IT-002 (top was CS-002-C1 0.5161); admin same query IT-002-C1 top 0.6324. Permission filtering before ranking works.
- Insight for M4 refusal: wrong-but-related chunk scored 0.5161, close to correct 0.6324-0.7060. Score threshold alone is fragile; refusal needs threshold plus grounded-answer instruction, measured in eval.
- 2026-12-27 RAG demo verified, all 4 correct: employee PTO answer 20/25 days cited HR-002-C1 (5.65s incl. model load, 363+48 tokens); employee incident question refused with no restricted leak (1.48s); admin incident answer 30 minutes to CISO cited IT-002-C1 (2.5s); stock price refused instantly by score threshold (0.07s, 0 tokens). Two-layer refusal works: score gate + grounded prompt.

### 2026-12-27 — Evaluation run 1 (50 questions, 1B vs 3B)
- Retrieval accuracy 100% both models; permission leaks 0 both.
- Llama 3.2 1B: citation 66.7%, keyword 80.6%, refusal 86.0%, median 1.14s, p95 1.78s, avg 272.8 tokens, $0.
- Llama 3.2 3B: citation 61.1%, keyword 94.4%, refusal 96.0%, median 2.55s, p95 3.47s, avg 272.6 tokens, $0.
- Interpretation: 3B is more accurate and refuses correctly more often, about 2.2x slower median. Citation accuracy is the weak point both models. Q28/Q35 refused instantly both models (top score below 0.40 threshold despite expected doc in top 4): threshold too high for some phrasings. 1B answered permission question Q37 (no leak, but should have refused).
- Next: inspect failure answers, fix citation prompting/validation and threshold, rerun. Do not cherry-pick; keep run 1 numbers.
- Citation failure root cause found 2026-12-27: prompt example [HR-002-C1] was copied literally by the model into unrelated answers; validator correctly dropped it when not in sources. Answers themselves were mostly correct. Fix: remove concrete example ID from prompt, instruct exact chunk ID from context only; lower MIN_SCORE 0.40 to 0.30 for Q28/Q35 false refusals; preserve run 1 results; rerun full eval.
- Evaluation run 2 after citation-prompt fix + MIN_SCORE 0.30, Llama 3.2 3B: retrieval 100%, citation 86.1% (was 61.1%), keyword 100% (was 94.4%), refusal 100% (was 96%), leaks 0, median 2.61s, p95 3.75s, avg 297 tokens, $0. Remaining failures Q17 Q23 Q26 Q27 Q32 (citation only). 1B run-2 summary pending extraction from results.json.
- Evaluation run 2, Llama 3.2 1B: retrieval 100%, citation 55.6%, keyword 69.4%, refusal 78.0%, leaks 0, median 1.12s, p95 1.68s, avg 296.9 tokens. Decision: 3B is default; 1B is ~2.3x faster but quality/refusal drop is unacceptable for enterprise trust. Remaining 3B citation failures: correct answer, wrong chunk cited, expected doc was top retrieved source in all 5. Fix direction: system-assigned citation from top evidence instead of trusting LLM citation.
- Evaluation run 3 with system-assigned citations, Llama 3.2 3B: retrieval 100%, citation 97.2% (was 86.1% run2, 61.1% run1), keyword 100%, refusal 100%, leaks 0, median 1.96s, p95 2.91s, avg 297 tokens, $0. Only failure Q28 citation. Citation journey 61.1 -> 86.1 -> 97.2 is a core interview story: measure, find root cause, fix prompt, then move citation trust from LLM to system.
- Run 3 1B: retrieval 100%, citation 75.0%, keyword 72.2%, refusal 80.0%, leaks 0, median 0.99s, p95 1.44s. Q28 analysis: visitor registration answer correct, but top retrieved chunk was PR-001 vendor onboarding (semantic overlap on registration, score 0.3841), correct OP-002 ranked 4th, so top-source citation was wrong. Fix: choose citation by answer-to-chunk word overlap (evidence matching), not rank alone.

## Interview stories to keep (Manan confirmed 2026-12-27)
1. Citation journey 61.1% -> 86.1% -> 97.2%: example ID copied by model; prompt fix; then system-assigned citations; then evidence-overlap matching for Q28.
2. Permission before ranking: employee cannot retrieve restricted incident doc; admin can; 0 leaks in 50-question eval.
3. Model tradeoff: 1B ~2x faster but refusal 78-80% vs 3B 100%; chose trust over latency; same harness can compare Claude/OpenAI/local for a customer.
4. Threshold tradeoff: 0.40 blocked answerable Q28/Q35; 0.30 plus grounded prompt reached 100% refusal on this set.
5. Exact search vs HNSW: avoided experimental DuckDB VSS persistence; exact cosine correct at this scale, ANN/pgvector at larger scale.
6. Two GitHub accounts: separated personal project with SSH host alias without touching Graduate Assistant account.
- Final evaluation run 4, Llama 3.2 3B: retrieval 100%, citation 100%, keyword 100%, refusal 100%, leaks 0, median 1.9s, p95 2.76s, avg 297 tokens, $0, failures []. Honest caveat: 50 questions on 12 synthetic documents; do not claim general 100% accuracy. Value is the measured iteration: citation 61.1 -> 86.1 -> 97.2 -> 100.
- Progress format (Manan request 2026-12-27): show Step X of total (~34 planned) plus milestone progress in every step message.
- Dashboard first load verified by screenshot 2026-12-27: localhost:8501, role/model/question controls, corpus stats, evaluation table visible. Ask test pending.
- Dashboard verified 2026-12-27 by screenshot: employee PTO answer 20/25 days cited HR-002-C1, latency 7.85s first load, 403 tokens, sources table with scores/access, evaluation table visible (1B citation 75, 3B citation 100).
