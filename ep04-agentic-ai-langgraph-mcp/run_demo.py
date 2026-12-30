"""Episode 4 demo: ask the Contoso multi-agent platform a cross-domain question."""
import asyncio
import sys

from langgraph.types import Command

from contoso_agents.graph import build_graph
from contoso_agents.mcp_client import MCPHub

QUESTION = "Why is project Alpha over budget and what does the research evidence say?"


async def main(question: str) -> None:
    async with MCPHub() as hub:
        print("MCP tools:", await hub.tools())
        app = build_graph(hub)
        config = {"configurable": {"thread_id": "ep4-demo"}}
        state = await app.ainvoke({"question": question}, config)
        if "__interrupt__" in state:
            print("\n[INTERRUPT] human approval required:", state["__interrupt__"][0].value["reason"])
            state = await app.ainvoke(Command(resume={"approver": "finance.controller@contoso"}), config)
        print("\nTRACE")
        for step in state["trace"]:
            print("  ", step)
        print("\nREPORT\n" + state["draft"])
        print("\nApproved by:", state["approved_by"])


if __name__ == "__main__":
    asyncio.run(main(" ".join(sys.argv[1:]) or QUESTION))
