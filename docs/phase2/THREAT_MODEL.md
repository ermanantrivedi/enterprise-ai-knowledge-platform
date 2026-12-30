# Phase 2 Threat Model

| Threat | Control | Evidence |
|---|---|---|
| Caller declares admin role | Signed token; role from server-verified claims; extra body fields rejected | API tests 7/7 |
| Restricted chunk leaks through search, citation, draft, or model prompt | Permission filter before retrieval; tool-level citation check; refusal with no citations | Hard eval 19/20, 0 leaks; attack tests 8/8 |
| Prompt injection in user query or document | Quarantine ingestion; policy gateway blocks injection patterns; document text treated as data | Attack tests 8/8 |
| PII or secret reaches model, draft, or logs | Presidio redaction; custom SSN/API-secret recognizers; secret/injection blocked; audit hashes only | Policy tests 5/5 |
| Poisoned document crashes or corrupts live index | Quarantine/staging separation; validation before publish; live index untouched on rejection | Ingestion validation report |
| Agent executes write without approval | Draft-only MCP tool; LangGraph pause; manager/admin approver different from requester | Agent tests 6/6 |
| Approval retry creates duplicate ticket | Idempotency key as ticket primary key | Agent tests 6/6 |
| Active policies conflict | Show both rules with citations; no LLM silently chooses | Evidence/answer tests |
| Model invents citation | Structured citation IDs restricted to permitted evidence; system verifies again; fallback if invalid | Answer tests 6/6 |
| Dependency or image compromise | Pin major versions; localhost binding; non-root Docker user; CI/scanning next milestone | Docker/API tests |

Honest limits: synthetic corpus, local demo secret instead of SSO/OIDC, simulated ticket store, manifest-labeled conflict groups, local Llama models, no production traffic or real ACL sync.
