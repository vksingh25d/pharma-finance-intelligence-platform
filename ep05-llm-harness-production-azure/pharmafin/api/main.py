"""FastAPI service: the production entry point that Azure Container Apps runs behind API Management.

uvicorn pharmafin.api.main:app --port 8000
"""
from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from pharmafin.data import CHUNKS
from pharmafin.harness.cache import ResponseCache, SemanticCache
from pharmafin.harness.core import HarnessRequest, LLMHarness, groundedness_hook
from pharmafin.harness.guardrails import GuardrailViolation
from pharmafin.harness.models import SimulatedAzureOpenAIClient
from pharmafin.harness.prompts import PromptRegistry

PROMPTS = Path(__file__).resolve().parents[2] / "prompts"


def build_harness() -> LLMHarness:
    if os.getenv("AZURE_OPENAI_ENDPOINT"):
        from pharmafin.harness.models import AzureOpenAIClient
        primary = AzureOpenAIClient(os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o"))
        fallback = AzureOpenAIClient(os.getenv("AZURE_OPENAI_FALLBACK_DEPLOYMENT", "gpt-4o-mini"))
    else:
        primary = SimulatedAzureOpenAIClient("gpt-4o", speed=0.2)
        fallback = SimulatedAzureOpenAIClient("gpt-4o-mini", seed=9, speed=0.2)
    return LLMHarness(primary, fallback, PromptRegistry(PROMPTS), cache=ResponseCache(),
                      semantic_cache=SemanticCache(), eval_hooks=[groundedness_hook])


app = FastAPI(title="Contoso Pharma R&D + Finance Intelligence API", version="5.0")
harness = build_harness()


class AskRequest(BaseModel):
    question: str
    tenant: str = "finance"


@app.get("/health")
async def health():
    return {"status": "ok", "breakers": {k: b.state for k, b in harness.breakers.items()}}


@app.post("/ask")
async def ask(body: AskRequest):
    try:
        res = await harness.invoke(HarnessRequest(body.question, CHUNKS, tenant=body.tenant))
    except GuardrailViolation as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"answer": res.output.model_dump(), "model": res.model, "cache": res.cache,
            "latency_ms": round(res.latency_s * 1000), "cost_usd": round(res.cost_usd, 6),
            "attempts": res.attempts, "eval": res.eval_scores, "request_id": res.trace.request_id}
