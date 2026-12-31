import asyncio
import os
import sys

os.environ.setdefault("PHASE2_AUTH_SECRET", "local-dev-only-change-me")
sys.path.insert(0, "src")

from mcp import Client
from phase2_auth import create_token
from phase2_mcp_server import mcp

async def main():
    employee = create_token("demo-employee", "employee")
    async with Client(mcp) as client:
        tools = await client.list_tools()
        names = sorted(tool.name for tool in tools.tools)
        print("tools:", names)
        assert names == ["check_policy_version", "draft_ticket", "search_knowledge"]

        search = await client.call_tool(
            "search_knowledge",
            {"token": employee, "query": "How many days can employees work remotely?", "limit": 5},
        )
        print("search is_error:", search.is_error)
        print("search structured:", search.structured_content)
        assert not search.is_error
        assert search.structured_content["citations"][0] == "HR-102-C1"

        draft = await client.call_tool(
            "draft_ticket",
            {
                "token": employee,
                "title": "Review remote work exception",
                "description": "Employee asks whether a full remote week is allowed.",
                "priority": "medium",
                "citations": ["HR-102-C1"],
            },
        )
        print("draft structured:", draft.structured_content)
        assert draft.structured_content["status"] == "pending_approval"
        assert draft.structured_content["executed"] is False

        forbidden = await client.call_tool(
            "check_policy_version",
            {"token": employee, "doc_id": "IT-104"},
        )
        print("forbidden is_error:", forbidden.is_error)
        print("forbidden content:", forbidden.content)
        assert forbidden.is_error

    print("MCP tests passed: 4/4")

asyncio.run(main())
