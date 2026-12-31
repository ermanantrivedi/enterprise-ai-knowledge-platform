import time
import uuid
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from phase2_auth import verify_token
from phase2_evidence import build_evidence
from phase2_policy import inspect_text
from phase2_retrieval import COLLECTION, client, hybrid_search

app = FastAPI(title="Enterprise AI Knowledge Platform Phase 2", version="0.2.0")

class SearchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: str = Field(min_length=3, max_length=1000)
    limit: int = Field(default=5, ge=1, le=10)

def current_user(authorization: str | None = Header(default=None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="missing bearer token")
    try:
        return verify_token(authorization.removeprefix("Bearer ").strip())
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc

def safe_query(query: str) -> str:
    policy = inspect_text(query)
    if not policy["allowed"]:
        raise HTTPException(status_code=403, detail="query blocked by policy gateway")
    return policy["redacted_text"]

@app.middleware("http")
async def add_request_metadata(request: Request, call_next):
    request_id = request.headers.get("x-request-id", str(uuid.uuid4()))
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["x-request-id"] = request_id
    response.headers["x-latency-ms"] = f"{(time.perf_counter() - start) * 1000:.1f}"
    return response

@app.get("/health")
def health():
    count = client.count(collection_name=COLLECTION, exact=True).count
    return {"status": "ok", "collection": COLLECTION, "indexed_points": count}

@app.post("/search")
def search(payload: SearchRequest, user: dict = Depends(current_user)):
    results = hybrid_search(safe_query(payload.query), role=user["role"], limit=payload.limit)
    return {
        "query": payload.query,
        "role": user["role"],
        "subject": user["sub"],
        "results": [
            {
                "chunk_id": item["chunk_id"],
                "doc_id": item["doc_id"],
                "title": item["title"],
                "department": item["department"],
                "access_level": item["access_level"],
                "version": item["version"],
                "effective_date": item["effective_date"],
                "conflict_group": item["conflict_group"],
                "text": item["text"],
                "score": item["score"],
                "rerank_score": item.get("rerank_score"),
            }
            for item in results
        ],
    }

@app.post("/evidence")
def evidence(payload: SearchRequest, user: dict = Depends(current_user)):
    result = build_evidence(safe_query(payload.query), role=user["role"], limit=10)
    return {
        "query": payload.query,
        "role": user["role"],
        "subject": user["sub"],
        "status": result["status"],
        "reason": result["reason"],
        "term_coverage": result["term_coverage"],
        "missing_acronyms": result.get("missing_acronyms", []),
        "top_rerank_score": result["top_rerank_score"],
        "conflict_groups": result["conflict_groups"],
        "citations": result["citations"],
        "evidence": [
            {
                "chunk_id": item["chunk_id"],
                "title": item["title"],
                "access_level": item["access_level"],
                "version": item["version"],
                "text": item["text"],
                "rerank_score": item.get("rerank_score"),
            }
            for item in result["results"][:5]
        ],
    }
