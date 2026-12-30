"""End-to-end Episode 2 pipeline on the synthetic Contoso Pharma corpus."""
import json
import time
from pathlib import Path

from pharma_ai.chunking.strategies import count_tokens
from pharma_ai.config import settings
from pharma_ai.embeddings.embedder import get_embedder
from pharma_ai.ingestion.loaders import load_documents
from pharma_ai.pipeline import embed_text, structure_aware
from pharma_ai.search.local_index import LocalVectorIndex

ROOT = Path(__file__).resolve().parents[1]
QUERIES = [
    ("What was the month 6 assay for batch B-102?", None),
    ("Who approves a 100,000 GBP purchase order?", None),
    ("How much did Project Alpha actually spend?", {"domain": "Finance"}),
]

t0 = time.perf_counter()
docs = load_documents(ROOT / "data" / "raw")
print(f"[1/4] Loaded {len(docs)} documents")
for d in docs:
    print(f"      {d.metadata['source']:<42}{d.metadata['domain']:<9}{count_tokens(d.text):>5} tokens")

chunks = [c for d in docs for c in structure_aware(d)]
print(f"[2/4] Created {len(chunks)} structure-aware chunks")

embedder = get_embedder()
vectors = embedder.embed([embed_text(c) for c in chunks])
print(f"[3/4] Embedded {vectors.shape[0]} chunks -> {vectors.shape[1]} dimensions")

if settings.use_azure:
    from pharma_ai.search.azure_index import AzureSearchStore
    store = AzureSearchStore(vectors.shape[1])
    print(f"[4/4] Uploaded {store.upload(chunks, vectors)} docs to Azure AI Search index '{settings.search_index}'")
    for q, where in QUERIES:
        flt = f"domain eq '{where['domain']}'" if where else None
        for hit in store.hybrid_search(q, embedder.embed([q])[0], k=1, filter_expr=flt):
            print(f"\nQ: {q}\n   -> {hit['source']}  score={hit['score']:.4f}\n   {hit['content'][:160]}")
else:
    index = LocalVectorIndex(chunks, vectors)
    print("[4/4] Built local vector index (set AZURE_* variables to use Azure AI Search)")
    for q, where in QUERIES:
        qvec = embedder.embed([q])[0]
        hits = index.hybrid_search(q, qvec, k=1, where=where)
        c, score = hits[0]
        snippet = " ".join(c.text.split())[:100]
        mode = f"hybrid RRF + filter {where}" if where else "hybrid RRF"
        print(f"\nQ: {q}\n   -> {c.metadata['source']} [{mode}] score={score:.4f}\n   {snippet}")

out = ROOT / "outputs" / "chunks.jsonl"
out.write_text("\n".join(json.dumps({"id": c.chunk_id, "text": c.text, **c.metadata}) for c in chunks))
print(f"\nDone in {time.perf_counter() - t0:.1f}s - chunks written to outputs/chunks.jsonl")
