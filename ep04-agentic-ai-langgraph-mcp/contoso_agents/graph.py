"""Contoso Pharma multi-agent supervisor built with LangGraph and MCP tools."""
import operator
from typing import Annotated, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, Send, interrupt

from contoso_agents.data import POLICIES, PROJECTS
from contoso_agents.llm import get_llm

MAX_REVISIONS = 2


class PlatformState(TypedDict, total=False):
    question: str
    domains: list[str]
    projects: list[str]
    evidence: Annotated[list[dict], operator.add]
    finance: Annotated[list[dict], operator.add]
    compliance: list[str]
    needs_approval: bool
    draft: str
    critique: str
    revisions: int
    approved_by: str
    trace: Annotated[list[str], operator.add]


def intent_agent(state: PlatformState) -> dict:
    """User Intent Agent: decide which domains and projects the question touches."""
    q = state["question"].lower()
    projects = [p for p in PROJECTS if p.lower() in q] or list(PROJECTS)
    domains = []
    if any(w in q for w in ("research", "trial", "enrol", "evidence", "why", "efficacy")):
        domains.append("rnd")
    if any(w in q for w in ("budget", "cost", "spend", "variance", "invoice", "over")):
        domains.append("finance")
    domains = domains or ["rnd"]
    return {"domains": domains, "projects": projects, "revisions": 0,
            "trace": [f"intent -> domains={domains} projects={projects}"]}


def supervisor_route(state: PlatformState) -> list[Send]:
    """Supervisor: fan out to specialist agents in parallel with Send."""
    targets = {"rnd": "rnd_agent", "finance": "finance_agent"}
    return [Send(targets[d], state) for d in state["domains"]]


def build_graph(hub, checkpointer=None):
    """Wire agents into a StateGraph. `hub` is an MCPHub (or any object with async call())."""
    llm = get_llm()

    async def rnd_agent(state: PlatformState) -> dict:
        evidence = []
        for project in state["projects"]:
            evidence += await hub.call("rnd", "search_research", query=state["question"], project=project)
        return {"evidence": evidence, "trace": [f"rnd_agent -> {len(evidence)} docs via MCP contoso-rnd"]}

    async def finance_agent(state: PlatformState) -> dict:
        rows = []
        for project in state["projects"]:
            row = await hub.call("finance", "budget_vs_actual", project=project)
            row["drivers"] = await hub.call("finance", "top_cost_drivers", project=project)
            rows.append(row)
        return {"finance": rows, "trace": [f"finance_agent -> {len(rows)} projects via MCP contoso-finance"]}

    def compliance_agent(state: PlatformState) -> dict:
        notes, needs_approval = [], False
        for row in state.get("finance", []):
            if row["variance_pct"] > POLICIES["variance_threshold_pct"]:
                notes.append(f"{row['project']} variance {row['variance_pct']}% exceeds policy; explanation required")
            if any(d["amount"] > POLICIES["approval_required_above_k"] for d in row["drivers"]):
                needs_approval = True
                notes.append(f"{row['project']} has spend above ${POLICIES['approval_required_above_k']}k; finance approval needed")
        return {"compliance": notes, "needs_approval": needs_approval,
                "trace": [f"compliance_agent -> {len(notes)} policy notes"]}

    async def report_agent(state: PlatformState) -> dict:
        lines = [f"Question: {state['question']}"]
        for row in state.get("finance", []):
            top = row["drivers"][0] if row["drivers"] else None
            driver = f"; top driver {top['category']} ${top['amount']}k [{top['id']}]" if top else ""
            lines.append(f"- {row['project']}: actual ${row['actual_k']}k vs budget ${row['budget_k']}k "
                         f"({row['variance_pct']:+}%){driver}")
        for doc in state.get("evidence", []):
            lines.append(f"- Evidence [{doc['id']}]: {doc['text']}")
        lines += [f"- Compliance: {n}" for n in state.get("compliance", [])]
        draft = "\n".join(lines)
        if llm is not None:
            reply = await llm.ainvoke(f"Rewrite as an executive brief, keep every [ID] citation:\n{draft}")
            draft = reply.content
        return {"draft": draft, "revisions": state.get("revisions", 0) + 1,
                "trace": [f"report_agent -> draft v{state.get('revisions', 0) + 1}"]}

    def critic_agent(state: PlatformState) -> Command:
        cited = all(f"[{d['id']}]" in state["draft"] for d in state.get("evidence", []))
        grounded = all(f"${r['actual_k']}k" in state["draft"] for r in state.get("finance", []))
        if (cited and grounded) or state["revisions"] >= MAX_REVISIONS:
            return Command(goto="human_approval", update={"critique": "pass", "trace": ["critic_agent -> pass"]})
        return Command(goto="report_agent", update={"critique": "missing citations or numbers",
                                                    "trace": ["critic_agent -> revise"]})

    def human_approval(state: PlatformState) -> dict:
        if not state.get("needs_approval"):
            return {"approved_by": "auto (no policy trigger)", "trace": ["human_approval -> skipped"]}
        decision = interrupt({"draft": state["draft"], "reason": state["compliance"]})
        return {"approved_by": decision["approver"], "trace": [f"human_approval -> approved by {decision['approver']}"]}

    graph = StateGraph(PlatformState)
    graph.add_node("intent_agent", intent_agent)
    graph.add_node("rnd_agent", rnd_agent)
    graph.add_node("finance_agent", finance_agent)
    graph.add_node("compliance_agent", compliance_agent)
    graph.add_node("report_agent", report_agent)
    graph.add_node("critic_agent", critic_agent, destinations=("report_agent", "human_approval"))
    graph.add_node("human_approval", human_approval)
    graph.add_edge(START, "intent_agent")
    graph.add_conditional_edges("intent_agent", supervisor_route, ["rnd_agent", "finance_agent"])
    graph.add_edge("rnd_agent", "compliance_agent")
    graph.add_edge("finance_agent", "compliance_agent")
    graph.add_edge("compliance_agent", "report_agent")
    graph.add_edge("report_agent", "critic_agent")
    graph.add_edge("human_approval", END)
    return graph.compile(checkpointer=checkpointer or InMemorySaver())
