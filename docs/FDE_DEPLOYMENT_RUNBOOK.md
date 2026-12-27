# Forward Deployment Runbook

## Customer scenario

A regulated enterprise has policy and operations documents across departments. Employees need fast answers, but restricted documents must stay restricted and every answer needs evidence. The customer has not chosen a model vendor and is concerned about data leaving its environment.

## Discovery questions

1. Which document sources matter first, and who owns them?
2. What are the departments, categories, and access levels?
3. Which roles exist, and what must each role never see?
4. What questions should the system answer, refuse, or escalate?
5. What latency and cost limits apply?
6. Can data go to a cloud model, or must inference stay private?
7. How will subject-matter experts judge answer quality?
8. What document freshness and versioning rules apply?

## Deployment steps

1. Inventory sources and owners. Start with one department and a bounded corpus.
2. Map taxonomy and access levels in configuration. Review restricted documents with owners.
3. Ingest and validate metadata. Reject invalid or duplicate documents.
4. Chunk, embed, and index. Record embedding model name for re-indexing.
5. Build evaluation questions with the customer: answerable, permission, unanswerable.
6. Run baseline evaluation. Fix retrieval and permission failures before prompt tuning.
7. Compare model options on the same set: quality, refusal, latency, tokens, cost, data policy.
8. Pilot with a small user group, audit logs, and a feedback path.
9. Expand sources only after permission leaks remain zero and refusal behavior is accepted.

## Failure handling

- Permission leak: stop pilot, fix access mapping, rerun permission set.
- Wrong citation: inspect retrieved chunks, then citation assignment, then chunking.
- False refusal: check threshold and question phrasing before lowering safeguards.
- Unsupported answer: tighten grounding, reduce context noise, add claim checks.
- Slow answers: measure retrieval vs generation time, compare smaller model, tune top-k.

## Five-minute demo script

1. Employee asks PTO question. Show cited answer and source score.
2. Employee asks restricted incident question. Show refusal and no restricted source.
3. Admin asks the same incident question. Show cited 30-minute escalation answer.
4. Show evaluation table: 50 questions, zero leaks, latency and token cost.
5. Explain model tradeoff: 1B faster, weaker refusal; 3B chosen. Same harness can compare Claude, OpenAI, or local for the customer.
6. Close with limits: synthetic corpus, prototype scale, next pilot steps.
