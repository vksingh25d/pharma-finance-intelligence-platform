"""Settings read from environment variables (see .env.example)."""
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    azure_openai_endpoint: str | None = os.getenv("AZURE_OPENAI_ENDPOINT")
    azure_openai_api_version: str = os.getenv("AZURE_OPENAI_API_VERSION", "2024-10-21")
    embedding_deployment: str = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-small")
    embedding_dimensions: int = int(os.getenv("EMBEDDING_DIMENSIONS", "1536"))
    search_endpoint: str | None = os.getenv("AZURE_SEARCH_ENDPOINT")
    search_index: str = os.getenv("AZURE_SEARCH_INDEX", "pharma-rd-finance-chunks")
    local_model: str = os.getenv("LOCAL_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

    @property
    def use_azure(self) -> bool:
        return bool(self.azure_openai_endpoint and self.search_endpoint)


settings = Settings()
