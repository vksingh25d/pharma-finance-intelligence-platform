import pytest

from pharmafin_rag.data import DOCUMENTS, GOLDEN_SET
from pharmafin_rag.evaluation import (compare, faithfulness, hit_rate_at_k, mrr, ndcg_at_k, precision_at_k,
                                      recall_at_k)
from pharmafin_rag.pipelines import PIPELINES, AgenticRAG, build_pipeline
from pharmafin_rag.providers import LocalExtractiveChat, LocalHashEmbedder
from pharmafin_rag.retrievers import BM25Retriever, reciprocal_rank_fusion


@pytest.fixture(scope="module")
def providers():
    return LocalHashEmbedder(), LocalExtractiveChat()


def test_retrieval_metrics():
    retrieved, relevant = ["A", "B", "C"], ["B", "D"]
    assert precision_at_k(retrieved, relevant, 3) == pytest.approx(1 / 3)
    assert recall_at_k(retrieved, relevant, 3) == 0.5
    assert hit_rate_at_k(retrieved, relevant, 1) == 0.0
    assert mrr(retrieved, relevant) == 0.5
    assert 0 < ndcg_at_k(retrieved, relevant, 3) < 1


def test_rrf_rewards_agreement():
    a = [{"id": "X"}, {"id": "Y"}]
    b = [{"id": "Y"}, {"id": "Z"}]
    assert reciprocal_rank_fusion([a, b], top=1)[0]["id"] == "Y"


def test_bm25_exact_identifier():
    assert BM25Retriever(DOCUMENTS).search("cost centre CC-410", 1)[0]["id"] in {"FIN-001", "FIN-003"}


@pytest.mark.parametrize("name", list(PIPELINES))
def test_every_pipeline_answers_with_citations(providers, name):
    res = build_pipeline(name, *providers).ask("What is the budget variance for Project Alpha?")
    assert "FIN-001" in [c["id"] for c in res.contexts] or any(c["id"].startswith("SQL:") for c in res.contexts)
    assert "[" in res.answer and res.trace


def test_agentic_routes_policy_and_finance(providers):
    assert set(AgenticRAG.route("Does Project Alpha need a variance justification")) >= {"policy_search",
                                                                                          "finance_search"}


def test_answers_are_grounded(providers):
    res = build_pipeline("advanced", *providers).ask("Why is Project Bravo under budget?")
    assert faithfulness(res.answer, [c["text"] for c in res.contexts]) == 1.0


def test_advanced_beats_basic_on_golden_set(providers):
    results = compare({n: build_pipeline(n, *providers) for n in ("basic", "advanced")}, GOLDEN_SET)
    assert results["advanced"]["recall@k"] >= results["basic"]["recall@k"]
    assert results["advanced"]["mrr"] > results["basic"]["mrr"]
