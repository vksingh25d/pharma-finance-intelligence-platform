"""Create the Azure AI Search index (vector + keyword + semantic ranker) and upload the synthetic corpus.

Usage:  az login  &&  python azure/create_index.py
Needs:  AZURE_SEARCH_ENDPOINT, AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_EMBEDDING_DEPLOYMENT (Entra ID auth, no keys).
"""
from azure.identity import DefaultAzureCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (HnswAlgorithmConfiguration, SearchableField, SearchField,
                                                   SearchFieldDataType, SearchIndex, SemanticConfiguration,
                                                   SemanticField, SemanticPrioritizedFields, SemanticSearch,
                                                   SimpleField, VectorSearch, VectorSearchProfile)

from pharmafin_rag.config import get_settings
from pharmafin_rag.data import DOCUMENTS
from pharmafin_rag.providers import AzureOpenAIEmbedder

settings = get_settings()
credential = DefaultAzureCredential()
embedder = AzureOpenAIEmbedder(settings)
dims = len(embedder.embed(["dimension probe"])[0])

index = SearchIndex(
    name=settings.azure_search_index,
    fields=[
        SimpleField(name="id", type=SearchFieldDataType.String, key=True),
        SearchableField(name="title", type=SearchFieldDataType.String),
        SearchableField(name="content", type=SearchFieldDataType.String),
        SimpleField(name="domain", type=SearchFieldDataType.String, filterable=True, facetable=True),
        SimpleField(name="project", type=SearchFieldDataType.String, filterable=True),
        SearchField(name="content_vector", type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
                    searchable=True, vector_search_dimensions=dims, vector_search_profile_name="hnsw-profile"),
    ],
    vector_search=VectorSearch(algorithms=[HnswAlgorithmConfiguration(name="hnsw")],
                               profiles=[VectorSearchProfile(name="hnsw-profile", algorithm_configuration_name="hnsw")]),
    semantic_search=SemanticSearch(configurations=[SemanticConfiguration(
        name=settings.semantic_config,
        prioritized_fields=SemanticPrioritizedFields(title_field=SemanticField(field_name="title"),
                                                     content_fields=[SemanticField(field_name="content")]))]),
)
SearchIndexClient(settings.azure_search_endpoint, credential).create_or_update_index(index)

vectors = embedder.embed([f"{d.title}. {d.text}" for d in DOCUMENTS])
batch = [{"id": d.id, "title": d.title, "content": d.text, "domain": d.domain,
          "project": d.metadata.get("project", ""), "content_vector": v.tolist()} for d, v in zip(DOCUMENTS, vectors)]
result = SearchClient(settings.azure_search_endpoint, settings.azure_search_index, credential).upload_documents(batch)
print(f"Indexed {sum(r.succeeded for r in result)}/{len(batch)} documents into '{settings.azure_search_index}'")
