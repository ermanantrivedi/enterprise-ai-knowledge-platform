# Phase 2 Observability Report

Structured JSONL audit events are loaded into DuckDB. Raw query text is not stored; only detail hashes are kept.

- Audit events: 120
- Hard evidence: 19/20
- Permission leaks: 0

## Outcomes
- answer_ready: 23
- pending_approval: 21
- refuse: 18
- policy_blocked: 9
- forbidden: 9
- conflict: 7
- unauthorized: 7
- forbidden_citation: 7
- executed: 6
- approved: 6
- ok: 4
- denied: 3

## Tools
- search_knowledge: 42
- draft_ticket: 31
- answer_question: 19
- check_policy_version: 13
- approve_ticket_draft: 9
- execute_ticket: 6

## Retrieval metrics
| Method | Recall@5 | MRR | Top1 | Conflict pair | Avg ms | p95 ms |
|---|---:|---:|---:|---:|---:|---:|
| bm25 | 0.929 | 0.871 | 0.857 | 0.333 | 3.6 | 4.7 |
| dense | 1.000 | 0.943 | 0.929 | 1.000 | 15.1 | 23.5 |
| hybrid | 1.000 | 0.929 | 0.857 | 1.000 | 9.2 | 10.6 |
| hybrid_reranked | 0.929 | 0.871 | 0.857 | 1.000 | 40.3 | 49.9 |

Langfuse is optional later: its official Compose needs about 16GiB Docker memory versus about 7.7GiB available here, so structured logs plus DuckDB is the core choice.
