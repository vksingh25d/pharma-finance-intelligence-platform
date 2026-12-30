import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    mode: str = os.getenv("RAG_MODE", "local")  # "local" (offline, deterministic) or "azure"
    azure_openai_endpoint: str = os.getenv("AZURE_OPENAI_ENDPOINT", "")
    azure_openai_api_version: str = os.getenv("AZURE_OPENAI_API_VERSION", "2024-10-21")
    chat_deployment: str = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", "gpt-4o-mini")
    embedding_deployment: str = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-small")
    azure_search_endpoint: str = os.getenv("AZURE_SEARCH_ENDPOINT", "")
    azure_search_index: str = os.getenv("AZURE_SEARCH_INDEX", "pharmafin-docs")
    semantic_config: str = os.getenv("AZURE_SEARCH_SEMANTIC_CONFIG", "pharmafin-semantic")
    top_k: int = int(os.getenv("RAG_TOP_K", "3"))


def get_settings() -> Settings:
    return Settings()
