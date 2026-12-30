# Episode 4 — Agentic AI, LangGraph & MCP: Multi-Agent Orchestration on Azure

Series: **Enterprise GenAI & Agentic AI on Azure** · Company: **Contoso Pharma** (synthetic data only, projects Alpha–Foxtrot)

## Business use case
A finance controller asks: *"Why is project Alpha over budget and what does the research evidence say?"*
Answering it needs R&D documents, finance data, policy checks, a quality gate and a human sign-off, so the work is split across agents:

| Agent | Responsibility | Tooling |
|---|---|---|
| User Intent Agent | Detect domains + projects | Rules / Azure OpenAI |
| Supervisor | Fan out in parallel with `Send` | LangGraph |
| R&D Research Agent | Retrieve cited evidence | MCP server `contoso-rnd` |
| Finance Agent | Budget vs actual, cost drivers | MCP server `contoso-finance` |
| Compliance Agent | Apply variance / approval policy | Deterministic code |
| Report Agent | Draft cited brief | Template or Azure OpenAI |
| Critic Agent | Check citations + numbers, loop back | `Command(goto=...)` |
| Human approval | Pause with `interrupt()`, resume | Checkpointer |

## Layout
```
contoso_agents/
  data.py                  synthetic Contoso data shared across episodes
  llm.py                   AzureChatOpenAI when AZURE_OPENAI_ENDPOINT is set, else offline
  graph.py                 LangGraph StateGraph (intent -> supervisor -> agents -> critic -> HITL)
  mcp_client.py            MCP host: one client per server over stdio
  mcp_servers/rnd_server.py      tools, resource rnd://projects, prompt
  mcp_servers/finance_server.py  tools, resource finance://policy
run_demo.py               end-to-end run with interrupt + resume
tests/test_platform.py    unit + stdio MCP integration tests
```

## Run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -v          # 6 tests
python run_demo.py           # offline; set .env values to use Azure OpenAI
```
Tested with Python 3.12, langgraph 1.3.6, mcp 2.4.1 (MCP Python SDK v2 renamed `FastMCP` to `MCPServer`).

## Production on Azure
MCP servers run as Azure Container Apps (streamable HTTP), fronted by Azure API Management as the MCP gateway with Microsoft Entra ID OAuth; the graph runs in Container Apps with a durable checkpointer (Azure Database for PostgreSQL or Cosmos DB); secrets in Key Vault; traces to Application Insights via OpenTelemetry. Retrieval swaps the keyword search for Azure AI Search hybrid + semantic ranking (Episode 3).
