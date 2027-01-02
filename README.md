# Enterprise AI Knowledge and RAG Evaluation Platform

A domain-agnostic enterprise knowledge platform that answers questions from company documents with permission-filtered retrieval, cited answers, and refusal when the documents a user can access do not support an answer.

Built locally at $0 cost with synthetic documents. No real company data. This is a working prototype that demonstrates platform design, retrieval, governance, and evaluation. It is not a production enterprise deployment.

## What it does

- Ingests documents with metadata: department, category, owner, effective date, access level, and version. Metadata is validated against a configurable taxonomy in `config/taxonomy.json`.
- Chunks documents and embeds them with `all-MiniLM-L6-v2` (384 dimensions), stored in DuckDB.
- Filters by role access level in SQL before ranking, so restricted chunks never enter the candidate set for unauthorized roles.
- Answers with a local LLM through a provider interface, cites the evidence chunk, and refuses when evidence is weak or absent.
- Measures quality with a 50-question evaluation set: retrieval, citation, keyword accuracy, refusal accuracy, permission leaks, latency, and tokens.
- Shows search, answers, sources, and evaluation results in a Streamlit dashboard.

Sample corpus: 12 synthetic documents across Human Resources, IT Security, Procurement, Customer Support, Operations, and Compliance. Access levels: public 2, internal 7, restricted 3. Roles: guest, employee, admin.

## Architecture

```mermaid
flowchart LR
    A[Documents + metadata] --> B[Ingestion and validation]
    B --> C[Chunking and embeddings]
    C --> D[(DuckDB)]
    E[User role + question] --> F[Permission filter in SQL]
    F --> G[Exact cosine retrieval]
    D --> G
    G --> H[LLM provider interface]
    H --> I[Cited answer or refusal]
    G --> J[50-question evaluation]
    I --> J
```

## Stack

- Python, DuckDB, sentence-transformers, Streamlit
- Ollama with Llama 3.2 3B as the default local model
- Llama 3.2 1B evaluated on the same questions for comparison

## Model choice and vendor lock-in

The default model runs locally for privacy and $0 cost. It is not equivalent to frontier models from Anthropic or OpenAI, and this project does not claim that it is.

The LLM sits behind one provider interface (`src/llm_provider.py`). Retrieval, permissions, citations, evaluation, and the dashboard do not change when the model changes. A Claude or OpenAI adapter would implement the same `generate(prompt)` interface using a customer API key and cost. Paid adapters were not tested because this project had a strict $0 rule.

Model selection should be measured, not assumed. The same evaluation harness that compared Llama 3.2 1B and 3B can compare local, Claude, and OpenAI options on quality, latency, token cost, and data policy.

## Evaluation results

50 questions: 36 answerable, 7 permission, 7 unanswerable. Final run, Llama 3.2 3B:

| Metric | Result |
|---|---|
| Retrieval accuracy | 100% |
| Citation accuracy | 100% |
| Keyword accuracy | 100% |
| Refusal accuracy | 100% |
| Permission leaks | 0 |
| Median latency | 1.9s |
| p95 latency | 2.76s |
| Average tokens | 297 |
| Cost | $0 |

These numbers are for 50 questions on 12 synthetic documents. They are not a claim of general accuracy. The useful result is the iteration behind them: citation accuracy moved from 61.1% to 86.1% to 97.2% to 100% across four measured runs. See `docs/BUILD_LOG.md`.

The 1B model was about twice as fast but refused correctly far less often, so the 3B model is the default. Full results for both models are in `eval/results.json`.

## Design decisions

- Permission filtering happens before ranking, not after generation.
- Citations are assigned by the system from retrieved evidence using answer-to-chunk overlap. LLM-generated citation IDs were measured and found unreliable, so the system does not trust them.
- Refusal uses two layers: a similarity threshold and a grounded-answer instruction. Score alone was not reliable because a wrong but related chunk scored close to correct chunks.
- Exact cosine search is used instead of an approximate index. At this corpus size exact search is correct and fast. At larger scale, the next step is an ANN index or pgvector, measured against exact-search recall.
- The taxonomy is configuration, not code. A new customer brings documents, departments, and access rules; the platform core stays the same.

## Run it

Requirements: Python 3.11+, Ollama.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
ollama pull llama3.2:3b
ollama pull llama3.2:1b
python src/ingest.py
python src/index.py
python src/answer.py --demo
python src/evaluate.py
streamlit run src/app.py
```

## Repository

- `config/taxonomy.json` - departments, access levels, roles
- `data/sample_docs/` - 12 synthetic enterprise documents
- `src/ingest.py` - metadata validation and ingestion
- `src/index.py` - chunking and embeddings
- `src/retrieve.py` - permission-filtered retrieval
- `src/llm_provider.py` - vendor-agnostic LLM interface
- `src/answer.py` - cited answers and refusal
- `src/evaluate.py` - 50-question evaluation for both models
- `src/app.py` - Streamlit dashboard
- `eval/` - questions and results, including earlier runs
- `docs/` - PRD, architecture, roadmap and risks, FDE deployment runbook, build log

## Limits

- Synthetic documents only. No real customer data was used.
- Small corpus. Retrieval and latency results will change at enterprise scale.
- Local small model. Answer quality will differ with frontier models.
- No login system. Roles demonstrate access filtering, not authentication.
- Local demo only. No public hosting, because the model runs on the developer machine.

## Phase 2: Secure Enterprise Knowledge and Safe Action
Messy versioned corpus, Qdrant hybrid retrieval, FastAPI/Docker, signed-token roles, MCP tools, LangGraph human approval, Presidio policy gateway, DuckDB observability, GitHub Actions eval/security gate, and pinned Trivy scan.
Evidence: hard eval 19/20, 0 permission leaks, attack tests 8/8, warm load test 50/50 with p95 470ms.
Honest limit: synthetic corpus, local Llama models, simulated ticket store, manifest-labeled conflict groups, no real SSO/ACL sync yet.
Docs: docs/phase2/DEMO_SCRIPT.md, SHADOW_ROLLOUT.md, THREAT_MODEL.md, OBSERVABILITY_REPORT.md.

### Run the Phase 2 demo UI
Start Qdrant and Ollama, then run:
`PYTHONPATH=src PHASE2_AUTH_SECRET="local-dev-only-change-me" streamlit run src/phase2_app.py --server.address 127.0.0.1 --server.port 8502`
Open `http://127.0.0.1:8502`. The UI shows cited answers, conflicts, refusals, blocked injection, and manager approval before ticket creation.
