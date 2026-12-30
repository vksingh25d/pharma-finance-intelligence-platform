"""In-memory index with the same query shapes as Azure AI Search (exact k-NN, BM25, RRF hybrid)."""
import math
import re
from collections import Counter

import numpy as np

from pharma_ai.models import Chunk

_TOKEN = re.compile(r"[a-z0-9][a-z0-9\-\.]*")


def _terms(text: str) -> list[str]:
    return _TOKEN.findall(text.lower())


class LocalVectorIndex:
    def __init__(self, chunks: list[Chunk], vectors: np.ndarray):
        self.chunks, self.vectors = chunks, vectors
        self.doc_terms = [Counter(_terms(c.text)) for c in chunks]
        self.avg_len = sum(sum(t.values()) for t in self.doc_terms) / max(len(chunks), 1)
        df = Counter(term for t in self.doc_terms for term in t)
        n = len(chunks)
        self.idf = {t: math.log(1 + (n - d + 0.5) / (d + 0.5)) for t, d in df.items()}

    def vector_search(self, qvec: np.ndarray, k: int = 3, where: dict | None = None) -> list[tuple[Chunk, float]]:
        scores = self.vectors @ qvec
        order = np.argsort(-scores)
        hits = [(self.chunks[i], float(scores[i])) for i in order if self._match(self.chunks[i], where)]
        return hits[:k]

    def keyword_search(self, query: str, k: int = 3, where: dict | None = None, k1: float = 1.2,
                       b: float = 0.75) -> list[tuple[Chunk, float]]:
        q = _terms(query)
        scores = []
        for c, tf in zip(self.chunks, self.doc_terms):
            length = sum(tf.values())
            s = sum(self.idf.get(t, 0) * tf[t] * (k1 + 1) / (tf[t] + k1 * (1 - b + b * length / self.avg_len))
                    for t in q if t in tf)
            scores.append(s)
        order = np.argsort(-np.array(scores))
        return [(self.chunks[i], float(scores[i])) for i in order if self._match(self.chunks[i], where)][:k]

    def hybrid_search(self, query: str, qvec: np.ndarray, k: int = 3, where: dict | None = None,
                      rrf_k: int = 60) -> list[tuple[Chunk, float]]:
        """Reciprocal Rank Fusion, the same fusion Azure AI Search uses for hybrid queries."""
        fused: dict[str, float] = {}
        by_id = {}
        for ranked in (self.vector_search(qvec, 50, where), self.keyword_search(query, 50, where)):
            for rank, (c, _) in enumerate(ranked, start=1):
                fused[c.chunk_id] = fused.get(c.chunk_id, 0) + 1 / (rrf_k + rank)
                by_id[c.chunk_id] = c
        top = sorted(fused.items(), key=lambda x: -x[1])[:k]
        return [(by_id[i], s) for i, s in top]

    @staticmethod
    def _match(c: Chunk, where: dict | None) -> bool:
        return not where or all(c.metadata.get(k) == v for k, v in where.items())
