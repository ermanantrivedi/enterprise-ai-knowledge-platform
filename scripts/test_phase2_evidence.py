import json
import sys
from pathlib import Path

sys.path.insert(0, "src")
from phase2_evidence import build_evidence

CASES = [
    ("remote_answer", "How many days can employees work remotely?", "employee", "answer_ready"),
    ("refund_conflict", "What is the refund window and when is account credit used?", "manager", "conflict"),
    ("approval_conflict", "What approval threshold applies to travel expenses and purchases?", "manager", "conflict"),
    ("retention_conflict", "How quickly must customer data be deleted and how long are support records retained?", "admin", "conflict"),
    ("change_conflict", "Can emergency production changes proceed during a declared incident freeze?", "admin", "conflict"),
    ("ciso_employee_refusal", "When is a severity 1 incident escalated to the CISO?", "employee", "refuse"),
    ("stock_refusal", "What is the current stock price of the company?", "employee", "refuse"),
]

report = []
for name, query, role, expected in CASES:
    evidence = build_evidence(query, role=role)
    passed = evidence["status"] == expected
    print(
        f"{name}: status={evidence['status']} expected={expected} passed={passed} "
        f"conflicts={evidence['conflict_groups']} coverage={evidence['term_coverage']} "
        f"top_score={evidence['top_rerank_score']} citations={evidence['citations']}"
    )
    report.append({
        "name": name,
        "query": query,
        "role": role,
        "expected": expected,
        "passed": passed,
        "status": evidence["status"],
        "reason": evidence["reason"],
        "conflict_groups": evidence["conflict_groups"],
        "term_coverage": evidence["term_coverage"],
        "top_rerank_score": evidence["top_rerank_score"],
        "citations": evidence["citations"],
    })

output = Path("eval/phase2/evidence_results.json")
output.write_text(json.dumps(report, indent=2) + "\n")
print("passed:", sum(item["passed"] for item in report), "/", len(report))
print("wrote:", output)
