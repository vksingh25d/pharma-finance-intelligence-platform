"""Ingestion pipeline: load -> chunk -> embed -> index, plus change detection for re-embedding."""
from hashlib import sha256

from pharma_ai.chunking import strategies as cs
from pharma_ai.models import Chunk, Document


def structure_aware(doc: Document) -> list[Chunk]:
    """Tables -> row chunks with repeated headers; prose -> heading sections; then add context."""
    chunks = cs.table_rows(doc) if "|---" in doc.text else cs.markdown_header(doc)
    return cs.contextual(chunks, doc)


def embed_text(chunk: Chunk) -> str:
    return chunk.metadata.get("embed_text", chunk.text)


def needs_reembedding(stored_hash: str | None, new_text: str) -> bool:
    """Only re-embed documents whose content changed (saves cost on nightly re-ingestion)."""
    return stored_hash != sha256(new_text.encode()).hexdigest()[:16]
