"""Embedding providers: Azure OpenAI (production) and a local model (offline demo)."""
import time

import numpy as np

from pharma_ai.config import settings


def l2_normalize(vectors: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    return vectors / np.clip(norms, 1e-12, None)


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def euclidean_distance(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.linalg.norm(a - b))


def manhattan_distance(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.sum(np.abs(a - b)))


def dot_product(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b))


class AzureOpenAIEmbedder:
    """Batches requests and retries on HTTP 429 with exponential backoff.

    Auth uses Microsoft Entra ID (managed identity / az login), so no API key is stored.
    """

    def __init__(self, batch_size: int = 64):
        from azure.identity import DefaultAzureCredential, get_bearer_token_provider
        from openai import AzureOpenAI

        token_provider = get_bearer_token_provider(
            DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default"
        )
        self.client = AzureOpenAI(
            azure_endpoint=settings.azure_openai_endpoint,
            api_version=settings.azure_openai_api_version,
            azure_ad_token_provider=token_provider,
        )
        self.batch_size = batch_size
        self.dimensions = settings.embedding_dimensions

    def embed(self, texts: list[str]) -> np.ndarray:
        from openai import RateLimitError

        vectors = []
        for i in range(0, len(texts), self.batch_size):
            batch = texts[i:i + self.batch_size]
            for attempt in range(5):
                try:
                    resp = self.client.embeddings.create(
                        model=settings.embedding_deployment,
                        input=batch,
                        dimensions=self.dimensions,
                    )
                    vectors.extend(d.embedding for d in resp.data)
                    break
                except RateLimitError:
                    time.sleep(2 ** attempt)
            else:
                raise RuntimeError("Embedding failed after 5 retries")
        return l2_normalize(np.array(vectors, dtype=np.float32))


class LocalEmbedder:
    """Runs on a laptop with no Azure subscription (384-dimension MiniLM model)."""

    def __init__(self, model_name: str | None = None):
        from sentence_transformers import SentenceTransformer

        self.model = SentenceTransformer(model_name or settings.local_model)
        self.dimensions = self.model.get_sentence_embedding_dimension()

    def embed(self, texts: list[str]) -> np.ndarray:
        return self.model.encode(texts, normalize_embeddings=True, convert_to_numpy=True).astype(np.float32)


def get_embedder():
    return AzureOpenAIEmbedder() if settings.use_azure else LocalEmbedder()
