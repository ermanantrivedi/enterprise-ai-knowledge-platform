import os
import threading

from qdrant_client import QdrantClient, models

COLLECTION = "phase2_knowledge"
DENSE_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
SPARSE_MODEL = "Qdrant/bm25"
RERANK_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"
ROLE_ACCESS = {
    "employee": ["public", "internal"],
    "manager": ["public", "internal", "confidential"],
    "admin": ["public", "internal", "confidential", "restricted"],
}

client = QdrantClient(url=os.getenv("QDRANT_URL", "http://localhost:6333"))
_query_lock = threading.Lock()

def _query(**kwargs):
    with _query_lock:
        return client.query_points(**kwargs)
_reranker = None

def access_filter(role):
    return models.Filter(must=[
        models.FieldCondition(key="status", match=models.MatchValue(value="active")),
        models.FieldCondition(key="access_level", match=models.MatchAny(any=ROLE_ACCESS[role])),
    ])

def _payloads(points):
    return [dict(point.payload, score=point.score) for point in points]

def dense_search(query, role="admin", limit=5):
    response = _query(
        collection_name=COLLECTION,
        query=models.Document(text=query, model=DENSE_MODEL),
        using="dense",
        query_filter=access_filter(role),
        limit=limit,
        with_payload=True,
    )
    return _payloads(response.points)

def sparse_search(query, role="admin", limit=5):
    response = _query(
        collection_name=COLLECTION,
        query=models.Document(text=query, model=SPARSE_MODEL),
        using="sparse",
        query_filter=access_filter(role),
        limit=limit,
        with_payload=True,
    )
    return _payloads(response.points)

def hybrid_search(query, role="admin", limit=5):
    role_filter = access_filter(role)
    response = _query(
        collection_name=COLLECTION,
        prefetch=[
            models.Prefetch(
                query=models.Document(text=query, model=DENSE_MODEL),
                using="dense",
                filter=role_filter,
                limit=20,
            ),
            models.Prefetch(
                query=models.Document(text=query, model=SPARSE_MODEL),
                using="sparse",
                filter=role_filter,
                limit=20,
            ),
        ],
        query=models.FusionQuery(fusion=models.Fusion.RRF),
        query_filter=role_filter,
        limit=limit,
        with_payload=True,
    )
    return _payloads(response.points)

def reranked_search(query, role="admin", limit=5):
    global _reranker
    candidates = hybrid_search(query, role=role, limit=20)
    if _reranker is None:
        from sentence_transformers import CrossEncoder
        _reranker = CrossEncoder(RERANK_MODEL)
    scores = _reranker.predict([(query, item["text"]) for item in candidates])
    ranked = sorted(zip(candidates, scores), key=lambda pair: pair[1], reverse=True)
    results = []
    for item, score in ranked[:limit]:
        result = dict(item)
        result["rerank_score"] = float(score)
        results.append(result)
    return results
