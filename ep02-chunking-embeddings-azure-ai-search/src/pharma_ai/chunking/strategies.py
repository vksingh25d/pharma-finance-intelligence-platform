"""Chunking strategies compared in Episode 2."""
import re
from collections.abc import Callable

import numpy as np
import tiktoken

from pharma_ai.models import Chunk, Document

_ENC = tiktoken.get_encoding("cl100k_base")
_SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9])")


def count_tokens(text: str) -> int:
    return len(_ENC.encode(text))


def _make(doc: Document, pieces: list[str], strategy: str, parent_id: str | None = None) -> list[Chunk]:
    return [
        Chunk(chunk_id=f"{doc.doc_id}-{strategy}-{i:03d}", doc_id=doc.doc_id, text=p.strip(),
              metadata={**doc.metadata, "strategy": strategy, "chunk_index": i, "tokens": count_tokens(p)},
              parent_id=parent_id)
        for i, p in enumerate(pieces) if p.strip()
    ]


def fixed_size(doc: Document, size: int = 400, overlap: int = 0) -> list[Chunk]:
    """Character windows: simple and fast, but cuts sentences and tables mid-way."""
    step = size - overlap
    return _make(doc, [doc.text[i:i + size] for i in range(0, len(doc.text), step)], "fixed")


def sliding_window(doc: Document, size: int = 400, overlap: int = 100) -> list[Chunk]:
    chunks = fixed_size(doc, size, overlap)
    for c in chunks:
        c.metadata["strategy"] = "sliding"
    return chunks


def token_based(doc: Document, max_tokens: int = 128, overlap: int = 16) -> list[Chunk]:
    """Token windows match the embedding model limit (8,191 tokens for text-embedding-3)."""
    ids = _ENC.encode(doc.text)
    step = max_tokens - overlap
    return _make(doc, [_ENC.decode(ids[i:i + max_tokens]) for i in range(0, len(ids), step)], "token")


def sentence_based(doc: Document, max_tokens: int = 128) -> list[Chunk]:
    pieces, current = [], ""
    for sent in _SENT.split(doc.text.replace("\n", " ")):
        if current and count_tokens(current + " " + sent) > max_tokens:
            pieces.append(current)
            current = sent
        else:
            current = f"{current} {sent}".strip()
    pieces.append(current)
    return _make(doc, pieces, "sentence")


SEPARATORS = ("\n## ", "\n\n", "\n", ". ", " ")


def recursive(doc: Document, max_tokens: int = 128) -> list[Chunk]:
    """Largest natural boundary first; recurse only if a piece is too big."""

    def split(text: str, seps: tuple[str, ...]) -> list[str]:
        if count_tokens(text) <= max_tokens or not seps:
            return [text]
        sep, rest = seps[0], seps[1:]
        out, buf = [], ""
        for part in text.split(sep):
            candidate = f"{buf}{sep}{part}" if buf else part
            if count_tokens(candidate) <= max_tokens:
                buf = candidate
                continue
            if buf:
                out.append(buf)
                buf = ""
            if count_tokens(part) <= max_tokens:
                buf = part
            else:
                out.extend(split(part, rest))
        if buf:
            out.append(buf)
        return out

    return _make(doc, split(doc.text, SEPARATORS), "recursive")


def markdown_header(doc: Document) -> list[Chunk]:
    """Structure-aware: one chunk per heading section, heading path kept as metadata/context."""
    title, sections, current, heading = "", [], [], ""
    for line in doc.text.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
        elif line.startswith("## "):
            if current:
                sections.append((heading, "\n".join(current)))
            heading, current = line[3:].strip(), []
        else:
            current.append(line)
    if current:
        sections.append((heading, "\n".join(current)))
    if len(sections) <= 1:
        return recursive(doc)
    chunks = _make(doc, [f"{title} > {h}\n{body}" for h, body in sections], "markdown")
    for c, (h, _) in zip(chunks, sections):
        c.metadata["section"] = h
    return chunks


def table_rows(doc: Document, rows_per_chunk: int = 2) -> list[Chunk]:
    """Tables: repeat the header in every chunk and embed rows as 'column: value' sentences."""
    lines = doc.text.splitlines()
    pieces, serialised, i = [], [], 0
    while i < len(lines):
        if lines[i].startswith("|") and i + 1 < len(lines) and set(lines[i + 1]) <= set("|-: "):
            header, sep = lines[i], lines[i + 1]
            caption = next((lines[j] for j in range(i - 1, -1, -1) if lines[j].startswith("#")), "")
            i += 2
            body = []
            while i < len(lines) and lines[i].startswith("|"):
                body.append(lines[i])
                i += 1
            cols = [h.strip() for h in header.strip("|").split("|")]
            for k in range(0, len(body), rows_per_chunk):
                rows = body[k:k + rows_per_chunk]
                pieces.append("\n".join([caption, header, sep, *rows]))
                serialised.append(caption.lstrip("# ") + ". " + " ".join(
                    "; ".join(f"{c}: {v.strip()}" for c, v in zip(cols, r.strip("|").split("|"))) + "."
                    for r in rows))
        else:
            i += 1
    if not pieces:
        return recursive(doc)
    chunks = _make(doc, pieces, "table")
    for c, text in zip(chunks, serialised):
        c.metadata["embed_text"] = text
    return chunks


def semantic(doc: Document, embed: Callable[[list[str]], np.ndarray],
             threshold_pct: float = 25) -> list[Chunk]:
    """Break where neighbour similarity drops into the lowest percentile."""
    sents = [s for s in _SENT.split(doc.text.replace("\n", " ")) if s.strip()]
    if len(sents) < 3:
        return _make(doc, [" ".join(sents)], "semantic")
    vecs = embed(sents)
    sims = np.sum(vecs[:-1] * vecs[1:], axis=1)
    cut = np.percentile(sims, threshold_pct)
    pieces, current = [], [sents[0]]
    for s, sim in zip(sents[1:], sims):
        if sim < cut:
            pieces.append(" ".join(current))
            current = []
        current.append(s)
    pieces.append(" ".join(current))
    return _make(doc, pieces, "semantic")


def parent_child(
    doc: Document, child_tokens: int = 64
) -> tuple[list[Chunk], list[Chunk]]:
    """Embed small children for precision; return the parent to the LLM."""
    parents = markdown_header(doc)
    children = []
    for p in parents:
        sub = Document(doc_id=p.chunk_id, text=p.text, metadata=doc.metadata)
        for c in token_based(sub, max_tokens=child_tokens, overlap=8):
            c.parent_id, c.doc_id = p.chunk_id, doc.doc_id
            c.metadata["strategy"] = "parent_child"
            children.append(c)
    return parents, children


def contextual(chunks: list[Chunk], doc: Document) -> list[Chunk]:
    """Contextual chunking: prepend document-level context so an isolated chunk is self-describing.

    In production the context line is generated by a small LLM (e.g. GPT-4o-mini on Azure OpenAI).
    """
    m = doc.metadata
    ctx = f"[{m['domain']} | {m['doc_type']} | {m['source']}]"
    for c in chunks:
        prior = c.metadata.get("embed_text", c.text)
        c.metadata["embed_text"] = f"{ctx} {prior}"
        c.metadata["strategy"] += "+context"
    return chunks
