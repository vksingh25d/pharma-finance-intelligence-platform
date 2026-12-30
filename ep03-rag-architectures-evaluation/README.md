# Episode 3 – Complete RAG Architectures & RAG Evaluation on Azure

Part of the **Enterprise GenAI & Agentic AI on Azure** series. Builds the **RAG Retrieval Agent** for the fictional
**Contoso Pharma R&D + Finance Intelligence Platform** (100% synthetic data).

## What's inside
| Module | Purpose |
|---|---|
| `pharmafin_rag/data.py` | Synthetic Contoso corpus (R&D, clinical, finance, policy) + golden evaluation set + budget table |
| `pharmafin_rag/providers.py` | Azure OpenAI embeddings/chat via Entra ID, plus deterministic offline fallback |
| `pharmafin_rag/retrievers.py` | Vector, BM25, Reciprocal Rank Fusion, reranker, Azure AI Search hybrid + semantic query |
| `pharmafin_rag/pipelines.py` | **Basic, Advanced, Hybrid, Graph, Agentic** RAG with a shared `RagResult` contract |
| `pharmafin_rag/evaluation.py` | Precision@K, Recall@K, Hit@K, MRR, NDCG@K, context recall, faithfulness, relevancy, citation accuracy |
| `pharmafin_rag/dashboard.py` | Comparative evaluation chart |
| `azure/create_index.py` | Azure AI Search index (HNSW vectors + semantic config) and upload |
| `azure/foundry_eval.py` | Azure AI Foundry evaluators (Groundedness, Relevance, Retrieval, F1) |

## Run locally (no Azure needed)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pharmafin_rag.cli ask --pipeline agentic "Does Project Alpha need a variance justification under the overrun policy?"
python -m pharmafin_rag.cli evaluate
python -m pharmafin_rag.dashboard rag_dashboard.png
python -m pytest -q
```

## Run on Azure
```bash
cp .env.example .env   # fill in endpoints, then export the variables
az login               # Entra ID auth (DefaultAzureCredential), no API keys
python azure/create_index.py
RAG_MODE=azure python -m pharmafin_rag.cli ask --pipeline hybrid "What is the budget variance for Project Alpha?"
python azure/foundry_eval.py --pipeline agentic
```
Required roles: *Cognitive Services OpenAI User* on Azure OpenAI, *Search Index Data Contributor* and
*Search Service Contributor* on Azure AI Search. The semantic ranker must be enabled on the search service.

## Notes
- Offline mode uses a hashed bag-of-words embedder and an extractive answerer so results are reproducible; Azure mode
  swaps in Azure OpenAI models through the same interfaces.
- The assistant supports people; it does not replace formal regulatory or financial approvals.
