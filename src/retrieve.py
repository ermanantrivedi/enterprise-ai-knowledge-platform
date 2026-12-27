import argparse
import json
from pathlib import Path

import duckdb
import numpy as np
from sentence_transformers import SentenceTransformer

DB_PATH = Path("data/platform.duckdb")
TAXONOMY_PATH = Path("config/taxonomy.json")
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
_model = None


def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)
    return _model


def search(question, role="employee", top_k=4):
    taxonomy = json.loads(TAXONOMY_PATH.read_text())
    if role not in taxonomy["roles"]:
        raise ValueError(f"Unknown role: {role}")
    allowed = taxonomy["roles"][role]

    con = duckdb.connect(str(DB_PATH), read_only=True)
    placeholders = ", ".join(["?"] * len(allowed))
    rows = con.execute(f"""
        SELECT c.chunk_id, c.doc_id, d.title, d.department, d.access_level,
               c.text, c.embedding
        FROM chunks c
        JOIN documents d ON d.doc_id = c.doc_id
        WHERE d.access_level IN ({placeholders})
    """, allowed).fetchall()
    con.close()

    query_vec = get_model().encode([question], normalize_embeddings=True)[0]
    results = []
    for chunk_id, doc_id, title, department, access_level, text, embedding in rows:
        score = float(np.dot(query_vec, np.array(embedding, dtype=np.float32)))
        results.append({
            "chunk_id": chunk_id, "doc_id": doc_id, "title": title,
            "department": department, "access_level": access_level,
            "text": text, "score": round(score, 4),
        })
    return sorted(results, key=lambda r: r["score"], reverse=True)[:top_k]


def show(question, role):
    print(f"\nROLE={role}  Q={question}")
    for r in search(question, role):
        print(f"  {r['score']:.4f}  {r['chunk_id']}  [{r['access_level']}]  {r['title']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--role", default="employee")
    parser.add_argument("--question", default="")
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    if args.demo:
        show("How many PTO days do employees get?", "employee")
        show("How fast must a severity 1 security incident be escalated?", "employee")
        show("How fast must a severity 1 security incident be escalated?", "admin")
    else:
        show(args.question, args.role)
