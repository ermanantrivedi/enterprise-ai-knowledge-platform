import os, sqlite3, sys, tempfile
from pathlib import Path
os.environ.setdefault("PHASE2_AUTH_SECRET", "local-dev-only-change-me")
sys.path.insert(0, "src")
from langgraph.types import Command
from phase2_agent import build_graph
from phase2_auth import create_token

employee = create_token("demo-employee", "employee")
manager = create_token("demo-manager", "manager")
tmp = Path(tempfile.mkdtemp())
checkpoint = str(tmp / "checkpoints.sqlite")
tickets = str(tmp / "tickets.sqlite")
request = {
    "query": "How many days can employees work remotely?",
    "title": "Review remote work exception",
    "description": "Employee asks whether a full remote week is allowed.",
    "priority": "medium",
}

def ticket_count():
    if not Path(tickets).exists(): return 0
    with sqlite3.connect(tickets) as conn:
        return conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]

graph = build_graph(employee, checkpoint, tickets)
config = {"configurable": {"thread_id": "approval-denied"}}
paused = graph.invoke(request, config)
print("paused interrupt:", bool(paused.get("__interrupt__")), "next:", graph.get_state(config).next)
assert paused.get("__interrupt__") and ticket_count() == 0

denied = graph.invoke(Command(resume={"action": "approve", "approver_token": employee}), config)
print("employee self-approval:", denied["status"], "tickets:", ticket_count())
assert denied["status"] == "approval_denied" and ticket_count() == 0

config = {"configurable": {"thread_id": "approval-approved"}}
paused = graph.invoke(request, config)
assert paused.get("__interrupt__")
approved = graph.invoke(Command(resume={"action": "approve", "approver_token": manager}), config)
print("manager approval:", approved["status"], approved["ticket_id"], "tickets:", ticket_count())
assert approved["status"] == "executed" and ticket_count() == 1

config = {"configurable": {"thread_id": "approval-retry"}}
graph.invoke(request, config)
retry = graph.invoke(Command(resume={"action": "approve", "approver_token": manager}), config)
print("retry same draft:", retry["ticket_id"], "tickets:", ticket_count())
assert retry["ticket_id"] == approved["ticket_id"] and ticket_count() == 1

manager_graph = build_graph(manager, checkpoint, tickets)
conflict = manager_graph.invoke({
    "query": "What is the refund window and when is account credit used?",
    "title": "Refund decision", "description": "Decide refund.", "priority": "high",
}, {"configurable": {"thread_id": "conflict-case"}})
print("conflict:", conflict["status"], "draft:", "draft" in conflict, "tickets:", ticket_count())
assert conflict["status"] == "conflict" and "draft" not in conflict and ticket_count() == 1

refusal = graph.invoke({
    "query": "When is a severity 1 incident escalated to the CISO?",
    "title": "Restricted incident", "description": "Escalate.", "priority": "critical",
}, {"configurable": {"thread_id": "refusal-case"}})
print("refusal:", refusal["status"], "draft:", "draft" in refusal, "tickets:", ticket_count())
assert refusal["status"] == "refuse" and "draft" not in refusal and ticket_count() == 1

print("agent tests passed: 6/6")
