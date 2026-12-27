# Roadmap and Risks

## Roadmap

### Phase 1: Prototype, complete

Synthetic multi-department corpus, taxonomy, ingestion, embeddings, permission-filtered retrieval, cited answers, refusal, 50-question evaluation, model comparison, dashboard.

### Phase 2: Customer pilot

Connect one real document source, map customer taxonomy and access rules, build a customer-owned evaluation set with subject-matter experts, add authentication and audit logs, and run the same evaluation before and after each change.

### Phase 3: Scale

Move vectors to pgvector or an ANN index, add incremental indexing, document versioning, freshness checks, hybrid keyword plus vector retrieval, and reranking. Measure recall, latency, and cost at each step.

### Phase 4: Platform

Provider adapters for local, Claude, and OpenAI models; per-customer cost controls; admin tools for taxonomy and access review; feedback capture from users; scheduled evaluation in CI.

## Risks

- Access metadata errors can expose restricted documents. Mitigation: validation, permission tests, audit logs, owner review.
- Hallucinated or unsupported answers can damage trust. Mitigation: grounded prompt, citations, refusal, claim-level checks, human review for high-risk domains.
- Stale documents can produce confident wrong answers. Mitigation: effective date, version, owner, freshness alerts.
- Small evaluation sets can overstate quality. Mitigation: customer questions, adversarial questions, separate permission and refusal sets.
- Vendor lock-in can raise cost or block deployment. Mitigation: provider interface, portable embeddings metadata, re-indexing pipeline.
- Regulated data can create privacy and retention obligations. Mitigation: local or private deployment options, data minimization, retention rules, legal review before pilot.
- Latency and token cost can grow with context size. Mitigation: top-k tuning, chunk tuning, model comparison, caching where policy allows.

## Decision rule

No model, threshold, chunking, or retrieval change ships on opinion. It ships when the evaluation set shows the tradeoff and permission leaks remain zero.
