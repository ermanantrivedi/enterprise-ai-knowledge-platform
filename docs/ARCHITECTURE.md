# Architecture

## Flow

Documents with frontmatter metadata are validated against `config/taxonomy.json`, stored in DuckDB, chunked, embedded with all-MiniLM-L6-v2, and stored as 384-dimension vectors. A question arrives with a role. SQL filters chunks to that role's access levels before ranking. Exact cosine similarity ranks permitted chunks. The top chunks go to the LLM provider. The system assigns the citation from retrieved evidence and returns a cited answer or a refusal.

## Components

- Ingestion: `src/ingest.py`
- Indexing: `src/index.py`
- Retrieval: `src/retrieve.py`
- LLM provider interface: `src/llm_provider.py`
- Answering and refusal: `src/answer.py`
- Evaluation: `src/evaluate.py`
- Dashboard: `src/app.py`

## Key tradeoffs

### Exact search vs approximate index

Exact cosine search is correct and simple at hundreds or thousands of chunks. DuckDB vector index persistence was treated as experimental during pre-flight research, so the design does not depend on it. At larger scale, move to pgvector or an ANN index and measure recall against exact search, plus latency and index rebuild cost.

### Permission filter before ranking

Filtering after retrieval can leak restricted titles, scores, or counts and wastes ranking slots. Filtering in SQL means unauthorized chunks never become candidates. The cost is that role rules must be correct in configuration and tested with permission questions.

### System-assigned citations

LLM-generated citation IDs were unreliable in evaluation. The system strips model citations and assigns the chunk with strongest answer-to-chunk word overlap. This is auditable, but it is still a heuristic. A production version should add claim-level support checks.

### Local model vs frontier API

Local Llama 3.2 3B gives privacy and $0 cost with lower answer quality than frontier models. The provider interface keeps retrieval, permissions, citations, and evaluation stable when a customer chooses Claude, OpenAI, or a private deployment.

### Chunk size

500 characters produced one chunk per document. 300 characters produced 15 chunks from 12 documents and finer citation precision. Smaller chunks improve precision but can split context; larger chunks preserve context but weaken citation specificity.

## Failure modes

- Wrong but related chunk ranks first.
- Similarity threshold blocks an answerable question or admits an unanswerable one.
- Model answers from context but adds an unsupported detail.
- Taxonomy or access metadata is wrong at ingestion.
- Embedding model change without re-indexing.
- Document version is stale while the answer sounds current.

Each failure mode needs an evaluation question before it needs a prompt change.
