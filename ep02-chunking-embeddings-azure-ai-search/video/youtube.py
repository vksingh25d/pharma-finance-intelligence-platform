"""Write YouTube title, description with chapters, tags and pinned comment from the build timeline."""
import json

tl = json.load(open("build/timeline.json"))
chapters = "\n".join(tl["chapters"])
md = f"""# YouTube upload kit — Episode 2

## Title
Chunking, Embeddings & Azure AI Search Vector Index | Enterprise GenAI on Azure Ep 2 (Python)

## Description
Episode 2 of Enterprise GenAI & Agentic AI on Azure. We turn Contoso Pharma R&D and Finance documents
(PDF, Word, Excel, scans) into an AI-ready knowledge base: document processing with Azure AI Document Intelligence,
12+ chunking strategies measured with real retrieval metrics, embeddings and similarity math in Python,
and an Azure AI Search vector index with HNSW, hybrid search (RRF), filters and the semantic ranker.

What you'll learn:
- Enterprise document ingestion architecture on Azure
- Fixed, recursive, semantic, parent-child, contextual, late and proposition chunking
- Cosine vs dot product vs Euclidean vs Manhattan, with Python
- HNSW, IVF, product quantization and vector database trade-offs
- Azure AI Search vector index, hybrid search and security trimming
- 15 interview questions (beginner to architect)

Chapters
{chapters}

Like, subscribe and turn on notifications to follow the full series.

#AzureAI #GenAI #RAG #VectorSearch #Python

## Tags
Azure AI Search, vector search, chunking strategies, embeddings, Azure OpenAI, text-embedding-3, RAG, retrieval augmented generation,
hybrid search, HNSW, semantic chunking, parent child chunking, Document Intelligence, Python, GenAI, Agentic AI, pharma AI

## Pinned comment
Which chunking strategy works best on your documents? Parent-child won our test (MRR 0.82). Tell me your results below!

Total runtime: {int(tl['total'] // 60)}:{int(tl['total'] % 60):02d}
"""
open("build/YOUTUBE.md", "w").write(md)
print(md[:300])
