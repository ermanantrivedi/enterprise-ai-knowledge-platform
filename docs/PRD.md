# Product Requirements Document

## Problem

Enterprise knowledge is spread across departments, document owners, and access levels. Employees waste time searching, and a general chatbot creates two risks: it can surface restricted information to the wrong role, and it can answer without evidence.

## Users

- Guest: sees public documents only.
- Employee: sees public and internal documents.
- Admin: sees public, internal, and restricted documents.
- Knowledge owner: maintains documents, taxonomy, and access levels.
- Platform owner: measures quality, latency, cost, and failure modes before changing models or retrieval settings.

## Goals

1. Answer from permitted documents only.
2. Cite the evidence chunk for every answer.
3. Refuse when permitted evidence does not answer the question.
4. Keep the platform domain-agnostic through configurable taxonomy.
5. Measure model and retrieval changes on the same evaluation set.
6. Avoid vendor lock-in through one LLM provider interface.

## Non-goals

- Real customer data in this prototype.
- Public hosting or production authentication.
- Fine-tuning, multi-agent workflows, or a mobile app.
- Claiming enterprise-scale performance from a 12-document corpus.

## Functional requirements

- Validate document metadata against taxonomy before ingestion.
- Reject duplicate document IDs and invalid departments or access levels.
- Chunk and embed documents; store embedding model name with each chunk.
- Filter chunks by role access before ranking.
- Return answer, citation, sources, scores, latency, and token count.
- Refuse below a similarity threshold or when context does not directly answer.
- Evaluate answerable, permission, and unanswerable questions separately.
- Compare at least two models on identical questions.

## Success metrics

- Retrieval accuracy on answerable questions.
- Citation accuracy against expected document.
- Keyword accuracy as a simple answer-content check.
- Refusal accuracy across all questions.
- Permission leaks, target zero.
- Median and p95 latency, average tokens, cost per answer.

## Acceptance result

Final 50-question run with Llama 3.2 3B: retrieval 100%, citation 100%, keyword 100%, refusal 100%, permission leaks 0, median latency 1.9s, p95 2.76s, average 297 tokens, $0. Synthetic small corpus; not a general accuracy claim.
