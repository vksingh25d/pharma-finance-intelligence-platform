# Episode 5 — LLM Harness, P95/P99 Performance, Security & Azure Production

Companion code for **Enterprise GenAI & Agentic AI on Azure — Episode 5**. It continues the
Contoso Pharma R&D + Finance Intelligence Platform (fictional company, synthetic data, projects Alpha–Foxtrot).

## What's inside

| Path | What it does |
|---|---|
| `pharmafin/harness/` | Reusable LLM harness: prompt registry, context assembly (token budget), input/indirect-injection guardrails, PII redaction, exact + tenant-isolated semantic cache, TPM token bucket, concurrency semaphore, timeouts, retries with exponential backoff + full jitter, circuit breaker, fallback model, Pydantic structured-output validation, cost tracking, tracing spans, evaluation hooks |
| `pharmafin/harness/models.py` | `SimulatedAzureOpenAIClient` (offline, seeded long-tail latency + injected 429s) and `AzureOpenAIClient` (real Azure OpenAI via Entra ID managed identity, no keys) |
| `pharmafin/perf/` | Percentiles (nearest-rank), Little's Law, worked P95/P99 example, async benchmark (baseline vs optimised) |
| `pharmafin/security/abac.py` | ABAC for documents, least-privilege agent tools, hash-chained tamper-evident audit log |
| `pharmafin/api/main.py` | FastAPI `/ask` + `/health` service |
| `loadtest/locustfile.py` | Locust load test |
| `deploy/` | Dockerfile, Bicep (VNet, private Azure OpenAI with local auth disabled, gpt-4o + gpt-4o-mini, Key Vault, Log Analytics, App Insights, Container Apps autoscaling 2–20), KQL queries for P50/P95/P99 and token/error metrics |
| `.github/workflows/ci-cd.yml` | Tests, P95/P99 performance gate, OIDC login, Bicep deploy behind a production approval |

## Run it

```bash
pip install -e ".[dev]"
pytest -q                                                    # 20 tests
python -m pharmafin.perf.benchmark --requests 400 --concurrency 40 --out results
uvicorn pharmafin.api.main:app --port 8000
locust -f loadtest/locustfile.py --host http://localhost:8000 -u 40 -r 10 -t 40s --headless
```

To call a real Azure OpenAI deployment instead of the simulator:

```bash
pip install -e ".[azure]"
export AZURE_OPENAI_ENDPOINT=https://<your-resource>.openai.azure.com
export AZURE_OPENAI_DEPLOYMENT=gpt-4o AZURE_OPENAI_FALLBACK_DEPLOYMENT=gpt-4o-mini
az login   # or a managed identity with the "Cognitive Services OpenAI User" role
uvicorn pharmafin.api.main:app --port 8000
```

## Measured results (simulated Azure OpenAI backend, 400 requests, 40 concurrent)

| Config | Avg | P50 | P90 | P95 | P99 | Errors | Cache hits | $ / 1k req |
|---|---|---|---|---|---|---|---|---|
| Baseline | 2.39 s | 2.29 s | 2.93 s | 3.32 s | 6.88 s | 0.0% | 0% | 1.73 |
| Optimised (cache + 3 s timeout → gpt-4o-mini + 120-token cap) | 1.48 s | 1.79 s | 2.43 s | 2.88 s | 4.48 s | 0.2% | 29.2% | 1.08 |

Worked example: 90 requests at 1 s, 6 at 3 s, 4 at 9 s → average 1.44 s, P50 1 s, P95 3 s, P99 9 s.

Prices are illustrative (USD per 1M tokens: gpt-4o $2.50/$10, gpt-4o-mini $0.15/$0.60); check current Azure pricing for your region.
The Bicep template and pipeline were not deployed from this environment; validate them in your subscription.
This platform supports experts with evidence and does not replace formal regulatory, quality, legal or finance approvals.
