"""Five RAG architectures over one Contoso Pharma knowledge base, each building on the previous one."""
from __future__ import annotations

import re
import time
from dataclasses import dataclass, field

import networkx as nx

from .data import BUDGETS, DOCUMENTS, Document
from .retrievers import BM25Retriever, HybridRetriever, LexicalReranker, VectorRetriever, reciprocal_rank_fusion


@dataclass
class RagResult:
    pipeline: str
    question: str
    answer: str
    contexts: list[dict]
    trace: list[str] = field(default_factory=list)
    latency_ms: float = 0.0


class BasicRAG:
    """Retrieve top-k by vector similarity -> stuff into prompt -> generate."""
    name = "basic"

    def __init__(self, embedder, llm, docs: list[Document] = DOCUMENTS, k: int = 3):
        self.llm, self.k = llm, k
        self.vector = VectorRetriever(docs, embedder)

    def retrieve(self, question: str, trace: list[str]) -> list[dict]:
        hits = self.vector.search(question, self.k)
        trace.append(f"vector top-{self.k}: {[h['id'] for h in hits]}")
        return hits

    def ask(self, question: str) -> RagResult:
        start, trace = time.perf_counter(), []
        contexts = self.retrieve(question, trace)
        answer = self.llm.generate(question, contexts)
        return RagResult(self.name, question, answer, contexts, trace, (time.perf_counter() - start) * 1000)


SYNONYMS = {"cost drivers": "spend fees invoiced", "variance": "over budget under budget actual spend",
            "findings": "results reduced study", "risk": "risk issue delay", "approval": "approval committee policy",
            "lung cancer": "oncology BX-220", "vendor": "CRO invoiced vendor"}


class HybridRAG(BasicRAG):
    """Dense vectors + BM25 keywords fused with Reciprocal Rank Fusion (Azure AI Search hybrid query)."""
    name = "hybrid"

    def __init__(self, embedder, llm, docs: list[Document] = DOCUMENTS, k: int = 3):
        super().__init__(embedder, llm, docs, k)
        self.hybrid = HybridRetriever(self.vector, BM25Retriever(docs))

    def retrieve(self, question, trace):
        hits = self.hybrid.search(question, self.k)
        trace.append(f"hybrid RRF top-{self.k}: {[h['id'] for h in hits]}")
        return hits


class AdvancedRAG(HybridRAG):
    """Pre-retrieval query rewriting + multi-query, hybrid retrieval, post-retrieval reranking."""
    name = "advanced"

    def __init__(self, embedder, llm, docs: list[Document] = DOCUMENTS, k: int = 3):
        super().__init__(embedder, llm, docs, k)
        self.reranker = LexicalReranker()

    @staticmethod
    def rewrite(question: str) -> list[str]:
        variants = [question]
        low = question.lower()
        for term, expansion in SYNONYMS.items():
            if term in low:
                variants.append(f"{question} {expansion}")
        return variants

    def retrieve(self, question, trace):
        queries = self.rewrite(question)
        trace.append(f"multi-query rewrite: {len(queries)} queries")
        fused = reciprocal_rank_fusion([self.hybrid.search(q, 8) for q in queries], top=8)
        hits = self.reranker.rerank(question, fused, self.k)
        trace.append(f"reranked top-{self.k}: {[h['id'] for h in hits]}")
        return hits


ENTITY_PATTERN = re.compile(r"Project \w+|PX-\d+|BX-\d+|CT-\d+|CC-\d+|MedTrial CRO|BioScale Manufacturing|"
                            r"R&D Investment Committee|Finance Business Partner")


class GraphRAG(HybridRAG):
    """Knowledge graph of entities (projects, compounds, trials, cost centres, vendors) linked through documents.
    Retrieval = hybrid seed documents + 1-hop graph expansion to connected evidence (multi-hop questions)."""
    name = "graph"

    def __init__(self, embedder, llm, docs: list[Document] = DOCUMENTS, k: int = 3):
        super().__init__(embedder, llm, docs, k)
        self.docs = {d.id: d for d in docs}
        self.graph = nx.Graph()
        for d in docs:
            self.graph.add_node(d.id, kind="document")
            for ent in set(ENTITY_PATTERN.findall(d.text + " " + d.title)):
                self.graph.add_node(ent, kind="entity")
                self.graph.add_edge(d.id, ent)

    def entities(self, text: str) -> set[str]:
        return {e for e in ENTITY_PATTERN.findall(text) if e in self.graph}

    def retrieve(self, question, trace):
        seeds = self.hybrid.search(question, 2)
        q_ents = self.entities(question)
        ents = q_ents | {e for h in seeds for e in self.graph.neighbors(h["id"])}
        trace.append(f"seed docs {[h['id'] for h in seeds]} -> entities {sorted(ents)[:6]}")
        scores: dict[str, float] = {h["id"]: 1.0 - 0.2 * rank for rank, h in enumerate(seeds)}
        for ent in ents:
            degree = self.graph.degree(ent)
            if degree < 2:  # an entity seen in only one document connects nothing
                continue
            weight = (2.0 if ent in q_ents else 1.0) / degree
            for doc_id in self.graph.neighbors(ent):
                scores[doc_id] = scores.get(doc_id, 0.0) + weight
        ranked = sorted(scores, key=scores.get, reverse=True)[: self.k]
        trace.append(f"graph 1-hop expansion top-{self.k}: {ranked}")
        return [{"id": i, "title": self.docs[i].title, "domain": self.docs[i].domain,
                 "text": self.docs[i].text, "score": round(scores[i], 3)} for i in ranked]


class AgenticRAG(AdvancedRAG):
    """Plan -> route -> act -> critique. The agent decomposes the question, classifies each sub-question to the right
    tool (research search, finance SQL + search, policy search, knowledge graph), merges the evidence, and retries with
    the knowledge graph when the critic finds the evidence weak (Corrective RAG)."""
    name = "agentic"

    def __init__(self, embedder, llm, docs: list[Document] = DOCUMENTS, k: int = 3, max_steps: int = 2):
        super().__init__(embedder, llm, docs, k)
        subset = lambda *domains: [d for d in docs if d.domain in domains]  # noqa: E731 - metadata filter
        self.tools = {
            "research_search": AdvancedRAG(embedder, llm, subset("rnd", "clinical"), k),
            "finance_search": AdvancedRAG(embedder, llm, subset("finance"), k),
            "policy_search": AdvancedRAG(embedder, llm, subset("policy"), k),
            "graph_search": GraphRAG(embedder, llm, docs, k),
        }
        self.max_steps = max_steps

    @staticmethod
    def plan(question: str) -> list[str]:
        parts = re.split(r"\s+and (?=how|what|which|why|for which)\s*|\s+under the\s+", question)
        return [p.strip(" ?.") for p in parts if p.strip(" ?.")]

    @staticmethod
    def route(sub_question: str) -> list[str]:
        q = sub_question.lower()
        tools = []
        if any(w in q for w in ("policy", "approval", "justification", "privacy", "exceeds", "overrun")):
            tools.append("policy_search")
        if any(w in q for w in ("budget", "variance", "cost", "spend", "invoice", "bill", "department")):
            tools.append("finance_search")
        if any(w in q for w in ("research", "trial", "study", "risk", "finding", "compound", "enrollment",
                                "antibody", "vendor", "partner")) or not tools:
            tools.append("research_search")
        return tools

    @staticmethod
    def finance_tool(question: str) -> list[dict]:
        rows = []
        for project, r in BUDGETS.items():
            if project.lower() in question.lower():
                var = r["actual_musd"] - r["budget_musd"]
                rows.append({"id": f"SQL:{r['cost_centre']}", "title": f"{project} budget (Azure SQL)",
                             "domain": "finance", "score": 1.0,
                             "text": f"{project} budget {r['budget_musd']} million USD, actual {r['actual_musd']} million "
                                     f"USD, variance {var:+.1f} million USD ({var / r['budget_musd']:+.1%})."})
        return rows

    @staticmethod
    def critic(question: str, hits: list[dict]) -> bool:
        from .text import tokenize
        q = set(tokenize(question))
        covered = set().union(*(set(tokenize(h["text"] + " " + h["title"])) for h in hits)) if hits else set()
        return len(q & covered) / (len(q) or 1) >= 0.6

    def retrieve(self, question, trace):
        subs = self.plan(question)
        trace.append(f"planner: {len(subs)} sub-question(s)")
        lists, sql_rows = [], []
        for sub in subs:
            tools = self.route(sub)
            trace.append(f"router '{sub[:40]}' -> {tools}")
            for tool in tools:
                lists.append(self.tools[tool].retrieve(sub, []))
            if "finance_search" in tools:
                sql_rows += self.finance_tool(sub)
        hits = self.reranker.rerank(question, reciprocal_rank_fusion(lists, top=8), self.k)
        for step in range(1, self.max_steps + 1):
            if self.critic(question, hits):
                trace.append(f"critic: evidence sufficient (step {step})")
                break
            trace.append("critic: weak evidence -> corrective retry via graph_search")
            graph_hits = self.tools["graph_search"].retrieve(question, [])
            hits = reciprocal_rank_fusion([hits, graph_hits], top=self.k)
        if sql_rows:
            trace.append(f"finance SQL tool: {[r['id'] for r in sql_rows]}")
        trace.append(f"evidence: {[h['id'] for h in hits]}")
        return sql_rows[:1] + hits


PIPELINES = {p.name: p for p in (BasicRAG, AdvancedRAG, HybridRAG, GraphRAG, AgenticRAG)}


def build_pipeline(name: str, embedder, llm):
    return PIPELINES[name](embedder, llm)
