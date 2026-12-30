# Contoso Pharma R&D + Finance Intelligence Platform — Episode 2

Knowledge layer of the *Enterprise GenAI & Agentic AI on Azure* series: document processing, chunking,
embeddings and Azure AI Search vector indexing. All data is synthetic.

## Structure
```
data/generate_synthetic_data.py   # PDF, DOCX, XLSX, MD, TXT for Projects Alpha-Foxtrot
src/pharma_ai/ingestion/loaders.py      # PDF / Word / Excel / Markdown loaders + metadata
src/pharma_ai/chunking/strategies.py    # fixed, sliding, token, sentence, recursive, markdown,
                                        # table, semantic, parent-child, contextual
src/pharma_ai/embeddings/embedder.py    # Azure OpenAI (Entra ID, batching, 429 retry) + local MiniLM
src/pharma_ai/search/azure_index.py     # Azure AI Search index (HNSW, filters, semantic) + hybrid query
src/pharma_ai/search/local_index.py     # offline index: k-NN, BM25, RRF hybrid
src/pharma_ai/pipeline.py               # structure-aware chunking, re-embedding check
scripts/embeddings_demo.py              # similarity metrics demo
scripts/compare_chunking.py             # 9 strategies x 15 golden questions (hit@1, hit@3, MRR@5)
scripts/run_pipeline.py                 # load -> chunk -> embed -> index -> query
tests/test_episode2.py
```

## Run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python data/generate_synthetic_data.py
export PYTHONPATH=src
python scripts/embeddings_demo.py
python scripts/compare_chunking.py
python scripts/run_pipeline.py
python -m pytest -q
```
Without Azure variables everything runs offline with `sentence-transformers/all-MiniLM-L6-v2`.

## Azure mode
Copy `.env.example` to `.env`, set `AZURE_OPENAI_ENDPOINT` and `AZURE_SEARCH_ENDPOINT`, then `az login`.
Auth uses `DefaultAzureCredential` (managed identity in Azure), so no keys are stored. Required roles:
*Cognitive Services OpenAI User* on Azure OpenAI and *Search Index Data Contributor* + *Search Service Contributor*
on Azure AI Search. `run_pipeline.py` then creates the index and uploads vectors.

## Results (local MiniLM, 15 golden questions)
| Strategy | Chunks | hit@1 | hit@3 | MRR@5 |
|---|---|---|---|---|
| Parent-child | 54 | 0.73 | 0.93 | 0.82 |
| Recursive 128 | 21 | 0.67 | 0.93 | 0.78 |
| Markdown header | 28 | 0.73 | 0.80 | 0.78 |
| Token 128/16 | 20 | 0.60 | 0.87 | 0.74 |
| Sliding 400/100 | 26 | 0.60 | 0.80 | 0.72 |
| Semantic | 16 | 0.47 | 0.93 | 0.67 |
| Structure+context | 29 | 0.47 | 0.87 | 0.66 |
| Fixed 400 chars | 21 | 0.53 | 0.80 | 0.64 |
| Sentence 128 | 15 | 0.47 | 0.73 | 0.62 |
