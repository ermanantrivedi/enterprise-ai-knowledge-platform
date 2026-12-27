# Enterprise AI Knowledge and RAG Evaluation Platform

A domain-agnostic enterprise knowledge platform that answers questions from
company documents with permission-filtered retrieval, cited answers, and
refusal when the documents a user can access do not support an answer.

Built locally at $0 cost with synthetic documents. No real company data.
This is a working prototype that demonstrates platform design, retrieval,
governance, and evaluation. It is not a production enterprise deployment.

## What it does

- Ingests documents with metadata: department, category, owner, effective
  date, access level, and version. Metadata is validated against a
  configurable taxonomy in `config/taxonomy.json`.
- Chunks documents and embeds them with `all-MiniLM-L6-v2` (384 dimensions),
  stored in DuckDB.
- Filters by role access level in SQL before ranking, so restricted chunks
  never enter the candidate set for unauthorized roles.
- Answers with a local LLM through a provider interface, cites the evidence
  chunk, and refuses when evidence is weak or absent.
- Measures quality with a 50-question evaluation set: retrieval, citation,
  keyword accuracy, refusal accuracy, permission leaks, latency, and tokens.
- Shows search, answers, sources, and evaluation results in a Streamlit
  dashboard.

Sample corpus: 12 synthetic documents across Human Resources, IT Security,
Procurement, Customer Support, Operations, and Compliance. Access levels:
public 2, internal 7, restricted 3. Roles: guest, employee, admin.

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
