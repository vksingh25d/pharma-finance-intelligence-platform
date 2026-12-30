"""Async load benchmark of the harness: baseline vs optimised configuration.

python -m pharmafin.perf.benchmark --requests 400 --concurrency 40 --out results/
"""
from __future__ import annotations

import argparse
import asyncio
import json
import time
from pathlib import Path

from pharmafin.data import CHUNKS, QUESTION
from pharmafin.harness.cache import ResponseCache, SemanticCache
from pharmafin.harness.core import HarnessRequest, LLMHarness
from pharmafin.harness.models import SimulatedAzureOpenAIClient
from pharmafin.harness.prompts import PromptRegistry
from pharmafin.perf.percentiles import summarize

PROMPTS = Path(__file__).resolve().parents[2] / "prompts"
QUESTIONS = [QUESTION, "Why is Project Alpha over budget in Q3 ?", "What drives Alpha's Q3 overspend?",
             "Summarise Project Alpha Q3 budget variance", "Which invoices pushed Alpha over budget in Q3?"]


def build(optimised: bool, speed: float) -> LLMHarness:
    primary = SimulatedAzureOpenAIClient("gpt-4o", seed=3, speed=speed)
    if not optimised:
        return LLMHarness(primary, None, PromptRegistry(PROMPTS), timeout_s=60, max_retries=3)
    fallback = SimulatedAzureOpenAIClient("gpt-4o-mini", seed=5, ms_per_token=6, slow_rate=0.01, speed=speed)
    return LLMHarness(primary, fallback, PromptRegistry(PROMPTS), timeout_s=3.0 * speed, max_retries=2,
                      cache=ResponseCache(), semantic_cache=SemanticCache(threshold=0.95))


async def run(optimised: bool, n: int, concurrency: int, speed: float) -> dict:
    harness, latencies, errors, cost, hits = build(optimised, speed), [], 0, 0.0, 0
    gate = asyncio.Semaphore(concurrency)

    async def one(i: int):
        nonlocal errors, cost, hits
        async with gate:
            try:
                q = QUESTIONS[i % len(QUESTIONS)] if i % 3 == 0 else f"{QUESTION} (case {i})"
                res = await harness.invoke(HarnessRequest(q, CHUNKS, max_output_tokens=120 if optimised else 400))
                latencies.append(res.latency_s / speed)
                cost += res.cost_usd
                hits += res.cache != "miss"
            except Exception:
                errors += 1

    t0 = time.perf_counter()
    await asyncio.gather(*(one(i) for i in range(n)))
    wall = (time.perf_counter() - t0) / speed
    stats = summarize(latencies)
    return {"config": "optimised" if optimised else "baseline", **{k: round(v, 3) for k, v in stats.items()},
            "error_rate": errors / n, "cache_hit_rate": round(hits / n, 3), "rps": round(n / wall, 1), "cost_per_1k_usd": round(cost / n * 1000, 3),
            "latencies": [round(x, 3) for x in latencies]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--requests", type=int, default=400)
    ap.add_argument("--concurrency", type=int, default=40)
    ap.add_argument("--speed", type=float, default=0.25, help="time compression for demos (1.0 = real time)")
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    report = [asyncio.run(run(o, a.requests, a.concurrency, a.speed)) for o in (False, True)]
    (out / "benchmark.json").write_text(json.dumps(report, indent=2))
    print(f"{'config':<10} {'avg':>6} {'p50':>6} {'p90':>6} {'p95':>6} {'p99':>6} {'err%':>6} {'hit%':>6} {'$/1k':>7}")
    for r in report:
        print(f"{r['config']:<10} {r['avg']:>6.2f} {r['p50']:>6.2f} {r['p90']:>6.2f} {r['p95']:>6.2f} "
              f"{r['p99']:>6.2f} {r['error_rate']*100:>6.1f} {r['cache_hit_rate']*100:>6.1f} {r['cost_per_1k_usd']:>7.2f}")


if __name__ == "__main__":
    main()
