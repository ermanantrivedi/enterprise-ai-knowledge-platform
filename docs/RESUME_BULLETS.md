# Resume Bullets

Use only the version that fits the role. Do not claim production enterprise scale. The corpus was synthetic and the model ran locally.

## AI Product Manager version

- Built a domain-agnostic enterprise AI knowledge platform with configurable taxonomy, role-based access, cited RAG answers, and refusal, covering HR, IT security, procurement, support, operations, and compliance documents.
- Defined and measured quality with a 50-question evaluation set across answerable, permission, and unanswerable cases; final local-model run reached 100% retrieval, citation, keyword, and refusal accuracy with 0 permission leaks on the synthetic corpus.
- Compared Llama 3.2 1B and 3B on identical questions for quality, latency, tokens, and cost; selected 3B because the faster 1B model refused correctly far less often.
- Wrote PRD, architecture, roadmap, regulated-industry risks, and deployment runbook, with a vendor-agnostic provider interface for local, Claude, or OpenAI models.

## Forward Deployment Engineer version

- Built an end-to-end enterprise RAG prototype: metadata validation, chunking, embeddings, DuckDB storage, permission-filtered retrieval, local LLM answers, citations, refusal, evaluation, and Streamlit dashboard.
- Filtered restricted chunks by role in SQL before ranking; employee and guest roles could not retrieve restricted documents, with 0 permission leaks in evaluation.
- Diagnosed citation failures across four measured runs and raised citation accuracy from 61.1% to 100% by fixing prompt design, moving citation assignment into the system, and matching citations to evidence.
- Prepared customer discovery questions, deployment steps, failure handling, and a five-minute demo script for regulated enterprise onboarding.

## AI Engineer / Data version

- Implemented Python ingestion and indexing pipeline with taxonomy validation, 300-character chunking with overlap, all-MiniLM-L6-v2 embeddings, and DuckDB vector storage.
- Implemented exact cosine retrieval over permission-filtered chunks and a vendor-agnostic Ollama provider interface with latency and token tracking.
- Built a 50-question evaluation harness measuring retrieval, citation, keyword, refusal, permission leaks, median and p95 latency, tokens, and cost across two local models.
- Final 3B run: 1.9s median latency, 2.76s p95, 297 average tokens, $0 local cost.

## One-line project summary

Enterprise AI Knowledge and RAG Evaluation Platform: domain-agnostic, permission-filtered RAG with cited answers, refusal, 50-question evaluation, model comparison, and dashboard, built locally at $0 cost on synthetic enterprise documents.
