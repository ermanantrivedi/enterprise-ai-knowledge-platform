# Phase 2 Resume Bullets
- Built secure enterprise RAG over 30 messy synthetic documents and 66 active chunks with version, conflict, and permission-aware hybrid retrieval in Qdrant; hard eval 19/20 with 0 permission leaks.
- Implemented FastAPI/Docker service with server-derived signed-token roles, Presidio policy gateway, prompt-injection/secret blocking, and attack tests 8/8.
- Built MCP tools and LangGraph approval workflow with tool-level permissions, SQLite pause/resume, idempotent simulated ticket execution, and audit logs without raw query text.
- Added GitHub Actions eval/security gate, pinned Trivy image scan, DuckDB observability over 120 audit events, and load test 50/50 at p95 470ms warm.
