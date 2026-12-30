import csv
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from phase2_auth import verify_token
from phase2_evidence import build_evidence
from phase2_policy import inspect_text
from phase2_retrieval import ROLE_ACCESS

MANIFEST = Path(os.getenv("PHASE2_MANIFEST", "data/phase2/manifest.csv"))
CHUNKS = Path(os.getenv("PHASE2_CHUNKS", "data/phase2/staging/chunks.jsonl"))
AUDIT = Path(os.getenv("PHASE2_AUDIT_LOG", "data/phase2/audit/tool_calls.jsonl"))

def _audit(subject, role, tool, outcome, detail=""):
    AUDIT.parent.mkdir(parents=True, exist_ok=True)
    row = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "subject": subject,
        "role": role,
        "tool": tool,
        "outcome": outcome,
        "detail_hash": hashlib.sha256(detail.encode()).hexdigest()[:16] if detail else "",
    }
    with AUDIT.open("a") as f:
        f.write(json.dumps(row) + "\n")

def _user(token, tool):
    try:
        return verify_token(token)
    except ValueError:
        _audit("unknown", "unknown", tool, "unauthorized")
        raise PermissionError("invalid token")

def search_knowledge(token: str, query: str, limit: int = 5) -> dict:
    user = _user(token, "search_knowledge")
    if not 3 <= len(query.strip()) <= 1000:
        raise ValueError("query length must be 3-1000")
    if not 1 <= limit <= 10:
        raise ValueError("limit must be 1-10")
    policy = inspect_text(query)
    if not policy["allowed"]:
        _audit(user["sub"], user["role"], "search_knowledge", "policy_blocked", policy["redacted_text"])
        raise PermissionError("query blocked by policy gateway")
    safe_query = policy["redacted_text"]
    evidence = build_evidence(safe_query, role=user["role"], limit=10)
    _audit(user["sub"], user["role"], "search_knowledge", evidence["status"], safe_query)
    return {
        "subject": user["sub"],
        "role": user["role"],
        "status": evidence["status"],
        "reason": evidence["reason"],
        "conflict_groups": evidence["conflict_groups"],
        "citations": evidence["citations"][:limit],
        "results": [
            {k: x[k] for k in ["chunk_id", "doc_id", "title", "access_level", "version", "status", "text"]}
            for x in evidence["results"][:limit]
        ],
    }

def check_policy_version(token: str, doc_id: str) -> dict:
    user = _user(token, "check_policy_version")
    rows = list(csv.DictReader(MANIFEST.open()))
    exact = [r for r in rows if r["doc_id"] == doc_id]
    if not exact:
        _audit(user["sub"], user["role"], "check_policy_version", "not_found", doc_id)
        raise ValueError("document not found")
    if exact[0]["access_level"] not in ROLE_ACCESS[user["role"]]:
        _audit(user["sub"], user["role"], "check_policy_version", "forbidden", doc_id)
        raise PermissionError("document not permitted for this role")
    related = [
        r for r in rows
        if r["doc_id"] == doc_id or r["supersedes"] == doc_id or r["doc_id"] == exact[0]["supersedes"]
    ]
    visible = [r for r in related if r["access_level"] in ROLE_ACCESS[user["role"]]]
    _audit(user["sub"], user["role"], "check_policy_version", "ok", doc_id)
    return {
        "subject": user["sub"],
        "role": user["role"],
        "doc_id": doc_id,
        "versions": [
            {k: r[k] for k in ["doc_id", "title", "version", "effective_date", "status", "supersedes", "access_level"]}
            for r in sorted(visible, key=lambda x: x["effective_date"])
        ],
    }

def draft_ticket(token: str, title: str, description: str, priority: str, citations: list[str]) -> dict:
    user = _user(token, "draft_ticket")
    if priority not in {"low", "medium", "high", "critical"}:
        raise ValueError("invalid priority")
    if not title.strip() or not description.strip() or not citations:
        raise ValueError("title, description, and citations are required")
    title_policy = inspect_text(title)
    description_policy = inspect_text(description)
    if not title_policy["allowed"] or not description_policy["allowed"]:
        _audit(user["sub"], user["role"], "draft_ticket", "policy_blocked", title_policy["redacted_text"])
        raise PermissionError("draft blocked by policy gateway")
    title = title_policy["redacted_text"]
    description = description_policy["redacted_text"]
    chunks = {json.loads(x)["chunk_id"]: json.loads(x) for x in CHUNKS.read_text().splitlines() if x.strip()}
    for citation in citations:
        chunk = chunks.get(citation)
        if not chunk:
            _audit(user["sub"], user["role"], "draft_ticket", "unknown_citation", citation)
            raise ValueError(f"unknown citation: {citation}")
        if chunk["access_level"] not in ROLE_ACCESS[user["role"]] or chunk["status"] != "active":
            _audit(user["sub"], user["role"], "draft_ticket", "forbidden_citation", citation)
            raise PermissionError(f"citation not permitted: {citation}")
    key_source = "|".join([user["sub"], title.strip(), description.strip(), priority, *sorted(citations)])
    draft = {
        "status": "pending_approval",
        "subject": user["sub"],
        "role": user["role"],
        "title": title.strip(),
        "description": description.strip(),
        "priority": priority,
        "citations": citations,
        "idempotency_key": hashlib.sha256(key_source.encode()).hexdigest(),
        "executed": False,
    }
    _audit(user["sub"], user["role"], "draft_ticket", "pending_approval", draft["idempotency_key"])
    return draft
