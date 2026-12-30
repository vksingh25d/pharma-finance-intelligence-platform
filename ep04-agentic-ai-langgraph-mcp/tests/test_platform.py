import asyncio

from langgraph.types import Command

from contoso_agents.graph import build_graph, intent_agent
from contoso_agents.mcp_client import MCPHub
from contoso_agents.mcp_servers import finance_server, rnd_server


def test_budget_variance_is_computed():
    row = finance_server.budget_vs_actual("Alpha")
    assert row["variance_k"] == 950 and row["variance_pct"] == 22.6


def test_over_budget_uses_policy_threshold():
    assert {r["project"] for r in finance_server.over_budget_projects()} == {"Alpha", "Foxtrot"}


def test_research_search_filters_by_project():
    docs = rnd_server.search_research("enrolment", project="Alpha")
    assert docs and all(d["project"] == "Alpha" for d in docs)


def test_intent_routes_cross_domain_question():
    out = intent_agent({"question": "Why is Alpha over budget per the research?"})
    assert out["domains"] == ["rnd", "finance"] and out["projects"] == ["Alpha"]


class FakeHub:
    """Calls the server functions directly so graph tests need no subprocesses."""

    async def call(self, server, tool, **kwargs):
        module = rnd_server if server == "rnd" else finance_server
        return getattr(module, tool)(**kwargs)


def test_graph_interrupts_for_approval_then_resumes():
    app = build_graph(FakeHub())
    config = {"configurable": {"thread_id": "t1"}}

    async def run():
        first = await app.ainvoke({"question": "Why is Alpha over budget and what does research say?"}, config)
        assert "__interrupt__" in first
        return await app.ainvoke(Command(resume={"approver": "qa"}), config)

    final = asyncio.run(run())
    assert final["approved_by"] == "qa"
    assert "[RD-001]" in final["draft"] and "$5150k" in final["draft"]
    assert final["critique"] == "pass"


def test_mcp_servers_over_stdio():
    async def run():
        async with MCPHub() as hub:
            tools = await hub.tools()
            row = await hub.call("finance", "budget_vs_actual", project="Foxtrot")
            return tools, row

    tools, row = asyncio.run(run())
    assert "search_research" in tools["rnd"] and "budget_vs_actual" in tools["finance"]
    assert row["variance_pct"] == 37.8
