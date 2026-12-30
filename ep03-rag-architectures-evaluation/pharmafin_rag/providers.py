"""Embedding and chat providers: Azure OpenAI in production, deterministic local fallback for offline demos/tests."""
from __future__ import annotations

import hashlib
from typing import Protocol

import numpy as np

from .config import Settings
from .text import sentences, tokenize


class Embedder(Protocol):
    def embed(self, texts: list[str]) -> np.ndarray: ...


class ChatModel(Protocol):
    def generate(self, question: str, contexts: list[dict]) -> str: ...


class LocalHashEmbedder:
    """Hashed bag-of-words + bigrams, L2-normalised. Offline stand-in for an embedding model."""

    def __init__(self, dim: int = 512):
        self.dim = dim

    def _bucket(self, token: str) -> int:
        return int(hashlib.md5(token.encode()).hexdigest(), 16) % self.dim

    def embed(self, texts: list[str]) -> np.ndarray:
        out = np.zeros((len(texts), self.dim), dtype=np.float32)
        for i, text in enumerate(texts):
            toks = tokenize(text)
            for tok in toks + [f"{a}_{b}" for a, b in zip(toks, toks[1:])]:
                out[i, self._bucket(tok)] += 1.0
            norm = np.linalg.norm(out[i])
            if norm:
                out[i] /= norm
        return out


class AzureOpenAIEmbedder:
    """Azure OpenAI embeddings using Microsoft Entra ID (no API keys in code)."""

    def __init__(self, settings: Settings):
        from azure.identity import DefaultAzureCredential, get_bearer_token_provider
        from openai import AzureOpenAI

        token_provider = get_bearer_token_provider(
            DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default")
        self.client = AzureOpenAI(azure_endpoint=settings.azure_openai_endpoint,
                                  api_version=settings.azure_openai_api_version,
                                  azure_ad_token_provider=token_provider)
        self.deployment = settings.embedding_deployment

    def embed(self, texts: list[str]) -> np.ndarray:
        resp = self.client.embeddings.create(model=self.deployment, input=texts)
        return np.array([d.embedding for d in resp.data], dtype=np.float32)


class LocalExtractiveChat:
    """Grounded extractive answerer: picks the context sentences that best match the question and cites them."""

    def __init__(self, max_sentences: int = 3):
        self.max_sentences = max_sentences

    def generate(self, question: str, contexts: list[dict]) -> str:
        if not contexts:
            return "I could not find supporting evidence in the knowledge base."
        q = set(tokenize(question))
        scored = []
        for rank, ctx in enumerate(contexts):
            for pos, sent in enumerate(sentences(ctx["text"])):
                overlap = len(q & set(tokenize(sent)))
                scored.append((overlap - 0.01 * rank - 0.001 * pos, sent, ctx["id"]))
        scored.sort(key=lambda s: s[0], reverse=True)
        picked = [s for s in scored if s[0] > 0][: self.max_sentences] or scored[:1]
        return " ".join(f"{sent} [{doc_id}]" for _, sent, doc_id in picked)


SYSTEM_PROMPT = ("You are the Pharma R&D and Finance assistant. Answer ONLY from the provided context. "
                 "Cite every fact with its document id in square brackets, e.g. [FIN-001]. "
                 "If the context does not contain the answer, say you do not know.")


class AzureOpenAIChat:
    def __init__(self, settings: Settings):
        from azure.identity import DefaultAzureCredential, get_bearer_token_provider
        from openai import AzureOpenAI

        token_provider = get_bearer_token_provider(
            DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default")
        self.client = AzureOpenAI(azure_endpoint=settings.azure_openai_endpoint,
                                  api_version=settings.azure_openai_api_version,
                                  azure_ad_token_provider=token_provider)
        self.deployment = settings.chat_deployment

    def generate(self, question: str, contexts: list[dict]) -> str:
        context_block = "\n\n".join(f"[{c['id']}] {c['title']}\n{c['text']}" for c in contexts)
        resp = self.client.chat.completions.create(
            model=self.deployment, temperature=0.0,
            messages=[{"role": "system", "content": SYSTEM_PROMPT},
                      {"role": "user", "content": f"Context:\n{context_block}\n\nQuestion: {question}"}])
        return resp.choices[0].message.content or ""


def build_providers(settings: Settings) -> tuple[Embedder, ChatModel]:
    if settings.mode == "azure":
        return AzureOpenAIEmbedder(settings), AzureOpenAIChat(settings)
    return LocalHashEmbedder(), LocalExtractiveChat()


def cosine(a: np.ndarray, b: np.ndarray) -> float:
    denom = (np.linalg.norm(a) * np.linalg.norm(b)) or 1.0
    return float(np.dot(a, b) / denom)


__all__ = ["LocalHashEmbedder", "AzureOpenAIEmbedder", "LocalExtractiveChat", "AzureOpenAIChat",
           "build_providers", "cosine", "SYSTEM_PROMPT"]
