from pathlib import Path

import numpy as np

from pharma_ai.chunking import strategies as cs
from pharma_ai.embeddings.embedder import cosine_similarity, dot_product, l2_normalize
from pharma_ai.ingestion.loaders import load_documents
from pharma_ai.models import Document
from pharma_ai.pipeline import needs_reembedding
from pharma_ai.search.azure_index import build_index

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
TEXT = "# Report\n\n## Methods\n" + "Animals were dosed daily. " * 40 + "\n\n## Results\nCollagen fell 38 percent."


def test_loaders_extract_all_formats_with_metadata():
    docs = {d.metadata["file_type"]: d for d in load_documents(RAW)}
    assert {"pdf", "docx", "xlsx", "md", "txt"} <= docs.keys()
    assert "## 4. Results" in docs["pdf"].text
    assert docs["xlsx"].metadata["domain"] == "Finance"


def test_token_chunks_respect_limit():
    chunks = cs.token_based(Document("d", TEXT), max_tokens=50, overlap=10)
    assert all(c.metadata["tokens"] <= 50 for c in chunks)


def test_recursive_chunks_respect_limit():
    chunks = cs.recursive(Document("d", TEXT), max_tokens=60)
    assert all(cs.count_tokens(c.text) <= 60 for c in chunks)


def test_markdown_sections_keep_heading_path():
    chunks = cs.markdown_header(Document("d", TEXT))
    assert chunks[-1].text.startswith("Report > Results")


def test_table_chunks_repeat_header():
    doc = Document("t", "## Sheet\n| A | B |\n|---|---|\n| 1 | 2 |\n| 3 | 4 |\n| 5 | 6 |")
    chunks = cs.table_rows(doc, rows_per_chunk=2)
    assert len(chunks) == 2 and all("| A | B |" in c.text for c in chunks)


def test_normalised_dot_equals_cosine():
    v = l2_normalize(np.array([[3.0, 4.0], [1.0, 2.0]]))
    assert abs(dot_product(v[0], v[1]) - cosine_similarity(v[0], v[1])) < 1e-9


def test_reembedding_only_when_content_changes():
    from hashlib import sha256
    h = sha256(b"v1").hexdigest()[:16]
    assert not needs_reembedding(h, "v1") and needs_reembedding(h, "v2")


def test_azure_index_schema_has_hnsw_vector_field():
    index = build_index("test", 1536)
    vec = next(f for f in index.fields if f.name == "content_vector")
    assert vec.vector_search_dimensions == 1536
    assert index.vector_search.algorithms[0].parameters.metric == "cosine"
