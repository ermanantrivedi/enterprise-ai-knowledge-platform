import re
from pathlib import Path

import duckdb
from sentence_transformers import SentenceTransformer

DB_PATH = Path("data/platform.duckdb")
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
MAX_CHARS = 300


def chunk_text(body):
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", body.replace("\n", " ")) if s.strip()]
    chunks, current = [], []
    for sentence in sentences:
        if current and len(" ".join(current + [sentence])) > MAX_CHARS:
            chunks.append(" ".join(current))
            current = [current[-1], sentence]  # 1-sentence overlap
        else:
            current.append(sentence)
    if current:
        chunks.append(" ".join(current))
    return chunks


def main():
    con = duckdb.connect(str(DB_PATH))
    docs = con.execute(
        "SELECT doc_id, title, department, access_level, body FROM documents ORDER BY doc_id"
    ).fetchall()
    if not docs:
        raise SystemExit("No documents. Run: python src/ingest.py")

    rows = []
    for doc_id, title, department, access_level, body in docs:
        for i, chunk in enumerate(chunk_text(body)):
            rows.append({
                "chunk_id": f"{doc_id}-C{i + 1}",
                "doc_id": doc_id,
                "chunk_index": i + 1,
                "text": chunk,
                "embed_text": f"{title}. {department}. {chunk}",
            })

    model = SentenceTransformer(EMBEDDING_MODEL)
    vectors = model.encode([r["embed_text"] for r in rows], normalize_embeddings=True)
    print("Embedding dimension:", vectors.shape[1])

    con.execute("DROP TABLE IF EXISTS chunks")
    con.execute("""
        CREATE TABLE chunks (
            chunk_id VARCHAR PRIMARY KEY, doc_id VARCHAR, chunk_index INTEGER,
            text VARCHAR, embedding FLOAT[384], embedding_model VARCHAR
        )
    """)
    con.executemany(
        "INSERT INTO chunks VALUES (?, ?, ?, ?, ?, ?)",
        [[r["chunk_id"], r["doc_id"], r["chunk_index"], r["text"],
          vectors[i].tolist(), EMBEDDING_MODEL] for i, r in enumerate(rows)],
    )
    print("INDEXED", con.execute("SELECT COUNT(*) FROM chunks").fetchone()[0],
          "chunks from", len(docs), "documents")
    print(con.execute("SELECT chunk_id, left(text, 80) FROM chunks ORDER BY chunk_id LIMIT 3").fetchall())
    con.close()


if __name__ == "__main__":
    main()
