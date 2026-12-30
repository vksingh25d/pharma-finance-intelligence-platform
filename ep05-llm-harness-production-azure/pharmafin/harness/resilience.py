from __future__ import annotations

import asyncio
import random
import time
from dataclasses import dataclass, field


class TransientModelError(Exception):
    """429 / 5xx / timeout: worth retrying."""

    def __init__(self, message: str, retry_after: float | None = None):
        super().__init__(message)
        self.retry_after = retry_after


class CircuitOpenError(Exception):
    pass


def backoff_delay(attempt: int, base: float = 0.5, cap: float = 8.0, rng: random.Random | None = None) -> float:
    """Exponential backoff with full jitter: sleep = random(0, min(cap, base * 2**attempt))."""
    rng = rng or random
    return rng.uniform(0, min(cap, base * (2 ** attempt)))


@dataclass
class CircuitBreaker:
    """CLOSED -> OPEN after `failure_threshold` consecutive failures; HALF_OPEN after `reset_timeout`."""

    failure_threshold: int = 5
    reset_timeout: float = 30.0
    state: str = "CLOSED"
    failures: int = 0
    opened_at: float = 0.0
    clock: callable = field(default=time.monotonic, repr=False)

    def allow(self) -> bool:
        if self.state == "OPEN" and self.clock() - self.opened_at >= self.reset_timeout:
            self.state = "HALF_OPEN"
        return self.state != "OPEN"

    def record_success(self) -> None:
        self.state, self.failures = "CLOSED", 0

    def record_failure(self) -> None:
        self.failures += 1
        if self.state == "HALF_OPEN" or self.failures >= self.failure_threshold:
            self.state, self.opened_at = "OPEN", self.clock()


class TokenBucket:
    """Client-side rate limiter for a tokens-per-minute (TPM) quota."""

    def __init__(self, tokens_per_minute: int):
        self.capacity = float(tokens_per_minute)
        self.tokens = float(tokens_per_minute)
        self.rate = tokens_per_minute / 60.0
        self.updated = time.monotonic()
        self._lock = asyncio.Lock()

    async def acquire(self, tokens: int) -> float:
        waited = 0.0
        async with self._lock:
            while True:
                now = time.monotonic()
                self.tokens = min(self.capacity, self.tokens + (now - self.updated) * self.rate)
                self.updated = now
                if self.tokens >= tokens:
                    self.tokens -= tokens
                    return waited
                wait = (tokens - self.tokens) / self.rate
                waited += wait
                await asyncio.sleep(wait)
