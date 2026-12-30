"""RAG evaluation: retrieval metrics (Precision@K, Recall@K, Hit@K, MRR, NDCG@K) and generation metrics
(faithfulness, answer relevancy, context precision/recall, citation accuracy). Offline, reproducible versions of
what Azure AI Foundry evaluators (Groundedness, Relevance, Retrieval) and Ragas compute with an LLM judge."""
from __future__ import annotations

import math
import re
import statistics

from .text import sentences, tokenize


def precision_at_k(retrieved: list[str], relevant: list[str], k: int) -> float:
    return sum(1 for d in retrieved[:k] if d in relevant) / k


def recall_at_k(retrieved: list[str], relevant: list[str], k: int) -> float:
    return sum(1 for d in retrieved[:k] if d in relevant) / (len(relevant) or 1)


def hit_rate_at_k(retrieved: list[str], relevant: list[str], k: int) -> float:
    return 1.0 if any(d in relevant for d in retrieved[:k]) else 0.0


def mrr(retrieved: list[str], relevant: list[str]) -> float:
    for rank, d in enumerate(retrieved, start=1):
        if d in relevant:
            return 1.0 / rank
    return 0.0


def ndcg_at_k(retrieved: list[str], relevant: list[str], k: int) -> float:
    dcg = sum(1.0 / math.log2(i + 2) for i, d in enumerate(retrieved[:k]) if d in relevant)
    idcg = sum(1.0 / math.log2(i + 2) for i in range(min(len(relevant), k)))
    return dcg / idcg if idcg else 0.0


def _support(claim: str, evidence: str) -> float:
    c = set(tokenize(claim))
    return len(c & set(tokenize(evidence))) / (len(c) or 1)


def faithfulness(answer: str, contexts: list[str], threshold: float = 0.7) -> float:
    """Share of answer sentences supported by the retrieved context (groundedness)."""
    claims = [c for c in (re.sub(r"\[[^\]]+\]", "", s).strip() for s in sentences(answer)) if tokenize(c)]
    evidence = " ".join(contexts)
    return sum(_support(c, evidence) >= threshold for c in claims) / (len(claims) or 1)


def answer_relevancy(question: str, answer: str) -> float:
    return _support(question, answer)


def context_recall(reference: str, contexts: list[str]) -> float:
    """How much of the ground-truth answer is covered by the retrieved context."""
    return _support(reference, " ".join(contexts))


def citation_accuracy(answer: str, relevant: list[str], retrieved: list[str]) -> float:
    cited = re.findall(r"\[([A-Z]+[:\-][A-Z0-9\-]+)\]", answer)
    if not cited:
        return 0.0
    ok = [c for c in cited if c in retrieved and (c in relevant or c.startswith("SQL:"))]
    return len(ok) / len(cited)


def evaluate_pipeline(pipeline, golden: list[dict], k: int = 3) -> dict:
    rows, latencies = [], []
    for item in golden:
        res = pipeline.ask(item["question"])
        ids = [c["id"] for c in res.contexts]
        doc_ids = [i for i in ids if not i.startswith("SQL:")]
        texts = [c["text"] for c in res.contexts]
        latencies.append(res.latency_ms)
        rows.append({
            "precision@k": precision_at_k(doc_ids, item["relevant"], k),
            "recall@k": recall_at_k(doc_ids, item["relevant"], k),
            "hit@k": hit_rate_at_k(doc_ids, item["relevant"], k),
            "mrr": mrr(doc_ids, item["relevant"]),
            "ndcg@k": ndcg_at_k(doc_ids, item["relevant"], k),
            "context_recall": context_recall(item["reference"], texts),
            "faithfulness": faithfulness(res.answer, texts),
            "answer_relevancy": answer_relevancy(item["question"], res.answer),
            "citation_accuracy": citation_accuracy(res.answer, item["relevant"], ids),
        })
    summary = {m: round(statistics.mean(r[m] for r in rows), 3) for m in rows[0]}
    summary["p50_latency_ms"] = round(statistics.median(latencies), 2)
    return summary


def compare(pipelines: dict, golden: list[dict], k: int = 3) -> dict[str, dict]:
    return {name: evaluate_pipeline(p, golden, k) for name, p in pipelines.items()}
