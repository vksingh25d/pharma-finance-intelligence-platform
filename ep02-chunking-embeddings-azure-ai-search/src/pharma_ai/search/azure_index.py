"""Azure AI Search vector index: schema, upload, vector and hybrid queries."""
from azure.search.documents.indexes.models import (
    HnswAlgorithmConfiguration,
    HnswParameters,
    SearchField,
    SearchFieldDataType,
    SearchIndex,
    SemanticConfiguration,
    SemanticField,
    SemanticPrioritizedFields,
    SemanticSearch,
    SimpleField,
    SearchableField,
    VectorSearch,
    VectorSearchProfile,
)

from pharma_ai.config import settings
from pharma_ai.models import Chunk


def build_index(name: str, dimensions: int) -> SearchIndex:
    fields = [
        SimpleField(name="id", type=SearchFieldDataType.String, key=True, filterable=True),
        SearchableField(name="content", type=SearchFieldDataType.String, analyzer_name="en.microsoft"),
        SimpleField(name="source", type=SearchFieldDataType.String, filterable=True, facetable=True),
        SimpleField(name="domain", type=SearchFieldDataType.String, filterable=True, facetable=True),
        SimpleField(name="doc_type", type=SearchFieldDataType.String, filterable=True, facetable=True),
        SimpleField(name="section", type=SearchFieldDataType.String, filterable=True),
        SimpleField(name="parent_id", type=SearchFieldDataType.String, filterable=True),
        SimpleField(name="version", type=SearchFieldDataType.Int32, filterable=True),
        SimpleField(name="content_hash", type=SearchFieldDataType.String, filterable=True),
        SimpleField(name="allowed_groups", type=SearchFieldDataType.Collection(SearchFieldDataType.String),
                    filterable=True),
        SearchField(
            name="content_vector",
            type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
            searchable=True,
            vector_search_dimensions=dimensions,
            vector_search_profile_name="pharma-hnsw-profile",
        ),
    ]
    hnsw = HnswParameters(m=4, ef_construction=400, ef_search=500, metric="cosine")
    vector_search = VectorSearch(
        algorithms=[HnswAlgorithmConfiguration(name="pharma-hnsw", parameters=hnsw)],
        profiles=[VectorSearchProfile(name="pharma-hnsw-profile",
                                      algorithm_configuration_name="pharma-hnsw")],
    )
    semantic = SemanticSearch(configurations=[SemanticConfiguration(
        name="pharma-semantic",
        prioritized_fields=SemanticPrioritizedFields(content_fields=[SemanticField(field_name="content")]),
    )])
    return SearchIndex(name=name, fields=fields, vector_search=vector_search, semantic_search=semantic)


def to_search_documents(chunks: list[Chunk], vectors) -> list[dict]:
    return [{
        "id": c.chunk_id, "content": c.text, "source": c.metadata["source"], "domain": c.metadata["domain"],
        "doc_type": c.metadata["doc_type"], "section": c.metadata.get("section", ""),
        "parent_id": c.parent_id or "", "version": c.metadata.get("version", 1),
        "content_hash": c.metadata["content_hash"],
        "allowed_groups": ["rd-scientists"] if c.metadata["domain"] == "R&D" else ["finance-analysts"],
        "content_vector": v.tolist(),
    } for c, v in zip(chunks, vectors)]


class AzureSearchStore:
    def __init__(self, dimensions: int):
        from azure.identity import DefaultAzureCredential
        from azure.search.documents import SearchClient
        from azure.search.documents.indexes import SearchIndexClient

        cred = DefaultAzureCredential()
        self.index_client = SearchIndexClient(settings.search_endpoint, cred)
        self.index_client.create_or_update_index(build_index(settings.search_index, dimensions))
        self.client = SearchClient(settings.search_endpoint, settings.search_index, cred)

    def upload(self, chunks: list[Chunk], vectors) -> int:
        docs = to_search_documents(chunks, vectors)
        for i in range(0, len(docs), 500):
            self.client.merge_or_upload_documents(docs[i:i + 500])
        return len(docs)

    def hybrid_search(self, query: str, query_vector, k: int = 3, filter_expr: str | None = None) -> list[dict]:
        from azure.search.documents.models import VectorizedQuery

        results = self.client.search(
            search_text=query,
            vector_queries=[VectorizedQuery(vector=query_vector.tolist(), k_nearest_neighbors=k,
                                            fields="content_vector")],
            filter=filter_expr, select=["id", "content", "source", "section"], top=k,
        )
        return [{"id": r["id"], "score": r["@search.score"], "source": r["source"], "content": r["content"]}
                for r in results]
