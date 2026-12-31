# Phase 2 Observability Report

Structured JSONL audit events are loaded into DuckDB. Raw query text is not stored; only detail hashes are kept.

- Audit events: 150
- Hard evidence: 19/20
- Permission leaks: 0

## Outcomes
- answer_ready: 28
- pending_approval: 27
- refuse: 21
- policy_blocked: 12
- forbidden: 11
- unauthorized: 9
- forbidden_citation: 9
- executed: 8
- approved: 8
- conflict: 8
- ok: 5
- denied: 4

## Tools
- search_knowledge: 54
- draft_ticket: 40
- answer_question: 20
- check_policy_version: 16
- approve_ticket_draft: 12
- execute_ticket: 8

## Retrieval metrics
| Method | Recall@5 | MRR | Top1 | Conflict pair | Avg ms | p95 ms |
|---|---:|---:|---:|---:|---:|---:|
| bm25 | 0.929 | 0.871 | 0.857 | 0.333 | 3.5 | 4.5 |
| dense | 1.000 | 0.943 | 0.929 | 1.000 | 7.5 | 8.2 |
| hybrid | 1.000 | 0.917 | 0.857 | 1.000 | 17.5 | 24.8 |
| hybrid_reranked | 0.929 | 0.871 | 0.857 | 1.000 | 44.7 | 69.6 |

Langfuse is optional later: its official Compose needs about 16GiB Docker memory versus about 7.7GiB available here, so structured logs plus DuckDB is the core choice.
