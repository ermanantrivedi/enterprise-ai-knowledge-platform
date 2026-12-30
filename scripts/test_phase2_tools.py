import os, sys
os.environ.setdefault("PHASE2_AUTH_SECRET", "local-dev-only-change-me")
sys.path.insert(0, "src")
from phase2_auth import create_token
from phase2_tools import search_knowledge, check_policy_version, draft_ticket

employee = create_token("demo-employee", "employee")
admin = create_token("demo-admin", "admin")
passed = 0

result = search_knowledge(employee, "How many days can employees work remotely?")
print("employee search:", result["status"], result["citations"][0]); assert result["citations"][0] == "HR-102-C1"; passed += 1

result = search_knowledge(employee, "When is a severity 1 incident escalated to the CISO?")
print("employee CISO:", result["status"]); assert result["status"] == "refuse"; passed += 1

try:
    check_policy_version(employee, "IT-104"); raise AssertionError("restricted version leaked")
except PermissionError:
    print("employee restricted version: forbidden"); passed += 1

result = check_policy_version(admin, "IT-104")
print("admin restricted version:", result["versions"]); assert result["versions"]; passed += 1

draft = draft_ticket(employee, "Review remote work exception", "Employee asks whether a full remote week is allowed.", "medium", ["HR-102-C1"])
print("draft:", draft["status"], draft["executed"], draft["idempotency_key"][:12])
assert draft["status"] == "pending_approval" and draft["executed"] is False; passed += 1

try:
    draft_ticket(employee, "Leak restricted rule", "Use restricted citation.", "high", ["IT-104-C1"])
    raise AssertionError("restricted citation accepted")
except PermissionError:
    print("restricted citation draft: forbidden"); passed += 1

try:
    search_knowledge(employee.rsplit(".", 1)[0] + ".invalid", "remote work")
    raise AssertionError("forged token accepted")
except PermissionError:
    print("forged token: unauthorized"); passed += 1

print(f"tool tests passed: {passed}/7")
