from __future__ import annotations

import math


def percentile(samples: list[float], p: float) -> float:
    """Nearest-rank percentile: the value below which p% of requests finished."""
    if not samples:
        raise ValueError("no samples")
    ordered = sorted(samples)
    rank = max(1, math.ceil(p / 100 * len(ordered)))
    return ordered[rank - 1]


def summarize(samples: list[float]) -> dict[str, float]:
    return {"count": len(samples), "avg": sum(samples) / len(samples),
            **{f"p{p}": percentile(samples, p) for p in (50, 90, 95, 99)}, "max": max(samples)}


def littles_law_concurrency(rps: float, latency_s: float) -> float:
    """In-flight requests L = throughput (lambda) x latency (W)."""
    return rps * latency_s


def worked_example() -> dict[str, float]:
    """100 requests: 90 at 1.0 s, 6 at 3.0 s, 4 at 9.0 s -> average hides the tail."""
    samples = [1.0] * 90 + [3.0] * 6 + [9.0] * 4
    return summarize(samples)
