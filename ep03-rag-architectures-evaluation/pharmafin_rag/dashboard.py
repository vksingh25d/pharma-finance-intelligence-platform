"""Comparative evaluation dashboard (PNG): python -m pharmafin_rag.dashboard out.png"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from .data import GOLDEN_SET  # noqa: E402
from .evaluation import compare  # noqa: E402
from .pipelines import build_pipeline  # noqa: E402
from .providers import LocalExtractiveChat, LocalHashEmbedder  # noqa: E402

METRICS = ["recall@k", "mrr", "ndcg@k", "context_recall", "faithfulness", "citation_accuracy"]


def render(path: str) -> dict:
    e, llm = LocalHashEmbedder(), LocalExtractiveChat()
    names = ["basic", "advanced", "hybrid", "graph", "agentic"]
    results = compare({n: build_pipeline(n, e, llm) for n in names}, GOLDEN_SET)
    fig, ax = plt.subplots(figsize=(12, 5.5), facecolor="#0b1530")
    ax.set_facecolor("#0b1530")
    colors = ["#5b6b8c", "#2f9bff", "#00c2b8", "#b383ff", "#ffb547"]
    x, w = np.arange(len(METRICS)), 0.16
    for i, n in enumerate(names):
        ax.bar(x + (i - 2) * w, [results[n][m] for m in METRICS], w, label=n.title() + " RAG", color=colors[i])
    ax.set_xticks(x, METRICS, color="white", fontsize=11)
    ax.tick_params(colors="white")
    ax.set_ylim(0, 1.1)
    for s in ax.spines.values():
        s.set_color("#2a3b66")
    ax.legend(ncol=5, loc="upper center", frameon=False, labelcolor="white", bbox_to_anchor=(0.5, 1.12))
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    return results


if __name__ == "__main__":
    render(sys.argv[1] if len(sys.argv) > 1 else "rag_dashboard.png")
