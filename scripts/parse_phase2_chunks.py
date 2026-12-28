import csv
import hashlib
import json
import re
import zipfile
from collections import Counter
from pathlib import Path

MANIFEST = Path("data/phase2/manifest.csv")
OUTPUT = Path("data/phase2/staging/chunks.jsonl")
SUMMARY = Path("data/phase2/staging/chunks_summary.json")

REDACTIONS = [
    (r"FAKE_API_KEY_[A-Za-z0-9]+", "[REDACTED_SECRET]"),
    (r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "[REDACTED_EMAIL]"),
    (r"\b\d{3}-\d{4}\b", "[REDACTED_PHONE]"),
]

def extract_lines(path, fmt):
    if fmt == "csv":
        with path.open(newline="") as f:
            return [row["detail"] for row in csv.DictReader(f)]
    if fmt == "md":
        raw_lines = path.read_text(errors="ignore").splitlines()
    elif fmt == "html":
        text = path.read_text(errors="ignore")
        text = re.sub(r"</p>", "\n", text)
        text = re.sub(r"<[^>]+>", " ", text)
        raw_lines = text.splitlines()
    elif fmt == "docx":
        with zipfile.ZipFile(path) as z:
            xml = z.read("word/document.xml").decode()
        xml = re.sub(r"</w:p>", "\n", xml)
        text = re.sub(r"<[^>]+>", " ", xml)
        raw_lines = text.splitlines()
    elif fmt == "pdf":
        raw = path.read_bytes().decode("latin-1", errors="ignore")
        raw_lines = re.findall(r"\((.*?)\) Tj", raw, flags=re.S)
        raw_lines = [line.replace("\\(", "(").replace("\\)", ")") for line in raw_lines]
    else:
        raise ValueError(fmt)
    lines = []
    for line in raw_lines:
        line = re.sub(r"\s+", " ", line).strip()
        if not line:
            continue
        if fmt == "pdf" and lines and len(lines[-1]) >= 90 and not line.startswith("- "):
            lines[-1] = f"{lines[-1]} {line}"
        else:
            lines.append(line)
    return lines

def useful_lines(lines, row):
    skip_exact = {
        row["title"], "Purpose", "Rules", "Table", "Item | Rule | Owner", "Procedure",
        "Follow the rules above. Ask the document owner when a case is not covered.",
        "Synthetic document for Phase 2 testing. No real personal or company data.",
    }
    result = []
    seen = set()
    for line in lines:
        if line in skip_exact or line == f"{row['title']} {row['title']}":
            continue
        if line.startswith("Document ID:") or line.startswith("Department:"):
            continue
        if line.startswith("This synthetic "):
            continue
        if line.startswith("- "):
            line = line[2:].strip()
        if " | " in line and line.startswith("Rule "):
            continue
        if line not in seen:
            seen.add(line)
            result.append(line)
    return result

def redact(text):
    count = 0
    for pattern, replacement in REDACTIONS:
        text, found = re.subn(pattern, replacement, text)
        count += found
    return text, count

rows = list(csv.DictReader(MANIFEST.open()))
active = [row for row in rows if row["status"] == "active"]
superseded = [row for row in rows if row["status"] == "superseded"]
chunks = []
redaction_count = 0
for row in active:
    lines = useful_lines(extract_lines(Path(row["source_path"]), row["source_format"]), row)
    for index, line in enumerate(lines, 1):
        clean_text, found = redact(line)
        redaction_count += found
        chunk_id = f"{row['doc_id']}-C{index}"
        text = f"{row['title']}: {clean_text}"
        chunks.append({
            "chunk_id": chunk_id,
            "doc_id": row["doc_id"],
            "title": row["title"],
            "department": row["department"],
            "owner": row["owner"],
            "access_level": row["access_level"],
            "classification": row["classification"],
            "version": row["version"],
            "effective_date": row["effective_date"],
            "status": row["status"],
            "source_format": row["source_format"],
            "source_path": row["source_path"],
            "has_table": row["has_table"] == "true",
            "conflict_group": row["conflict_group"],
            "text": text,
            "text_sha256": hashlib.sha256(text.encode()).hexdigest(),
        })

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
with OUTPUT.open("w") as f:
    for chunk in chunks:
        f.write(json.dumps(chunk) + "\n")

summary = {
    "active_documents": len(active),
    "superseded_excluded": len(superseded),
    "chunks": len(chunks),
    "chunks_by_access": dict(Counter(chunk["access_level"] for chunk in chunks)),
    "chunks_by_department": dict(Counter(chunk["department"] for chunk in chunks)),
    "redactions": redaction_count,
    "unique_chunk_ids": len({chunk["chunk_id"] for chunk in chunks}),
}
SUMMARY.write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps(summary, indent=2))
print("wrote:", OUTPUT)
print("sample:", chunks[0]["chunk_id"], chunks[0]["text"])
