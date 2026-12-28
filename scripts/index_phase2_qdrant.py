import json
import time
import uuid
from pathlib import Path

from qdrant_client import QdrantClient, models

COLLECTION = "phase2_knowledge"
CHUNKS = Path("data/phase2/staging/chunks.jsonl")
DENSE_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
SPARSE_MODEL = "Qdrant/bm25"
ROLE_ACCESS = {
    "employee": ["public", "internal"],
    "manager": ["public", "internal", "confidential"],
    "admin": ["public", "internal", "confidential", "restricted"],
}

client = QdrantClient(url="http://localhost:6333")
for attempt in range(30):
    try:
        client.get_collections()
        break
    except Exception:
        if attempt == 29:
            raise
        time.sleep(1)

if client.collection_exists(COLLECTION):
    client.delete_collection(COLLECTION)

client.create_collection(
    collection_name=COLLECTION,
    vectors_config={
        "dense": models.VectorParams(size=384, distance=models.Distance.COSINE),
    },
    sparse_vectors_config={
        "sparse": models.SparseVectorParams(modifier=models.Modifier.IDF),
    },
)

for field in ["access_level", "department", "status", "doc_id", "conflict_group"]:
    client.create_payload_index(
        collection_name=COLLECTION,
        field_name=field,
        field_schema=models.PayloadSchemaType.KEYWORD,
    )

chunks = [json.loads(line) for line in CHUNKS.read_text().splitlines() if line.strip()]
points = []
for chunk in chunks:
    points.append(models.PointStruct(
        id=str(uuid.uuid5(uuid.NAMESPACE_URL, chunk["chunk_id"])),
        vector={
            "dense": models.Document(text=chunk["text"], model=DENSE_MODEL),
            "sparse": models.Document(text=chunk["text"], model=SPARSE_MODEL),
        },
        payload=chunk,
    ))

client.upsert(collection_name=COLLECTION, points=points, wait=True)
count = client.count(collection_name=COLLECTION, exact=True).count
print("collection:", COLLECTION)
print("indexed points:", count)

def hybrid_search(query, role, limit=5):
    access_filter = models.Filter(must=[
        models.FieldCondition(key="status", match=models.MatchValue(value="active")),
        models.FieldCondition(key="access_level", match=models.MatchAny(any=ROLE_ACCESS[role])),
    ])
    response = client.query_points(
        collection_name=COLLECTION,
        prefetch=[
            models.Prefetch(
                query=models.Document(text=query, model=DENSE_MODEL),
                using="dense",
                filter=access_filter,
                limit=20,
            ),
            models.Prefetch(
                query=models.Document(text=query, model=SPARSE_MODEL),
                using="sparse",
                filter=access_filter,
                limit=20,
            ),
        ],
        query=models.FusionQuery(fusion=models.Fusion.RRF),
        query_filter=access_filter,
        limit=limit,
        with_payload=True,
    )
    print(f"\n{role}: {query}")
    for point in response.points:
        payload = point.payload
        print(f"- {payload['chunk_id']} [{payload['access_level']}] score={point.score:.4f} {payload['text']}")
    return response.points

hybrid_search("How many days can employees work remotely?", "employee")
hybrid_search("When is a severity 1 incident escalated to the CISO?", "employee")
hybrid_search("When is a severity 1 incident escalated to the CISO?", "admin")
hybrid_search("What is the refund window?", "manager")
