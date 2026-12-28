import json
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, "src")
from phase2_retrieval import dense_search, sparse_search, hybrid_search, reranked_search, ROLE_ACCESS

QUESTIONS = Path("eval/phase2/retrieval_questions.jsonl")
OUTPUT = Path("eval/phase2/retrieval_results.json")
METHODS = {
    "dense": dense_search,
    "sparse_bm25": sparse_search,
    "hybrid_rrf": hybrid_search,
    "hybrid_reranked": reranked_search,
}

questions = [json.loads(line) for line in QUESTIONS.read_text().splitlines() if line.strip()]

# Warm up local models so first-query download/load does not distort latency.
for method in METHODS.values():
    method("remote work policy", role="admin", limit=5)

report = {"questions": len(questions), "methods": {}}
for name, method in METHODS.items():
    ranks = []
    latencies_ms = []
    failures = []
    for item in questions:
        start = time.perf_counter()
        results = method(item["question"], role="admin", limit=5)
        latencies_ms.append((time.perf_counter() - start) * 1000)
        ids = [result["chunk_id"] for result in results]
        rank = ids.index(item["expected"]) + 1 if item["expected"] in ids else 0
        ranks.append(rank)
        if rank != 1:
            failures.append({"question": item["question"], "expected": item["expected"], "rank": rank, "top5": ids})
    metrics = {
        "recall_at_5": sum(rank > 0 for rank in ranks) / len(ranks),
        "mrr": sum(1 / rank if rank else 0 for rank in ranks) / len(ranks),
        "top1_accuracy": sum(rank == 1 for rank in ranks) / len(ranks),
        "avg_latency_ms": statistics.mean(latencies_ms),
        "p95_latency_ms": sorted(latencies_ms)[int(0.95 * len(latencies_ms)) - 1],
        "failures": failures,
    }
    report["methods"][name] = metrics
    print(
        f"{name}: Recall@5={metrics['recall_at_5']:.3f} "
        f"MRR={metrics['mrr']:.3f} Top1={metrics['top1_accuracy']:.3f} "
        f"avg={metrics['avg_latency_ms']:.1f}ms p95={metrics['p95_latency_ms']:.1f}ms"
    )
    for failure in failures:
        print(f"  miss rank={failure['rank']} expected={failure['expected']} question={failure['question']}")

leaks = 0
for item in questions:
    results = hybrid_search(item["question"], role="employee", limit=20)
    leaks += sum(result["access_level"] not in ROLE_ACCESS["employee"] for result in results)
report["employee_permission_leaks"] = leaks
print("employee permission leaks:", leaks)

OUTPUT.write_text(json.dumps(report, indent=2) + "\n")
print("wrote:", OUTPUT)
