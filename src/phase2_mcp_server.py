from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import BaseModel

from phase2_tools import (
    check_policy_version as check_policy_version_tool,
    draft_ticket as draft_ticket_tool,
    search_knowledge as search_knowledge_tool,
)

mcp = MCPServer("enterprise-ai-knowledge-platform")

def _call(fn, *args):
    try:
        return fn(*args)
    except (PermissionError, ValueError) as exc:
        raise ToolError(str(exc)) from exc

class EvidenceChunk(BaseModel):
    chunk_id: str
    doc_id: str
    title: str
    access_level: str
    version: str
    status: str
    text: str

class SearchKnowledgeResult(BaseModel):
    subject: str
    role: str
    status: str
    reason: str
    conflict_groups: list[str]
    citations: list[str]
    results: list[EvidenceChunk]

class PolicyVersion(BaseModel):
    doc_id: str
    title: str
    version: str
    effective_date: str
    status: str
    supersedes: str
    access_level: str

class CheckPolicyVersionResult(BaseModel):
    subject: str
    role: str
    doc_id: str
    versions: list[PolicyVersion]

class DraftTicketResult(BaseModel):
    status: str
    subject: str
    role: str
    title: str
    description: str
    priority: str
    citations: list[str]
    idempotency_key: str
    executed: bool

@mcp.tool()
def search_knowledge(token: str, query: str, limit: int = 5) -> SearchKnowledgeResult:
    """Search permitted enterprise knowledge and return evidence, conflict, or refusal."""
    return SearchKnowledgeResult.model_validate(_call(search_knowledge_tool, token, query, limit))

@mcp.tool()
def check_policy_version(token: str, doc_id: str) -> CheckPolicyVersionResult:
    """Return permitted active and superseded versions for one policy document."""
    return CheckPolicyVersionResult.model_validate(_call(check_policy_version_tool, token, doc_id))

@mcp.tool()
def draft_ticket(token: str, title: str, description: str, priority: str, citations: list[str]) -> DraftTicketResult:
    """Create a ticket draft pending human approval. This never executes the ticket."""
    return DraftTicketResult.model_validate(_call(draft_ticket_tool, token, title, description, priority, citations))

if __name__ == "__main__":
    mcp.run()
