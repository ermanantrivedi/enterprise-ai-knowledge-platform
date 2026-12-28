import re
from collections import defaultdict

from phase2_retrieval import reranked_search

STOPWORDS = {
    "what", "when", "where", "which", "who", "how", "does", "did", "are", "is",
    "the", "and", "for", "with", "from", "into", "above", "after", "before",
    "can", "must", "should", "would", "there", "their", "this", "that",
}

def important_terms(query):
    words = re.findall(r"[A-Za-z0-9]+", query.lower())
    return {word for word in words if len(word) > 3 and word not in STOPWORDS}

def build_evidence(query, role="employee", limit=10):
    results = reranked_search(query, role=role, limit=limit)
    if not results:
        return {"status": "refuse", "reason": "no permitted evidence", "citations": [], "results": []}

    assert all(item["status"] == "active" for item in results), "superseded chunk reached live evidence"

    terms = important_terms(query)
    top_text = " ".join(item["text"].lower() for item in results[:3])
    coverage = sum(term in top_text for term in terms) / max(len(terms), 1)
    acronyms = {word.lower() for word in re.findall(r"\b[A-Z]{3,}\b", query)}
    missing_acronyms = sorted(acronym for acronym in acronyms if acronym not in top_text)
    top_score = results[0].get("rerank_score", 0)

    conflict_groups = defaultdict(list)
    for item in results[:5]:
        if item.get("conflict_group"):
            conflict_groups[item["conflict_group"]].append(item)

    conflicts = {
        group: items
        for group, items in conflict_groups.items()
        if len({item["doc_id"] for item in items}) > 1
    }

    if top_score < 0 or coverage < 0.35 or missing_acronyms:
        status = "refuse"
        reason = "permitted evidence does not answer the question"
    elif conflicts:
        status = "conflict"
        reason = "active documents contain conflicting rules"
    else:
        status = "answer_ready"
        reason = "permitted active evidence found"

    return {
        "status": status,
        "reason": reason,
        "term_coverage": round(coverage, 3),
        "missing_acronyms": missing_acronyms,
        "top_rerank_score": round(float(top_score), 3),
        "conflict_groups": sorted(conflicts.keys()),
        "citations": [item["chunk_id"] for item in results[:5]],
        "results": results,
    }
