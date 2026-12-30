# Pharma R&D + Finance Intelligence Platform

Companion code for the YouTube series **Enterprise GenAI & Agentic AI on Azure** by Vikas K. Singh.

One enterprise application for the fictional company **Contoso Pharma** grows episode by episode: classic ML,
document processing and embeddings, RAG, multi-agent orchestration, and finally a production-grade LLM harness on
Microsoft Azure.

> All data is synthetic (fictional company "Contoso Pharma", projects Alpha–Foxtrot). No real company, patient or
> financial data is used.

## Episodes

| # | Folder | Topic | Highlights |
|---|---|---|---|
| 1 | [`ep01-ai-fundamentals-azure-architecture`](ep01-ai-fundamentals-azure-architecture) | From business problem to AI architecture | Synthetic data, overrun-risk and intent classifiers (scikit-learn), FastAPI inference, Azure OpenAI with Entra ID, Azure reference architecture |
| 2 | [`ep02-chunking-embeddings-azure-ai-search`](ep02-chunking-embeddings-azure-ai-search) | Document processing, chunking, embeddings, Azure AI Search | PDF/Word/Excel loaders, 10 chunking strategies benchmarked, embeddings, HNSW vector index, hybrid search with RRF |
| 3 | [`ep03-rag-architectures-evaluation`](ep03-rag-architectures-evaluation) | Complete RAG architectures and RAG evaluation | Basic, advanced, hybrid, graph and agentic RAG; retrieval and generation metrics; Azure AI Foundry evaluators |
| 4 | [`ep04-agentic-ai-langgraph-mcp`](ep04-agentic-ai-langgraph-mcp) | Agentic AI, LangGraph and MCP | Supervisor + specialist agents, critic loop, human-in-the-loop with `interrupt()`, two MCP servers |
| 5 | [`ep05-llm-harness-production-azure`](ep05-llm-harness-production-azure) | LLM harness, P95/P99 performance, security, Azure production | Resilient LLM harness, benchmarks and load tests, guardrails, ABAC, Bicep, CI/CD with a performance gate |

Each episode folder is self-contained, with its own `README.md`, dependencies, tests and run instructions.

## Repository layout

```
epNN-<topic>/
  README.md          episode guide: what is inside, how to run it, results
  <package>/ src/    Python source for the episode
  tests/             pytest suite (runs offline, no Azure access needed)
  docs/diagrams/     architecture diagrams (.drawio editable + .png)   [Ep 1, 2]
  video/             scripts that generate the episode video, thumbnail and YouTube metadata
  video/dist/        published YouTube metadata, chapters, subtitles (.srt) and thumbnail
```

The rendered MP4 videos are not stored in the repository.

## Quick start

```bash
git clone https://github.com/vksingh25d/pharma-finance-intelligence-platform.git
cd pharma-finance-intelligence-platform/ep03-rag-architectures-evaluation   # pick any episode
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
```

Every episode runs fully offline by default. To use Azure OpenAI, Azure AI Search or Azure AI Foundry, copy the
episode's `.env.example` to `.env`, fill in your endpoints and sign in with `az login`. Authentication uses
Microsoft Entra ID (`DefaultAzureCredential` / managed identity); no API keys are stored.

## Tech stack

Python 3.11+, scikit-learn, FastAPI, Azure OpenAI, Azure AI Search, Azure AI Document Intelligence, Azure AI Foundry,
LangGraph, Model Context Protocol (MCP), Locust, Bicep, Azure Container Apps, API Management, Key Vault,
Application Insights, GitHub Actions.

## Disclaimer

This is educational material. The platform supports experts with evidence; it does not replace formal regulatory,
quality, legal or finance approvals.
