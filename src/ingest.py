import json
from pathlib import Path

import duckdb

DOCS_DIR = Path("data/sample_docs")
TAXONOMY_PATH = Path("config/taxonomy.json")
DB_PATH = Path("data/platform.duckdb")
REQUIRED = ["doc_id", "title", "department", "category", "owner",
            "effective_date", "access_level", "version"]


def parse_document(path):
    text = path.read_text().strip()
    parts = text.split("---", 2)
    if len(parts) < 3:
        raise ValueError(f"{path.name}: missing frontmatter")
    meta = {}
    for line in parts[1].strip().splitlines():
        key, value = line.split(":", 1)
        meta[key.strip()] = value.strip()
    meta["body"] = parts[2].strip()
    meta["source_file"] = path.name
    return meta


def main():
    taxonomy = json.loads(TAXONOMY_PATH.read_text())
    docs, seen = [], set()
    for path in sorted(DOCS_DIR.glob("*.md")):
        doc = parse_document(path)
        missing = [f for f in REQUIRED if not doc.get(f)]
        if missing:
            raise ValueError(f"{path.name}: missing {missing}")
        if doc["department"] not in taxonomy["departments"]:
            raise ValueError(f"{path.name}: bad department {doc['department']}")
        if doc["access_level"] not in taxonomy["access_levels"]:
            raise ValueError(f"{path.name}: bad access_level {doc['access_level']}")
        if doc["doc_id"] in seen:
            raise ValueError(f"duplicate doc_id {doc['doc_id']}")
        seen.add(doc["doc_id"])
        docs.append(doc)

    con = duckdb.connect(str(DB_PATH))
    con.execute("DROP TABLE IF EXISTS documents")
    con.execute("""
        CREATE TABLE documents (
            doc_id VARCHAR PRIMARY KEY, title VARCHAR, department VARCHAR,
            category VARCHAR, owner VARCHAR, effective_date DATE,
            access_level VARCHAR, version VARCHAR, body VARCHAR,
            source_file VARCHAR
        )
    """)
    con.executemany(
        "INSERT INTO documents VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [[d[f] for f in REQUIRED] + [d["body"], d["source_file"]] for d in docs],
    )
    print("INGESTED", con.execute("SELECT COUNT(*) FROM documents").fetchone()[0], "documents")
    print("By department:", con.execute(
        "SELECT department, COUNT(*) FROM documents GROUP BY 1 ORDER BY 1").fetchall())
    print("By access:", con.execute(
        "SELECT access_level, COUNT(*) FROM documents GROUP BY 1 ORDER BY 1").fetchall())
    con.close()


if __name__ == "__main__":
    main()
