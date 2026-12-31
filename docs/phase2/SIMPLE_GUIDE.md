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

## Milestone 4: Harder eval and reranker decision
- What: Manan wrote 20 harder questions: paraphrase, version, near-duplicate, conflict, restricted/no-answer, and exact cases.
- Result: Dense Recall@5 1.000, MRR 0.943, Top1 0.929. Hybrid Recall@5 1.000, MRR 0.929, Top1 0.857. BM25 Recall@5 0.929 and conflict-pair recall 0.333. Hybrid plus reranker Recall@5 0.929, MRR 0.871, and slower.
- Decision: Reranker removed from default runtime and kept only for evaluation. Hybrid stays default because it combines exact terms with meaning and found both conflict documents.
- Evidence fix: Lexical coverage wrongly refused paraphrases. Evidence now uses hybrid citations, dense-score threshold 0.20, explicit restricted-request rule, and acronym checks with synonyms such as WFH = remote.
- Honest limit: Answerable dense scores overlapped refusal scores, so no single threshold is enough. One false conflict remains on ambiguous expense-refund wording.
- Interview line: I removed the reranker when harder held-out questions showed lower recall and higher latency; keeping it would have been tool collection, not engineering.

## Milestone 4: Harder eval and reranker decision
- What: Manan wrote 20 harder questions: paraphrase, version, near-duplicate, conflict, restricted/no-answer, and exact cases.
- Result: Dense Recall@5 1.000, MRR 0.943, Top1 0.929. Hybrid Recall@5 1.000, MRR 0.929, Top1 0.857. BM25 Recall@5 0.929 and conflict-pair recall 0.333. Hybrid plus reranker Recall@5 0.929, MRR 0.871, and slower.
- Decision: Reranker removed from default runtime and kept only for evaluation. Hybrid stays default because it combines exact terms with meaning and found both conflict documents.
- Evidence fix: Lexical coverage wrongly refused paraphrases. Evidence now uses hybrid citations, dense-score threshold 0.20, explicit restricted-request rule, and acronym checks with synonyms such as WFH = remote.
- Honest limit: Answerable dense scores overlapped refusal scores, so no single threshold is enough. One false conflict remains on ambiguous expense-refund wording.
- Interview line: I removed the reranker when harder held-out questions showed lower recall and higher latency; keeping it would have been tool collection, not engineering.

## Milestone 5: MCP tools, LangGraph approval, cited answer
- MCP is a standard tool interface for agents. Three tools are exposed: search_knowledge, check_policy_version, and draft_ticket.
- Security is inside each tool. Tools accept a signed token, never a caller-declared role. Restricted documents and restricted citations are blocked inside the tool.
- draft_ticket creates only a pending-approval draft. It does not execute a write.
- LangGraph controls workflow state: search, draft, pause for human approval, then execute or stop.
- SQLite checkpointer saves the paused approval run. Approver must be manager/admin and different from requester.
- Execution uses an idempotency key, so retrying the same approved draft does not create duplicate tickets.
- Conflict and refusal stop before drafting. Active conflict shows both rules; refusal returns no citations.
- Model router: simple questions use local Llama 3.2 1B, high-risk/complex questions use 3B, citation failure escalates, extractive fallback is last resort.
- Structured JSON output restricts citation IDs to permitted evidence, then the system verifies citations again.
- Interview line: "The agent can draft actions, but deterministic policy, tool-level permissions, human approval, idempotency, and audit control execution."

## Milestone 6 — Security and policy gateway
- Presidio finds and redacts PII before model, draft, or log use.
- Custom recognizers catch API secrets and SSN format that built-in detection missed.
- Prompt injection and secrets are blocked; ordinary PII is redacted and allowed.
- Policy checks run inside MCP search/draft, answer generation, and FastAPI search/evidence.
- Expected MCP permission failures return clean ToolError, not traceback noise.
- Threat model maps each attack to control and test evidence.
- Interview line: "Permissions decide what evidence can be seen; the policy gateway decides what text is safe to process."

## Milestone 7: CI, observability, Trivy
- GitHub Actions runs policy, attack, tool, MCP, agent, API, evidence, and hard-eval tests on every push.
- CI gate requires evidence at least 19/20 and 0 permission leaks.
- Structured audit JSONL stores outcomes and detail hashes, not raw query text.
- DuckDB report analyzed 120 audit events and retrieval metrics.
- Langfuse is optional later because it needs about 16GiB Docker memory versus about 7.7GiB available.
- Trivy scans the Docker image for fixable HIGH/CRITICAL findings; action and scanner version are pinned.
- Interview line: CI proves behavior, DuckDB proves outcomes, and Trivy checks known image vulnerabilities.

## Milestone 8: Load, rollout, final proof
Load test found shared FastEmbed client was not thread-safe. Lock fixed it: 50/50, warm p95 342ms. Tradeoff: retrieval queries serialize.
Shadow rollout starts read-only, compares against old process, stops on any permission leak.
Interview line: I tested concurrency, found a real failure, fixed it, and measured again.
