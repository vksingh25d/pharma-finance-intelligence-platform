"""Measure online (one row) and batch inference latency for the overrun classifier."""

from __future__ import annotations

import time

import numpy as np
import pandas as pd

from pfip.config import DATA_DIR
from pfip.inference.predictor import OverrunRiskPredictor
from pfip.inference.schemas import ProjectSnapshot
from pfip.ml.train_overrun import CATEGORICAL_FEATURES, NUMERIC_FEATURES


def main(n_requests: int = 1000) -> None:
    predictor = OverrunRiskPredictor()
    rows = pd.read_csv(DATA_DIR / "overrun_history.csv")[CATEGORICAL_FEATURES + NUMERIC_FEATURES]
    snapshots = [ProjectSnapshot(**record) for record in rows.head(n_requests).to_dict("records")]

    for snapshot in snapshots[:20]:  # warm-up
        predictor.predict_one(snapshot)

    latencies_ms = []
    for snapshot in snapshots:
        start = time.perf_counter()
        predictor.predict_one(snapshot)
        latencies_ms.append((time.perf_counter() - start) * 1000)
    latencies = np.array(latencies_ms)
    print(f"online inference, {n_requests} requests, one row each")
    print(f"  mean={latencies.mean():.2f} ms  p50={np.percentile(latencies, 50):.2f} ms  "
          f"p95={np.percentile(latencies, 95):.2f} ms  p99={np.percentile(latencies, 99):.2f} ms")

    start = time.perf_counter()
    predictor.predict_batch(rows.head(n_requests))
    batch_ms = (time.perf_counter() - start) * 1000
    print(f"batch inference, {n_requests} rows in one call")
    print(f"  total={batch_ms:.1f} ms  per row={batch_ms / n_requests * 1000:.1f} microseconds")


if __name__ == "__main__":
    main()
