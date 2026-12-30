from __future__ import annotations

import asyncio
import json
import random
import time
from dataclasses import dataclass, field
from typing import Callable

from pydantic import BaseModel, Field, ValidationError

from .cache import ResponseCache, SemanticCache
from .context import Chunk, ContextAssembler, count_tokens
from .guardrails import input_guard, redact_pii, sanitize_retrieved
from .models import ModelClient
from .prompts import PromptRegistry
from .resilience import CircuitBreaker, CircuitOpenError, TokenBucket, TransientModelError, backoff_delay
from .telemetry import Trace, cost_usd


class FinanceAnswer(BaseModel):
    """Structured output contract for the Finance Agent."""
    answer: str
    variance_pct: float | None = None
    drivers: list[str] = Field(default_factory=list)
    citations: list[str] = Field(min_length=1)


@dataclass
class HarnessRequest:
    question: str
    chunks: list[Chunk]
    tenant: str = "finance"
    prompt: str = "finance_variance"
    prompt_version: str | None = None
    max_output_tokens: int = 400


@dataclass
class HarnessResult:
    output: FinanceAnswer
    model: str
    latency_s: float
    input_tokens: int
    output_tokens: int
    cost_usd: float
    attempts: int
    cache: str
    trace: Trace
    eval_scores: dict = field(default_factory=dict)


class LLMHarness:
    """Wraps every model call with the production concerns an agent should not re-implement:
    prompts, context budget, guardrails, cache, rate limit, concurrency, timeout, retry with
    backoff, circuit breaker, fallback model, structured-output validation, cost, tracing, eval hooks."""

    def __init__(self, primary: ModelClient, fallback: ModelClient | None, prompts: PromptRegistry, *,
                 timeout_s: float = 8.0, max_retries: int = 3, max_concurrency: int = 32,
                 tokens_per_minute: int = 300_000, max_context_tokens: int = 3000,
                 cache: ResponseCache | None = None, semantic_cache: SemanticCache | None = None,
                 eval_hooks: list[Callable[[HarnessRequest, FinanceAnswer], dict]] | None = None,
                 seed: int = 11):
        self.primary, self.fallback, self.prompts = primary, fallback, prompts
        self.timeout_s, self.max_retries = timeout_s, max_retries
        self.semaphore = asyncio.Semaphore(max_concurrency)
        self.bucket = TokenBucket(tokens_per_minute)
        self.assembler = ContextAssembler(max_context_tokens)
        self.cache, self.semantic_cache = cache, semantic_cache
        self.breakers = {primary.name: CircuitBreaker()}
        if fallback:
            self.breakers[fallback.name] = CircuitBreaker()
        self.eval_hooks = eval_hooks or []
        self.rng = random.Random(seed)

    async def invoke(self, req: HarnessRequest) -> HarnessResult:
        trace, start = Trace(), time.perf_counter()
        with trace.span("guardrails.input"):
            question = input_guard(req.question)
        if self.semantic_cache and (hit := self.semantic_cache.lookup(question, req.tenant)):
            return self._result(hit, "semantic-cache", 0, 0, 0, start, trace)
        with trace.span("context.assemble") as s:
            safe = [Chunk(c.doc_id, sanitize_retrieved(c.text), c.score) for c in req.chunks]
            context, cited = self.assembler.assemble(safe)
            s["chunks"] = len(cited)
        template = self.prompts.get(req.prompt, req.prompt_version)
        messages = template.render(question=question, context=context)
        key = ResponseCache.key(self.primary.name, template.version, messages)
        if self.cache and (hit := self.cache.get(key)):
            return self._result(hit, "exact-cache", 0, 0, 0, start, trace)

        est_tokens = sum(count_tokens(m["content"]) for m in messages) + req.max_output_tokens
        with trace.span("ratelimit.acquire", tokens=est_tokens) as s:
            s["waited_s"] = round(await self.bucket.acquire(est_tokens), 3)
        async with self.semaphore:
            response, attempts = await self._call_with_resilience(messages, req.max_output_tokens, trace)

        with trace.span("output.validate"):
            output = self._validate(response.text)
        if self.cache:
            self.cache.put(key, output)
        if self.semantic_cache:
            self.semantic_cache.store(question, req.tenant, output)
        result = self._result(output, "miss", response.input_tokens, response.output_tokens, attempts,
                              start, trace, response.model)
        for hook in self.eval_hooks:
            result.eval_scores.update(hook(req, output))
        return result

    async def _call_with_resilience(self, messages, max_tokens, trace):
        attempts = 0
        for model in [m for m in (self.primary, self.fallback) if m]:
            breaker = self.breakers[model.name]
            for attempt in range(self.max_retries + 1):
                if not breaker.allow():
                    trace.spans.append({"span": "circuit.open", "model": model.name})
                    break
                attempts += 1
                try:
                    with trace.span("model.invoke", model=model.name, attempt=attempt):
                        resp = await asyncio.wait_for(model.complete(messages, max_tokens), self.timeout_s)
                    breaker.record_success()
                    return resp, attempts
                except asyncio.TimeoutError:
                    breaker.record_failure()
                    break  # a slow deployment rarely recovers within the request budget: fail over now
                except TransientModelError as exc:
                    breaker.record_failure()
                    hint = getattr(exc, "retry_after", None)
                    await asyncio.sleep(hint or backoff_delay(attempt, base=0.2, cap=2.0, rng=self.rng))
        raise CircuitOpenError("all models unavailable")

    @staticmethod
    def _validate(text: str) -> FinanceAnswer:
        try:
            output = FinanceAnswer.model_validate(json.loads(text))
        except (json.JSONDecodeError, ValidationError) as exc:
            raise ValueError(f"model output failed schema validation: {exc}") from exc
        output.answer = redact_pii(output.answer)[0]
        return output

    @staticmethod
    def _result(output, cache, tin, tout, attempts, start, trace, model="cache"):
        return HarnessResult(output, model, time.perf_counter() - start, tin, tout,
                             cost_usd(model, tin, tout), attempts, cache, trace)


def groundedness_hook(req: HarnessRequest, out: FinanceAnswer) -> dict:
    """Evaluation hook: share of citations that point at retrieved documents."""
    known = {c.doc_id for c in req.chunks}
    return {"citation_precision": sum(c in known for c in out.citations) / len(out.citations)}
