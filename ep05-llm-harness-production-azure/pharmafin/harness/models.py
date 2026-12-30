from __future__ import annotations

import asyncio
import os
import random
from dataclasses import dataclass
from typing import AsyncIterator, Protocol

from .resilience import TransientModelError


@dataclass
class ModelResponse:
    text: str
    model: str
    input_tokens: int
    output_tokens: int
    ttft_s: float = 0.0


class ModelClient(Protocol):
    name: str

    async def complete(self, messages: list[dict], max_tokens: int) -> ModelResponse: ...


class SimulatedAzureOpenAIClient:
    """Offline stand-in for an Azure OpenAI deployment with a realistic long-tail latency profile.

    Latency = lognormal network/queue time + per-token decode time, with a small fraction of
    'slow' requests (cold replicas, noisy neighbours) and injected 429/timeouts. Seeded for
    reproducible demos. Swap for AzureOpenAIClient to call a real deployment.
    """

    def __init__(self, name: str = "gpt-4o", seed: int = 7, ms_per_token: float = 12.0,
                 slow_rate: float = 0.04, error_rate: float = 0.02, speed: float = 1.0,
                 answer: str | None = None):
        self.name, self.rng = name, random.Random(seed)
        self.ms_per_token, self.slow_rate, self.error_rate, self.speed = ms_per_token, slow_rate, error_rate, speed
        self.answer = answer or ('{"answer": "Project Alpha is 12.4% over budget in Q3, driven by CRO fees.", '
                                 '"variance_pct": 12.4, "drivers": ["CRO fees", "lab consumables"], '
                                 '"citations": ["FIN-BVA-Q3", "INV-2291"]}')

    async def complete(self, messages: list[dict], max_tokens: int) -> ModelResponse:
        r = self.rng
        if r.random() < self.error_rate:
            await asyncio.sleep(0.05 * self.speed)
            raise TransientModelError("429 Too Many Requests", retry_after=0.2)
        out_tokens = min(max_tokens, int(r.uniform(60, 180)))
        ttft = r.lognormvariate(-1.2, 0.35)               # ~0.3 s median time to first token
        decode = out_tokens * self.ms_per_token / 1000
        if r.random() < self.slow_rate:
            ttft += r.uniform(2.0, 6.0)                    # the long tail that P99 exposes
        await asyncio.sleep((ttft + decode) * self.speed)
        in_tokens = sum(len(m["content"]) for m in messages) // 4
        return ModelResponse(self.answer, self.name, in_tokens, out_tokens, ttft)


class AzureOpenAIClient:
    """Real Azure OpenAI deployment via Microsoft Entra ID (managed identity) - no API keys."""

    def __init__(self, deployment: str, endpoint: str | None = None, api_version: str = "2024-10-21"):
        from azure.identity import DefaultAzureCredential, get_bearer_token_provider
        from openai import AsyncAzureOpenAI

        token_provider = get_bearer_token_provider(
            DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default")
        self.name = deployment
        self._client = AsyncAzureOpenAI(azure_endpoint=endpoint or os.environ["AZURE_OPENAI_ENDPOINT"],
                                        azure_ad_token_provider=token_provider, api_version=api_version,
                                        max_retries=0)  # the harness owns retries

    async def complete(self, messages: list[dict], max_tokens: int) -> ModelResponse:
        import openai

        try:
            resp = await self._client.chat.completions.create(
                model=self.name, messages=messages, max_tokens=max_tokens,
                response_format={"type": "json_object"})
        except (openai.RateLimitError, openai.APITimeoutError, openai.InternalServerError) as exc:
            raise TransientModelError(str(exc)) from exc
        return ModelResponse(resp.choices[0].message.content, self.name,
                             resp.usage.prompt_tokens, resp.usage.completion_tokens)

    async def stream(self, messages: list[dict], max_tokens: int) -> AsyncIterator[str]:
        stream = await self._client.chat.completions.create(
            model=self.name, messages=messages, max_tokens=max_tokens, stream=True)
        async for event in stream:
            if event.choices and event.choices[0].delta.content:
                yield event.choices[0].delta.content
