"""Command line: python -m pharmafin_rag.cli ask|evaluate"""
import argparse
import json

from .config import get_settings
from .data import GOLDEN_SET
from .evaluation import compare
from .pipelines import PIPELINES, build_pipeline
from .providers import build_providers


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="Contoso Pharma R&D + Finance RAG (Episode 3)")
    sub = parser.add_subparsers(dest="cmd", required=True)
    ask = sub.add_parser("ask")
    ask.add_argument("question")
    ask.add_argument("--pipeline", choices=list(PIPELINES), default="basic")
    ev = sub.add_parser("evaluate")
    ev.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    settings = get_settings()
    embedder, llm = build_providers(settings)
    if args.cmd == "ask":
        res = build_pipeline(args.pipeline, embedder, llm).ask(args.question)
        print(f"[{res.pipeline}] {res.question}")
        for step in res.trace:
            print(f"  > {step}")
        print(f"ANSWER: {res.answer}")
        print(f"latency: {res.latency_ms:.1f} ms")
    else:
        names = ["basic", "advanced", "hybrid", "graph", "agentic"]
        results = compare({n: build_pipeline(n, embedder, llm) for n in names}, GOLDEN_SET, settings.top_k)
        if args.json:
            print(json.dumps(results, indent=2))
            return
        metrics = [m for m in results["basic"] if m != "p50_latency_ms"]
        print(f"{'pipeline':<10}" + "".join(f"{m[:11]:>12}" for m in metrics))
        for name, row in results.items():
            print(f"{name:<10}" + "".join(f"{row[m]:>12.3f}" for m in metrics))


if __name__ == "__main__":
    main()
