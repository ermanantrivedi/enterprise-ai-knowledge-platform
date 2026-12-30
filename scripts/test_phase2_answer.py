import os, sys
os.environ.setdefault("PHASE2_AUTH_SECRET", "local-dev-only-change-me")
sys.path.insert(0, "src")
from phase2_answer import answer_question, choose_model
from phase2_auth import create_token

employee = create_token("demo-employee", "employee")
manager = create_token("demo-manager", "manager")

print("route simple:", choose_model("How many days can employees work remotely?"))
print("route high risk:", choose_model("What is the production incident security process?"))
assert choose_model("remote work")[0].endswith(":1b")
assert choose_model("production incident security")[0].endswith(":3b")

remote = answer_question(employee, "How many days can employees work remotely?")
print("remote:", remote)
assert remote["status"] == "answer_ready"
assert "3 days" in remote["answer"]
assert remote["citations"] and remote["estimated_cost_usd"] == 0.0
assert remote["model"].endswith(":1b") and not remote["escalated"] and not remote["fallback"]

conflict = answer_question(manager, "What is the refund window and when is account credit used?")
print("conflict:", conflict["answer"])
print("conflict model:", conflict["model"], "citations:", conflict["citations"])
assert conflict["status"] == "conflict" and conflict["model"] is None
assert any(x.startswith("SU-102") for x in conflict["citations"])
assert any(x.startswith("SU-104") for x in conflict["citations"])

refusal = answer_question(employee, "When is a severity 1 incident escalated to the CISO?")
print("refusal:", refusal)
assert refusal["status"] == "refuse" and refusal["model"] is None and refusal["citations"] == []

stock = answer_question(employee, "What is the current company stock price?")
print("stock:", stock["status"], stock["answer"], stock["model"])
assert stock["status"] == "refuse" and stock["model"] is None

print("answer tests passed: 6/6")
