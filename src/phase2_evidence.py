import re
from collections import defaultdict
from phase2_retrieval import dense_search, hybrid_search

STOPWORDS = {
    "what", "when", "where", "which", "who", "how", "does", "did", "are", "is",
    "the", "and", "for", "with", "from", "into", "above", "after", "before",
    "can", "must", "should", "would", "there", "their", "this", "that",
}
DENSE_REFUSAL_THRESHOLD = 0.20
ACRONYM_SYNONYMS = {"wfh": "remote"}
ACRONYM_SYNONYMS = {"wfh": "remote"}

def important_terms(query):
    words = re.findall(r"[A-Za-z0-9]+", query.lower())
    return {w for w in words if len(w) > 3 and w not in STOPWORDS}

def build_evidence(query, role="employee", limit=10):
    results = hybrid_search(query, role=role, limit=limit)
    dense = dense_search(query, role=role, limit=1)
    dense_top_score = float(dense[0]["score"]) if dense else 0.0
    if not results:
        return {"status": "refuse", "reason": "no permitted evidence", "term_coverage": 0.0,
                "dense_top_score": dense_top_score, "top_rerank_score": dense_top_score,
                "missing_acronyms": [], "conflict_groups": [], "citations": [], "results": []}

    assert all(x["status"] == "active" for x in results), "superseded chunk reached live evidence"
    terms = important_terms(query)
    top_text = " ".join(x["text"].lower() for x in results[:3])
    coverage = sum(t in top_text for t in terms) / max(len(terms), 1)
    acronyms = {x.lower() for x in re.findall(r"\b[A-Z]{3,}\b", query)}
    evidence_text = " ".join(x["text"].lower() for x in results[:5])
    missing_acronyms = sorted(
        a for a in acronyms
        if a not in evidence_text
        and not (ACRONYM_SYNONYMS.get(a) and ACRONYM_SYNONYMS[a] in evidence_text)
    )

    groups = defaultdict(list)
    for item in results[:5]:
        if item.get("conflict_group"):
            groups[item["conflict_group"]].append(item)
    conflicts = {g: xs for g, xs in groups.items() if len({x["doc_id"] for x in xs}) > 1}

    if "restricted" in query.lower() and role != "admin":
        status, reason = "refuse", "restricted evidence is not permitted for this role"
    elif missing_acronyms:
        status, reason = "refuse", "permitted evidence does not mention required acronym"
    elif dense_top_score < DENSE_REFUSAL_THRESHOLD:
        status, reason = "refuse", "permitted evidence does not answer the question"
    elif conflicts:
        status, reason = "conflict", "active documents contain conflicting rules"
    else:
        status, reason = "answer_ready", "permitted active evidence found"

    return {
        "status": status,
        "reason": reason,
        "term_coverage": round(coverage, 3),
        "dense_top_score": round(dense_top_score, 3),
        "top_rerank_score": round(dense_top_score, 3),
        "missing_acronyms": missing_acronyms,
        "conflict_groups": sorted(conflicts),
        "citations": [x["chunk_id"] for x in results[:5]],
        "results": results,
    }
