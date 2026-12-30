"""Retrievers: dense vector, BM25 keyword, hybrid (Reciprocal Rank Fusion), reranker, and Azure AI Search."""
from __future__ import annotations

import math
from collections import Counter

import numpy as np

from .config import Settings
from .data import Document
from .text import tokenize


def as_hit(doc: Document, score: float) -> dict:
    return {"id": doc.id, "title": doc.title, "domain": doc.domain, "text": doc.text, "score": round(float(score), 4)}


class VectorRetriever:
    """Dense retrieval: cosine similarity between query and chunk embeddings."""

    def __init__(self, docs: list[Document], embedder):
        self.docs, self.embedder = docs, embedder
        self.matrix = embedder.embed([f"{d.title}. {d.text}" for d in docs])

    def search(self, query: str, k: int = 3) -> list[dict]:
        q = self.embedder.embed([query])[0]
        sims = self.matrix @ q / (np.linalg.norm(self.matrix, axis=1) * (np.linalg.norm(q) or 1.0) + 1e-9)
        order = np.argsort(-sims)[:k]
        return [as_hit(self.docs[i], sims[i]) for i in order]


class BM25Retriever:
    """Sparse keyword retrieval (Okapi BM25) - exact terms like CC-410, CT-2041, PX-101."""

    def __init__(self, docs: list[Document], k1: float = 1.5, b: float = 0.75):
        self.docs, self.k1, self.b = docs, k1, b
        self.tokens = [tokenize(f"{d.title} {d.text}") for d in docs]
        self.avgdl = sum(map(len, self.tokens)) / len(self.tokens)
        df = Counter(t for toks in self.tokens for t in set(toks))
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def score(self, query: str, i: int) -> float:
        tf, dl = Counter(self.tokens[i]), len(self.tokens[i])
        s = 0.0
        for t in tokenize(query):
            if t in tf:
                s += self.idf[t] * tf[t] * (self.k1 + 1) / (tf[t] + self.k1 * (1 - self.b + self.b * dl / self.avgdl))
        return s

    def search(self, query: str, k: int = 3) -> list[dict]:
        scores = [(self.score(query, i), i) for i in range(len(self.docs))]
        scores.sort(reverse=True)
        return [as_hit(self.docs[i], s) for s, i in scores[:k]]


def reciprocal_rank_fusion(result_lists: list[list[dict]], k: int = 60, top: int = 3) -> list[dict]:
    """RRF: score(d) = sum(1 / (k + rank)). The same fusion Azure AI Search uses for hybrid queries."""
    fused: dict[str, float] = {}
    by_id: dict[str, dict] = {}
    for results in result_lists:
        for rank, hit in enumerate(results, start=1):
            fused[hit["id"]] = fused.get(hit["id"], 0.0) + 1.0 / (k + rank)
            by_id.setdefault(hit["id"], hit)
    ranked = sorted(fused, key=fused.get, reverse=True)[:top]
    return [{**by_id[i], "score": round(fused[i], 4)} for i in ranked]


class HybridRetriever:
    def __init__(self, vector: VectorRetriever, keyword: BM25Retriever, candidates: int = 8):
        self.vector, self.keyword, self.candidates = vector, keyword, candidates

    def search(self, query: str, k: int = 3) -> list[dict]:
        return reciprocal_rank_fusion([self.vector.search(query, self.candidates),
                                       self.keyword.search(query, self.candidates)], top=k)


class LexicalReranker:
    """Cross-encoder stand-in: rescores (query, passage) pairs on term coverage.
    In Azure this step is the AI Search semantic ranker (L2 reranking)."""

    def rerank(self, query: str, hits: list[dict], k: int = 3) -> list[dict]:
        q = set(tokenize(query))
        def coverage(h):
            toks = set(tokenize(h["title"] + " " + h["text"]))
            return len(q & toks) / (len(q) or 1)
        rescored = [{**h, "score": round(0.7 * coverage(h) + 0.3 * h["score"], 4)} for h in hits]
        return sorted(rescored, key=lambda h: h["score"], reverse=True)[:k]


class AzureAISearchRetriever:
    """Hybrid (BM25 + vector, fused with RRF) + semantic ranker query against Azure AI Search."""

    def __init__(self, settings: Settings, embedder):
        from azure.identity import DefaultAzureCredential
        from azure.search.documents import SearchClient

        self.client = SearchClient(settings.azure_search_endpoint, settings.azure_search_index,
                                   DefaultAzureCredential())
        self.embedder, self.semantic_config = embedder, settings.semantic_config

    def search(self, query: str, k: int = 3) -> list[dict]:
        from azure.search.documents.models import VectorizedQuery

        vector = self.embedder.embed([query])[0].tolist()
        results = self.client.search(
            search_text=query,
            vector_queries=[VectorizedQuery(vector=vector, k_nearest_neighbors=50, fields="content_vector")],
            query_type="semantic", semantic_configuration_name=self.semantic_config,
            select=["id", "title", "domain", "content"], top=k)
        return [{"id": r["id"], "title": r["title"], "domain": r["domain"], "text": r["content"],
                 "score": r.get("@search.reranker_score") or r["@search.score"]} for r in results]
