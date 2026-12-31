import json, pathlib, duckdb
root=pathlib.Path(".")
audit=root/"data/phase2/audit/tool_calls.jsonl"
hard=json.loads((root/"eval/phase2/hard_results.json").read_text())
db=root/"data/phase2/observability.duckdb"; db.parent.mkdir(parents=True,exist_ok=True)
con=duckdb.connect(str(db))
con.execute("CREATE OR REPLACE TABLE audit_events(timestamp VARCHAR,subject VARCHAR,role VARCHAR,tool VARCHAR,outcome VARCHAR,detail_hash VARCHAR)")
rows=[]
if audit.exists():
    for line in audit.read_text().splitlines():
        if line.strip():
            r=json.loads(line); rows.append([r.get(k,"") for k in ["timestamp","subject","role","tool","outcome","detail_hash"]])
con.executemany("INSERT INTO audit_events VALUES (?,?,?,?,?,?)",rows)
con.execute("CREATE OR REPLACE TABLE retrieval_metrics(method VARCHAR,recall_at_5 DOUBLE,mrr DOUBLE,top1 DOUBLE,conflict_pair DOUBLE,avg_ms DOUBLE,p95_ms DOUBLE)")
for name,m in hard["methods"].items():
    con.execute("INSERT INTO retrieval_metrics VALUES (?,?,?,?,?,?,?)",[name,m["answer_recall_at_5"],m["answer_mrr"],m["answer_top1"],m["conflict_pair_recall_at_5"],m["avg_latency_ms"],m["p95_latency_ms"]])
outcomes=con.execute("SELECT outcome,count(*) FROM audit_events GROUP BY outcome ORDER BY count(*) DESC").fetchall()
tools=con.execute("SELECT tool,count(*) FROM audit_events GROUP BY tool ORDER BY count(*) DESC").fetchall()
metrics=con.execute("SELECT * FROM retrieval_metrics ORDER BY method").fetchall()
report=["# Phase 2 Observability Report","","Structured JSONL audit events are loaded into DuckDB. Raw query text is not stored; only detail hashes are kept.","",f"- Audit events: {len(rows)}",f"- Hard evidence: {hard['evidence_passed']}/20",f"- Permission leaks: {hard['permission_leaks']}","","## Outcomes"]+[f"- {k}: {v}" for k,v in outcomes]+["","## Tools"]+[f"- {k}: {v}" for k,v in tools]+["","## Retrieval metrics","| Method | Recall@5 | MRR | Top1 | Conflict pair | Avg ms | p95 ms |","|---|---:|---:|---:|---:|---:|---:|"]+[f"| {a} | {b:.3f} | {c:.3f} | {d:.3f} | {e:.3f} | {f:.1f} | {g:.1f} |" for a,b,c,d,e,f,g in metrics]+["","Langfuse is optional later: its official Compose needs about 16GiB Docker memory versus about 7.7GiB available here, so structured logs plus DuckDB is the core choice."]
path=root/"docs/phase2/OBSERVABILITY_REPORT.md"; path.write_text("\n".join(report)+"\n")
print("audit events:",len(rows)); print("outcomes:",outcomes); print("report:",path)
