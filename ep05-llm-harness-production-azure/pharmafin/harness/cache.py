from __future__ import annotations

import hashlib
import json
import math
import re
import time
from collections import Counter


class ResponseCache:
    """Exact-match cache keyed on (model, prompt version, messages). Use Azure Cache for Redis in production."""

    def __init__(self, ttl_seconds: float = 3600):
        self.ttl, self._store = ttl_seconds, {}
        self.hits = self.misses = 0

    @staticmethod
    def key(model: str, prompt_version: str, messages: list[dict]) -> str:
        raw = json.dumps([model, prompt_version, messages], sort_keys=True)
        return hashlib.sha256(raw.encode()).hexdigest()

    def get(self, key: str):
        item = self._store.get(key)
        if item and time.monotonic() - item[0] < self.ttl:
            self.hits += 1
            return item[1]
        self.misses += 1
        return None

    def put(self, key: str, value) -> None:
        self._store[key] = (time.monotonic(), value)


def _vector(text: str) -> Counter:
    return Counter(re.findall(r"[a-z0-9]+", text.lower()))


def cosine(a: Counter, b: Counter) -> float:
    dot = sum(a[t] * b[t] for t in a)
    norm = math.sqrt(sum(v * v for v in a.values())) * math.sqrt(sum(v * v for v in b.values()))
    return dot / norm if norm else 0.0


class SemanticCache:
    """Returns a cached answer when a new question is similar enough to an old one.

    Bag-of-words cosine keeps the demo offline; production uses Azure OpenAI embeddings
    with a vector index (Azure AI Search or Redis) and the same threshold logic.
    """

    def __init__(self, threshold: float = 0.9):
        self.threshold, self.entries = threshold, []

    def lookup(self, question: str, tenant: str):
        q = _vector(question)
        best = max(((cosine(q, v), ans) for t, v, ans in self.entries if t == tenant),
                   default=(0.0, None), key=lambda x: x[0])
        return best[1] if best[0] >= self.threshold else None

    def store(self, question: str, tenant: str, answer) -> None:
        self.entries.append((tenant, _vector(question), answer))
