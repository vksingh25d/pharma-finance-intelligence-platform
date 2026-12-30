from __future__ import annotations

import json
import logging
import time
import uuid
from contextlib import contextmanager

# Illustrative USD prices per 1M tokens - always confirm current Azure OpenAI pricing for your region.
PRICE_PER_MTOK = {"gpt-4o": (2.50, 10.00), "gpt-4o-mini": (0.15, 0.60)}

log = logging.getLogger("pharmafin.harness")


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    p_in, p_out = PRICE_PER_MTOK.get(model, (0.0, 0.0))
    return (input_tokens * p_in + output_tokens * p_out) / 1_000_000


class Trace:
    """Minimal span recorder. In Azure, azure-monitor-opentelemetry exports the same spans to App Insights."""

    def __init__(self, request_id: str | None = None):
        self.request_id = request_id or uuid.uuid4().hex[:12]
        self.spans: list[dict] = []

    @contextmanager
    def span(self, name: str, **attrs):
        start = time.perf_counter()
        record = {"span": name, **attrs}
        try:
            yield record
        finally:
            record["ms"] = round((time.perf_counter() - start) * 1000, 1)
            self.spans.append(record)
            log.info(json.dumps({"request_id": self.request_id, **record}))
