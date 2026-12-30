from __future__ import annotations

from dataclasses import dataclass

try:
    import tiktoken

    _ENC = tiktoken.get_encoding("o200k_base")

    def count_tokens(text: str) -> int:
        return len(_ENC.encode(text))
except Exception:  # offline fallback: ~4 characters per token
    def count_tokens(text: str) -> int:
        return max(1, len(text) // 4)


@dataclass
class Chunk:
    doc_id: str
    text: str
    score: float


class ContextAssembler:
    """Packs the highest-scoring retrieved chunks into a fixed token budget."""

    def __init__(self, max_context_tokens: int = 3000):
        self.max_context_tokens = max_context_tokens

    def assemble(self, chunks: list[Chunk]) -> tuple[str, list[str]]:
        used, parts, cited = 0, [], []
        for chunk in sorted(chunks, key=lambda c: c.score, reverse=True):
            block = f"[{chunk.doc_id}] {chunk.text}"
            cost = count_tokens(block)
            if used + cost > self.max_context_tokens:
                continue
            parts.append(block)
            cited.append(chunk.doc_id)
            used += cost
        return "\n".join(parts), cited
