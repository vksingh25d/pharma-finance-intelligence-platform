"""MCP server exposing Contoso R&D finance analytics as deterministic tools."""
from mcp.server.mcpserver import MCPServer

from contoso_agents.data import BUDGETS, POLICIES, TRANSACTIONS

mcp = MCPServer("contoso-finance", instructions="Read-only synthetic R&D finance analytics.")


@mcp.tool()
def budget_vs_actual(project: str) -> dict:
    """Budget, actual and variance (USD thousands) for one project."""
    if project not in BUDGETS:
        raise ValueError(f"Unknown project {project!r}")
    row = BUDGETS[project]
    variance = row["actual"] - row["budget"]
    return {
        "project": project,
        "budget_k": row["budget"],
        "actual_k": row["actual"],
        "variance_k": variance,
        "variance_pct": round(100 * variance / row["budget"], 1),
    }


@mcp.tool()
def top_cost_drivers(project: str, top_n: int = 3) -> list[dict]:
    """Largest transactions for a project."""
    rows = [t for t in TRANSACTIONS if t["project"] == project]
    return sorted(rows, key=lambda t: t["amount"], reverse=True)[:top_n]


@mcp.tool()
def over_budget_projects() -> list[dict]:
    """Projects whose variance breaches the finance policy threshold."""
    threshold = POLICIES["variance_threshold_pct"]
    results = [budget_vs_actual(p) for p in BUDGETS]
    return [r for r in results if r["variance_pct"] > threshold]


@mcp.resource("finance://policy")
def finance_policy() -> str:
    """Finance variance and approval policy."""
    return POLICIES["text"]


if __name__ == "__main__":
    mcp.run()
