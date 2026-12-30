"""Writes dist/Ep05_youtube_metadata.md (title, description with chapters, tags) from the rendered chapters."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
chapters = (ROOT / "dist" / "chapters.txt").read_text().strip()
TITLE = "LLM Harness Engineering, P95/P99 Performance, Security & Azure Production | Enterprise GenAI on Azure Ep 5"
DESC = f"""Episode 5 of Enterprise GenAI & Agentic AI on Azure: take the Contoso Pharma R&D + Finance Intelligence Platform to production.

In this episode you will:
- Build a reusable Python LLM harness: prompt versioning, context budgets, retries with exponential backoff + jitter, timeouts, circuit breakers, fallback models, rate limiting, caching, structured output, tracing and evaluation hooks
- Understand P50, P90, P95 and P99 latency with a worked example (average 1.44 s vs P99 9 s), a real benchmark and a Locust load test
- Cut P99 latency 35% and cost 38% with caching, timeouts, fallback and token caps
- Defend against prompt injection, indirect injection, jailbreaks, PII leakage, poisoning and excessive agency (OWASP Top 10 for LLM apps)
- Secure with Microsoft Entra ID, managed identity, RBAC/ABAC, private endpoints, Key Vault and audit trails
- Govern with Responsible AI, human oversight and Pharma/Finance regulatory mapping
- Deploy on Azure: API Management, Container Apps, Azure OpenAI, AI Search, Service Bus, Azure Monitor, Bicep and CI/CD with a P95/P99 performance gate

Builds on Episodes 1-4 (AI foundations, chunking & embeddings, RAG, agents). All data is synthetic; Contoso Pharma is fictional.

CHAPTERS
{chapters}

If this helped you, like the video, subscribe and turn on notifications. Questions? Drop them in the comments.

#GenAI #AzureOpenAI #LLM #AgenticAI #MLOps #AIEngineering #Azure #Python
"""
TAGS = ["LLM harness", "LLM engineering", "Azure OpenAI", "P95 latency", "P99 latency", "GenAI performance",
        "prompt injection", "OWASP LLM Top 10", "Azure API Management", "Azure Container Apps", "Azure AI Search",
        "managed identity", "Responsible AI", "AI governance", "RAG production", "agentic AI", "LangGraph",
        "circuit breaker", "exponential backoff", "semantic cache", "Locust load testing", "Application Insights",
        "Pharma AI", "Finance AI", "Python", "Bicep"]
out = ROOT / "dist" / "Ep05_youtube_metadata.md"
out.write_text(f"# Title\n{TITLE}\n\n# Description\n{DESC}\n# Tags\n{', '.join(TAGS)}\n\n# Thumbnail\nEp05_thumbnail.png (1280x720)\n\n# Captions\nUpload the .srt file as English captions.\n")
print(out)
