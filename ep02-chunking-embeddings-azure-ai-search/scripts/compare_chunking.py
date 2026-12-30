"""Compare chunking strategies by retrieval quality on 15 golden questions."""
import json
import re
from pathlib import Path

import numpy as np

from pharma_ai.chunking import strategies as cs
from pharma_ai.embeddings.embedder import get_embedder
from pharma_ai.ingestion.loaders import load_documents
from pharma_ai.pipeline import embed_text, structure_aware
from pharma_ai.search.local_index import LocalVectorIndex

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = [
    ("What percentage reduction in lung collagen did ALX-101 achieve at 30 mg/kg?", ["38 percent at 30 mg/kg"]),
    ("What is the no-observed-adverse-effect level for ALX-101?", ["set at 10 mg/kg"]),
    ("What is the primary endpoint of study CS-ALX-201?", ["change from baseline in forced vital capacity"]),
    ("How often are liver function tests done in the Phase IIa study?", ["every two weeks"]),
    ("Who must approve a purchase order of 100,000 GBP?", ["business partner"]),
    ("What happens if quarterly budget variance is above 20 percent?", ["formal re-forecast"]),
    ("What was the month 6 assay result for batch B-102?", ["b-102", "98.4"]),
    ("Which stability batch is flagged for trend monitoring?", ["flagged for trend monitoring"]),
    ("What is the actual spend for Project Alpha?", ["project alpha", "10830000"]),
    ("Why is invoice INV-90401 on hold?", ["inv-90401"]),
    ("How long are trial master file documents retained?", ["25 years"]),
    ("Can AI-generated summaries go straight into a regulatory submission?", ["qualified person must review"]),
    ("How many sites run the CS-ALX-201 study?", ["18 sites"]),
    ("What is the estimated cost of the next phase of Project Alpha?", ["14.2 million"]),
    ("Which biomarker fell by 41 percent?", ["mmp-7 fell by 41 percent"]),
]


def norm(t: str) -> str:
    return re.sub(r"\s+", " ", t.lower())


def evaluate(name, chunks, embedder, retrieve_text=lambda c: c.text):
    vectors = embedder.embed([embed_text(c) for c in chunks])
    index = LocalVectorIndex(chunks, vectors)
    hit1 = hit3 = rr = 0.0
    for q, must in GOLDEN:
        hits = index.vector_search(embedder.embed([q])[0], k=5)
        ranks = [i for i, (c, _) in enumerate(hits, 1) if all(m in norm(retrieve_text(c)) for m in must)]
        first = ranks[0] if ranks else None
        hit1 += first == 1
        hit3 += bool(first and first <= 3)
        rr += 1 / first if first else 0
    n = len(GOLDEN)
    tokens = [c.metadata["tokens"] for c in chunks]
    return {"strategy": name, "chunks": len(chunks), "avg_tokens": round(float(np.mean(tokens)), 1),
            "hit@1": round(hit1 / n, 3), "hit@3": round(hit3 / n, 3), "mrr@5": round(rr / n, 3)}


def main():
    docs = load_documents(ROOT / "data" / "raw")
    embedder = get_embedder()
    runs = {
        "Fixed 400 chars": [c for d in docs for c in cs.fixed_size(d, 400)],
        "Sliding 400/100": [c for d in docs for c in cs.sliding_window(d, 400, 100)],
        "Token 128/16": [c for d in docs for c in cs.token_based(d, 128, 16)],
        "Sentence 128": [c for d in docs for c in cs.sentence_based(d, 128)],
        "Recursive 128": [c for d in docs for c in cs.recursive(d, 128)],
        "Semantic": [c for d in docs for c in cs.semantic(d, embedder.embed)],
        "Markdown header": [c for d in docs for c in cs.markdown_header(d)],
        "Structure+context": [c for d in docs for c in structure_aware(d)],
    }
    results = [evaluate(n, ch, embedder) for n, ch in runs.items()]

    parents, children = {}, []
    for d in docs:
        p, ch = cs.parent_child(d)
        parents.update({x.chunk_id: x for x in p})
        children.extend(ch)
    results.append(evaluate("Parent-child", children, embedder, lambda c: parents[c.parent_id].text))

    print(f"{'strategy':<20}{'chunks':>7}{'avg tok':>9}{'hit@1':>8}{'hit@3':>8}{'MRR@5':>8}")
    for r in results:
        print(f"{r['strategy']:<20}{r['chunks']:>7}{r['avg_tokens']:>9}{r['hit@1']:>8.2f}{r['hit@3']:>8.2f}{r['mrr@5']:>8.2f}")
    (ROOT / "outputs" / "chunking_comparison.json").write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
