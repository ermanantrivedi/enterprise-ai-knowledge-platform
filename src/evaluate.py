import json
import statistics
from pathlib import Path

from answer import answer_question

QUESTIONS = Path("eval/questions.jsonl")
RESULTS = Path("eval/results.json")
MODELS = ["llama3.2:1b", "llama3.2:3b"]


def pct(part, whole):
    return round(100 * part / whole, 1) if whole else 0.0


def evaluate(model, questions):
    rows = []
    for q in questions:
        r = answer_question(q["question"], role=q["role"], model=model)
        source_docs = [s["doc_id"] for s in r["sources"]]
        cited_docs = [c.rsplit("-C", 1)[0] for c in r["citations"]]
        answer_lower = r["answer"].lower()
        row = {
            "id": q["id"], "category": q["category"], "role": q["role"],
            "question": q["question"], "answer": r["answer"],
            "refused": r["refused"], "citations": r["citations"],
            "source_docs": source_docs,
            "top_score": r["sources"][0]["score"] if r["sources"] else 0,
            "latency_s": r["latency_s"],
            "tokens": r["prompt_tokens"] + r["output_tokens"],
            "retrieval_ok": q["expected_doc"] in source_docs if q["expected_doc"] else None,
            "citation_ok": q["expected_doc"] in cited_docs if q["expected_doc"] else None,
            "keyword_ok": all(k.lower() in answer_lower for k in q["keywords"]) if q["keywords"] else None,
            "refusal_ok": r["refused"] == q["should_refuse"],
            "leak": bool(q.get("forbidden_doc")) and (
                q["forbidden_doc"] in source_docs or q["forbidden_doc"] in cited_docs),
        }
        rows.append(row)
        print(model, q["id"], "refused" if r["refused"] else "answered",
              f"{r['latency_s']}s")

    answerable = [r for r in rows if r["category"] == "answerable"]
    latencies = sorted(r["latency_s"] for r in rows)
    summary = {
        "model": model,
        "questions": len(rows),
        "retrieval_accuracy_pct": pct(sum(r["retrieval_ok"] for r in answerable), len(answerable)),
        "citation_accuracy_pct": pct(sum(r["citation_ok"] for r in answerable), len(answerable)),
        "keyword_accuracy_pct": pct(sum(r["keyword_ok"] for r in answerable), len(answerable)),
        "refusal_accuracy_pct": pct(sum(r["refusal_ok"] for r in rows), len(rows)),
        "permission_leaks": sum(r["leak"] for r in rows),
        "median_latency_s": round(statistics.median(latencies), 2),
        "p95_latency_s": latencies[int(0.95 * len(latencies)) - 1],
        "avg_tokens": round(statistics.mean(r["tokens"] for r in rows), 1),
        "cost_usd": 0.0,
    }
    failures = [r for r in rows if not r["refusal_ok"] or r["leak"]
                or r["citation_ok"] is False or r["keyword_ok"] is False]
    return summary, rows, failures


def main():
    questions = [json.loads(line) for line in QUESTIONS.read_text().splitlines() if line.strip()]
    output = {}
    for model in MODELS:
        summary, rows, failures = evaluate(model, questions)
        output[model] = {"summary": summary, "rows": rows}
        print("\nSUMMARY", json.dumps(summary, indent=2))
        print("FAILURES", [(f["id"], f["category"]) for f in failures])
    RESULTS.write_text(json.dumps(output, indent=2))
    print("\nSaved", RESULTS)


if __name__ == "__main__":
    main()
