import os
import sqlite3
from pathlib import Path
from typing import TypedDict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from phase2_auth import verify_token
from phase2_tools import _audit, draft_ticket, search_knowledge

class AgentState(TypedDict, total=False):
    query: str
    title: str
    description: str
    priority: str
    evidence_status: str
    citations: list[str]
    draft: dict
    approval: dict
    status: str
    ticket_id: str
    executed: bool

def build_graph(requester_token: str, checkpoint_path: str, ticket_db_path: str):
    Path(checkpoint_path).parent.mkdir(parents=True, exist_ok=True)
    Path(ticket_db_path).parent.mkdir(parents=True, exist_ok=True)

    def search(state: AgentState):
        result = search_knowledge(requester_token, state["query"], limit=5)
        return {
            "evidence_status": result["status"],
            "citations": result["citations"],
            "status": result["status"],
            "executed": False,
        }

    def route_after_search(state: AgentState):
        return "draft" if state["evidence_status"] == "answer_ready" else END

    def draft(state: AgentState):
        result = draft_ticket(
            requester_token,
            state["title"],
            state["description"],
            state["priority"],
            state["citations"][:1],
        )
        return {"draft": result, "status": "pending_approval", "executed": False}

    def approval(state: AgentState):
        decision = interrupt({
            "action": "approve_ticket_draft",
            "draft": state["draft"],
            "question": "Approve, edit, or reject this ticket draft?",
        })
        try:
            approver = verify_token(decision.get("approver_token", ""))
        except Exception:
            approver = {"sub": "unknown", "role": "unknown"}
        allowed = (
            decision.get("action") == "approve"
            and approver["role"] in {"manager", "admin"}
            and approver["sub"] != state["draft"]["subject"]
        )
        approval_record = {
            "action": decision.get("action", "reject"),
            "approver_subject": approver["sub"],
            "approver_role": approver["role"],
            "allowed": allowed,
        }
        _audit(
            approver["sub"], approver["role"], "approve_ticket_draft",
            "approved" if allowed else "denied",
            state["draft"]["idempotency_key"],
        )
        return {
            "approval": approval_record,
            "status": "approved" if allowed else "approval_denied",
        }

    def route_after_approval(state: AgentState):
        return "execute" if state["approval"]["allowed"] else END

    def execute(state: AgentState):
        draft_data = state["draft"]
        ticket_id = "TICKET-" + draft_data["idempotency_key"][:12].upper()
        with sqlite3.connect(ticket_db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS tickets (
                    idempotency_key TEXT PRIMARY KEY,
                    ticket_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    citations TEXT NOT NULL,
                    requester TEXT NOT NULL,
                    approver TEXT NOT NULL
                )
            """)
            conn.execute("""
                INSERT OR IGNORE INTO tickets VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                draft_data["idempotency_key"], ticket_id, draft_data["title"],
                draft_data["description"], draft_data["priority"],
                ",".join(draft_data["citations"]), draft_data["subject"],
                state["approval"]["approver_subject"],
            ))
        _audit(
            state["approval"]["approver_subject"], state["approval"]["approver_role"],
            "execute_ticket", "executed", draft_data["idempotency_key"],
        )
        return {"status": "executed", "ticket_id": ticket_id, "executed": True}

    builder = StateGraph(AgentState)
    builder.add_node("search", search)
    builder.add_node("draft", draft)
    builder.add_node("approval", approval)
    builder.add_node("execute", execute)
    builder.add_edge(START, "search")
    builder.add_conditional_edges("search", route_after_search, ["draft", END])
    builder.add_edge("draft", "approval")
    builder.add_conditional_edges("approval", route_after_approval, ["execute", END])
    builder.add_edge("execute", END)

    conn = sqlite3.connect(checkpoint_path, check_same_thread=False)
    return builder.compile(checkpointer=SqliteSaver(conn))
