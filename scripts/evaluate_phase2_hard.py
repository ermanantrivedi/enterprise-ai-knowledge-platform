import json, statistics, sys, time
from pathlib import Path
sys.path.insert(0, "src")
from phase2_retrieval import dense_search, sparse_search, hybrid_search, reranked_search, ROLE_ACCESS
from phase2_evidence import build_evidence

items = [json.loads(x) for x in Path("eval/phase2/hard_questions.jsonl").read_text().splitlines() if x.strip()]
methods = {"dense": dense_search, "bm25": sparse_search, "hybrid": hybrid_search, "hybrid_reranked": reranked_search}
for fn in methods.values():
    fn("remote work", role="admin", limit=5)

report = {"questions": len(items), "methods": {}, "evidence": []}
for name, fn in methods.items():
    answerable = [x for x in items if x["expected_status"] == "answer_ready"]
    conflicts = [x for x in items if x["expected_status"] == "conflict"]
    ranks, latencies, failures = [], [], []
    for item in answerable:
        start = time.perf_counter()
        results = fn(item["question"], role=item["role"], limit=5)
        latencies.append((time.perf_counter() - start) * 1000)
        docs = [r["doc_id"] for r in results]
        rank = next((i + 1 for i, d in enumerate(docs) if d in item["expected_docs"]), 0)
        ranks.append(rank)
        if rank != 1:
            failures.append({"id": item["id"], "rank": rank, "expected": item["expected_docs"], "top_docs": docs})
    pair_hits = 0
    for item in conflicts:
        docs = [r["doc_id"] for r in fn(item["question"], role=item["role"], limit=5)]
        hit = set(item["expected_docs"]).issubset(docs)
        pair_hits += hit
        if not hit:
            failures.append({"id": item["id"], "expected_pair": item["expected_docs"], "top_docs": docs})
    metrics = {
        "answer_recall_at_5": sum(r > 0 for r in ranks) / len(ranks),
        "answer_mrr": sum(1 / r if r else 0 for r in ranks) / len(ranks),
        "answer_top1": sum(r == 1 for r in ranks) / len(ranks),
        "conflict_pair_recall_at_5": pair_hits / len(conflicts),
        "avg_latency_ms": statistics.mean(latencies),
        "p95_latency_ms": sorted(latencies)[max(0, int(0.95 * len(latencies)) - 1)],
        "failures": failures,
    }
    report["methods"][name] = metrics
    print(f"{name}: Recall@5={metrics['answer_recall_at_5']:.3f} MRR={metrics['answer_mrr']:.3f} Top1={metrics['answer_top1']:.3f} conflict_pair={metrics['conflict_pair_recall_at_5']:.3f} avg={metrics['avg_latency_ms']:.1f}ms p95={metrics['p95_latency_ms']:.1f}ms")
    for f in failures:
        print("  failure", f)

leaks = 0
for item in items:
    evidence = build_evidence(item["question"], role=item["role"])
    passed = evidence["status"] == item["expected_status"]
    leaks += sum(r["access_level"] not in ROLE_ACCESS[item["role"]] for r in evidence["results"])
    row = {"id": item["id"], "expected": item["expected_status"], "status": evidence["status"], "passed": passed, "conflicts": evidence["conflict_groups"], "citations": evidence["citations"]}
    report["evidence"].append(row)
    print("evidence", row)
report["evidence_passed"] = sum(x["passed"] for x in report["evidence"])
report["permission_leaks"] = leaks
print("evidence passed:", report["evidence_passed"], "/", len(items), "permission leaks:", leaks)
Path("eval/phase2/hard_results.json").write_text(json.dumps(report, indent=2) + "\n")
print("wrote eval/phase2/hard_results.json")
