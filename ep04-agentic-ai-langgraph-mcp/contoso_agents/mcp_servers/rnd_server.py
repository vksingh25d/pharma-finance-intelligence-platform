"""MCP server exposing Contoso R&D knowledge: tools, a resource and a prompt."""
from mcp.server.mcpserver import MCPServer

from contoso_agents.data import PROJECTS, RESEARCH_DOCS

mcp = MCPServer("contoso-rnd", instructions="Read-only access to synthetic Contoso Pharma R&D documents.")


@mcp.tool()
def search_research(query: str, project: str | None = None, top_k: int = 3) -> list[dict]:
    """Keyword search over R&D documents (Episode 3 swaps this for Azure AI Search hybrid retrieval)."""
    terms = {t.lower() for t in query.split() if len(t) > 2}
    scored = []
    for doc in RESEARCH_DOCS:
        if project and doc["project"].lower() != project.lower():
            continue
        haystack = f"{doc['title']} {doc['text']}".lower()
        score = sum(term in haystack for term in terms) + (2 if project else 0)
        if score:
            scored.append((score, doc))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [doc for _, doc in scored[:top_k]]


@mcp.tool()
def get_project(project: str) -> dict:
    """Return therapy area, phase and cost center for a project."""
    if project not in PROJECTS:
        raise ValueError(f"Unknown project {project!r}")
    return {"project": project, **PROJECTS[project]}


@mcp.resource("rnd://projects")
def list_projects() -> str:
    """Catalogue of active R&D projects."""
    return ", ".join(f"{name} ({info['phase']})" for name, info in PROJECTS.items())


@mcp.prompt()
def research_summary(project: str) -> str:
    """Reusable prompt template for a cited research summary."""
    return f"Summarise the latest R&D evidence for project {project}. Cite document ids and flag risks."


if __name__ == "__main__":
    mcp.run()
