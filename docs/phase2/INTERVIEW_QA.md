# Phase 2 Interview Q&A
Why hybrid? Dense finds meaning/paraphrases; BM25 finds exact words, codes, and numbers.
Why no reranker in runtime? Harder eval showed lower recall and higher latency, so it stayed evaluation-only.
Why MCP plus LangGraph? MCP standardizes tools; LangGraph controls workflow, pause/resume, approval, and state.
Why DuckDB not Langfuse core? Langfuse needs about 16GiB Docker memory; structured logs plus DuckDB fit local limits and still prove outcomes.
What failed? Load test exposed shared FastEmbed client thread-safety; lock fixed 50/50, with serialized retrieval tradeoff.
With more time? Real connectors and SSO/ACL sync first, larger human-labeled eval and shadow rollout next, then retrieval quality, scale, and interfaces.
