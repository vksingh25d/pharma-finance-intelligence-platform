"""Episode 2 script: every scene's visuals and narration segments."""
from engine import AZURE, CYAN, GREEN, ORANGE, PINK, PURPLE, RED, SKY

SCENES = [
{"type": "title", "chapter": "Welcome", "lines": ["Document Processing,", "Chunking & Embeddings"],
 "subtitle": "Azure AI Search Vector Indexing", "tags": ["Python", "Azure OpenAI", "Azure AI Search", "Document Intelligence"],
 "lead": 1.2, "say": [
  "Welcome to Episode 2 of Enterprise GenAI and Agentic AI on Azure.",
  "Today we turn raw Contoso Pharma documents into a searchable, AI ready knowledge base: document processing, chunking strategies, embeddings, and vector indexing with Azure AI Search."]},

{"type": "bullets", "chapter": "Overview & Purpose", "title": "Overview & Purpose of This Video",
 "items": [("{Overview}: how enterprise documents become searchable knowledge", "PDF, Word, Excel, OCR, tables and metadata"),
           ("Compare {12+ chunking strategies} with real retrieval metrics", "fixed, recursive, semantic, parent-child, contextual, late chunking"),
           ("Understand {embeddings} and similarity math in plain language", "cosine, dot product, Euclidean, Manhattan"),
           ("Build an {Azure AI Search} vector index with hybrid search", "HNSW, filters, RRF fusion, semantic ranker")],
 "side": {"kind": "box", "title": "Purpose", "color": GREEN, "seg": 5,
          "lines": ["Every RAG answer and agent decision in this series depends on {retrieval quality}.",
                    "Bad chunks in, bad answers out. Today we build the {knowledge layer} of our platform."]},
 "say": ["Here is the overview of this video, and why it matters.",
  "First, we will see how enterprise documents such as PDFs, Word files, Excel workbooks and scanned pages are converted into clean text, tables and metadata.",
  "Second, we will compare more than twelve chunking strategies, and we will measure them with real retrieval metrics, not opinions.",
  "Third, we will demystify embeddings: what a vector is, and how similarity is calculated.",
  "Fourth, we will build an Azure AI Search vector index with hybrid search, filters and ranking.",
  "The purpose is simple. Every RAG answer and every agent decision later in this series depends on retrieval quality. If the chunks are bad, the answers are bad. So in this episode we build the knowledge layer of our platform."]},

{"type": "cards", "chapter": "Overview & Purpose", "title": "Where This Episode Fits in the Series", "cols": 5, "h": 300, "y": 300, "tsize": 30, "bsize": 25,
 "cards": [{"title": "Episode 1", "tag": "DONE", "color": SKY, "body": "Contoso Pharma business case, GenAI fundamentals, Azure AI Foundry architecture"},
           {"title": "Episode 2", "tag": "HERE", "color": GREEN, "body": "{Documents, chunks and vectors}: ingestion, chunking, embeddings, Azure AI Search"},
           {"title": "Episode 3", "tag": "NEXT", "color": AZURE, "body": "RAG architectures and evaluation on top of this index"},
           {"title": "Episode 4", "color": PURPLE, "body": "Agentic AI with LangGraph and MCP tools for R&D and Finance"},
           {"title": "Episode 5", "color": ORANGE, "body": "LLM harness engineering, LLMOps, security and production"}],
 "say": ["This series is one connected journey, built on one application.",
  "In Episode 1 we defined the Contoso Pharma business case and the GenAI fundamentals.",
  "Episode 2, this one, builds the knowledge layer: documents, chunks and vectors.",
  "Episode 3 uses this exact index for retrieval augmented generation and evaluation.",
  "Episode 4 adds LangGraph agents that work on R&D and Finance tasks,",
  "and Episode 5 wraps everything in an evaluation harness and takes it to production."]},

{"type": "bullets", "chapter": "Business Problem", "title": "The Business Problem at Contoso Pharma",
 "items": [("R&D knowledge is scattered across {PDF reports, Word synopses and lab files}", "Projects Alpha to Foxtrot each produce hundreds of documents"),
           ("Finance data lives in {Excel workbooks, invoices and policies}", "Budget vs actual, cost centres, approval limits"),
           ("The best questions {cross both worlds}", "\"Why is Project Alpha over budget, and what did the study find?\""),
           ("Answers must be {traceable to a source} for GxP and audit", "ALCOA+ data integrity, citations required")],
 "side": {"kind": "box", "title": "Today's goal", "color": AZURE, "seg": 5,
          "lines": ["Ingest {6 synthetic document types}", "Chunk, embed and index them", "Answer questions {with sources} in under a second"]},
 "say": ["Let's start with the business problem.",
  "At Contoso Pharma, research knowledge is scattered across PDF research reports, Word study synopses and laboratory files. Projects Alpha through Foxtrot each generate hundreds of documents.",
  "Finance data lives in Excel workbooks, vendor invoices and policy documents.",
  "And the most valuable questions cross both worlds. For example: why is Project Alpha over budget, and what did the latest study actually find?",
  "Because this is a regulated industry, every answer must be traceable back to its source document.",
  "So today's goal: ingest six synthetic document types, chunk them, embed them, index them in Azure AI Search, and answer questions with sources in under a second."]},

{"type": "diagram", "chapter": "Ingestion Architecture", "title": "Azure Document Ingestion Architecture",
 "nodes": {"src": (80, 250, 240, 140, "Source Systems", "SharePoint, LIMS, ERP, CTMS", SKY),
           "blob": (410, 250, 270, 140, "Blob / ADLS Gen2", "raw zone, versioning on", AZURE),
           "eg": (780, 250, 240, 140, "Event Grid", "BlobCreated event", PURPLE),
           "fn": (1130, 250, 280, 140, "Functions / Container Apps Job", "ingestion worker", ORANGE),
           "di": (1130, 500, 280, 150, "AI Document Intelligence", "prebuilt-layout: Markdown, tables, OCR", CYAN),
           "chunk": (780, 500, 240, 150, "Chunker", "structure-aware + metadata", GREEN),
           "aoai": (410, 500, 270, 150, "Azure OpenAI", "text-embedding-3-small", AZURE),
           "search": (80, 500, 240, 150, "Azure AI Search", "vector + keyword index", GREEN),
           "rag": (80, 740, 240, 120, "RAG + Agents", "Episodes 3 to 5", PINK),
           "kv": (1500, 250, 270, 140, "Entra ID + Key Vault", "managed identity, no keys", RED),
           "mon": (1500, 500, 270, 150, "Azure Monitor", "App Insights, logs, alerts", PURPLE)},
 "edges": [("src", "blob", "upload"), ("blob", "eg", "event"), ("eg", "fn", "trigger"), ("fn", "di", "analyze"),
           ("di", "chunk", "markdown"), ("chunk", "aoai", "embed"), ("aoai", "search", "index"), ("search", "rag", "retrieve")],
 "order": [[], ["src", 0, "blob"], [1, "eg", 2, "fn"], [3, "di"], [4, "chunk", 5, "aoai"], [6, "search", 7, "rag"], ["kv", "mon"]],
 "say": ["Here is the end to end ingestion architecture on Azure.",
  "Documents arrive from source systems such as SharePoint, the lab information system and the ERP, and land in Blob Storage or ADLS Gen2, our raw zone, with versioning turned on.",
  "A Blob Created event from Event Grid triggers an ingestion worker, running in Azure Functions or a Container Apps job.",
  "The worker sends each file to Azure AI Document Intelligence. The prebuilt layout model returns Markdown with headings, tables, and OCR text for scanned pages.",
  "Next, our chunker splits that Markdown into structure aware chunks with metadata, and Azure OpenAI turns every chunk into an embedding vector.",
  "Chunks and vectors are written to Azure AI Search, which later serves retrieval for RAG and agents in Episodes 3 to 5.",
  "Across the whole flow, Microsoft Entra ID managed identities and Key Vault remove stored keys, and Azure Monitor with Application Insights tracks every run."]},

{"type": "cards", "chapter": "Document Processing", "title": "Processing Every Document Type", "cols": 3,
 "cards": [{"title": "PDF", "tag": ".pdf", "body": "Text layer via pypdf; {reading order, headings and columns} via the Document Intelligence layout model."},
           {"title": "Word", "tag": ".docx", "body": "Paragraph styles map to {Markdown headings}; keep lists and tables intact."},
           {"title": "Excel", "tag": ".xlsx", "body": "Each sheet becomes a table; {every row keeps its column headers}."},
           {"title": "OCR", "tag": "scans", "body": "Scanned lab notebooks and signed forms need OCR: {prebuilt-read} or {prebuilt-layout}."},
           {"title": "Tables", "tag": "critical", "body": "Extract as Markdown or HTML so numbers keep {row and column meaning}."},
           {"title": "Metadata", "tag": "filters", "body": "Source, domain, doc type, version, {content hash}, access groups."}],
 "say": ["Every document type needs a different extraction approach.",
  "PDFs have a text layer, but reading order, headings and multi column layouts need a layout model such as Document Intelligence.",
  "In Word documents, paragraph styles tell us where the headings are, so we convert them into Markdown structure.",
  "Excel workbooks become tables, one per sheet, and every row must keep its column headers.",
  "Scanned pages, such as signed lab notebooks, need optical character recognition, using the read or layout model.",
  "Tables are critical in pharma and finance. We extract them as Markdown or HTML, so every number keeps its row and column meaning.",
  "And finally, metadata: source, domain, document type, version, a content hash and access groups. Metadata powers filtering, security trimming and re-embedding later."]},

{"type": "code", "chapter": "Document Processing", "title": "Python: Loading Excel and All Documents", "file": "src/pharma_ai/ingestion/loaders.py", "fsize": 21,
 "code": r'''
def load_xlsx(path: Path) -> str:
    """Each sheet becomes a Markdown table so rows stay intact."""
    parts = []
    for ws in load_workbook(path, data_only=True).worksheets:
        rows = [["" if v is None else str(v) for v in r]
                for r in ws.iter_rows(values_only=True)]
        header, body = rows[0], rows[1:]
        parts.append(f"## Sheet: {ws.title}")
        parts.append("| " + " | ".join(header) + " |")
        parts.append("|" + "---|" * len(header))
        parts.extend("| " + " | ".join(r) + " |" for r in body)
    return "\n".join(parts)

def load_documents(folder: Path) -> list[Document]:
    docs = []
    for path in sorted(folder.iterdir()):
        loader = LOADERS.get(path.suffix.lower())
        if loader is None:
            continue
        text = loader(path).strip()
        docs.append(Document(path.stem, text, _metadata(path, text)))
    return docs
''', "groups": [(1, 6, 1), (7, 12, 2), (14, 22, 3)],
 "notes": [(1, "openpyxl", "Read cell {values}, not formulas, from every worksheet."),
           (2, "Markdown table", "Header and separator rows keep the {column meaning} for chunking."),
           (3, "One entry point", "A loader per extension, plus {metadata} for every document.")],
 "say": ["Here is the real Python code from our project.",
  "The Excel loader uses openpyxl with data only set to true, so we read the calculated values rather than formulas, for every worksheet.",
  "Each sheet becomes a Markdown table, with a header row and a separator row, so the column meaning travels with the numbers.",
  "Load documents picks a loader by file extension, PDF, Word, Excel, Markdown or text, and attaches metadata to every document."]},

{"type": "bullets", "chapter": "Chunking Fundamentals", "title": "What Is a Chunk, and Why Chunk at All?", "size": 32, "gap": 18,
 "items": [("A {chunk} is the unit we embed, retrieve and show to the LLM", "Typically 100 to 1,000 tokens, with metadata attached"),
           ("{Too large}: one vector blurs many topics, precision drops, cost rises", None),
           ("{Too small}: context is lost, e.g. a number without its table header", None),
           ("{Overlap} repeats tokens across boundaries so facts are not cut in half", "Common starting point: 10 to 20 percent"),
           ("text-embedding-3 accepts up to {8,191 tokens} per input", "Retrieval chunks are kept much smaller for precision")],
 "side": {"kind": "box", "title": "1 token ≈ ¾ word", "color": PURPLE, "seg": 6,
          "lines": ["1,000 tokens ≈ 750 English words", "We count tokens with {tiktoken cl100k_base}, the tokenizer of the text-embedding-3 models"]},
 "say": ["Before we compare strategies: what exactly is a chunk?",
  "A chunk is the unit of text that we embed, retrieve, and finally show to the language model. It usually holds between one hundred and one thousand tokens, plus metadata.",
  "If chunks are too large, one vector has to represent many topics, so precision drops, and every prompt costs more.",
  "If chunks are too small, they lose context. A number like ninety eight point four means nothing without its table header.",
  "Overlap repeats a few tokens across chunk boundaries, so a fact is not cut in half. Ten to twenty percent is a common starting point.",
  "Azure OpenAI's text embedding 3 models accept up to eight thousand one hundred and ninety one tokens per input, but for precise retrieval our chunks are much smaller.",
  "A quick rule of thumb: one token is about three quarters of an English word, and we count tokens with tiktoken."]},

{"type": "cards", "chapter": "Chunking Strategies", "title": "Chunking Strategies 1/2: Size-Based & Structural", "cols": 4, "tsize": 28, "bsize": 23,
 "cards": [{"title": "Fixed-size", "tag": "baseline", "body": "Cut every N characters. Fast, but {splits sentences and tables}."},
           {"title": "Sliding window", "tag": "overlap", "body": "Fixed windows with overlap, e.g. {400 chars, step 300}."},
           {"title": "Token-based", "tag": "tiktoken", "body": "Windows measured in {model tokens}: predictable cost and limits."},
           {"title": "Sentence", "tag": "nlp", "body": "Pack {whole sentences} up to a token budget."},
           {"title": "Paragraph", "tag": "simple", "body": "Split on blank lines: the {author's own boundaries}."},
           {"title": "Recursive", "tag": "popular", "body": "Headings, then paragraphs, lines, sentences, words: {largest boundary first}."},
           {"title": "Markdown / HTML / JSON", "tag": "structure", "body": "Split by headings, tags or keys and {keep the heading path}."},
           {"title": "Table-aware", "tag": "finance", "body": "Row groups with the {header repeated} in every chunk."}],
 "say": ["Let's walk through the chunking strategies, starting with size based and structural methods.",
  "Fixed size chunking simply cuts every N characters. It is fast, but it splits sentences and tables in the middle.",
  "A sliding window adds overlap, for example four hundred characters, stepping forward three hundred each time.",
  "Token based chunking measures windows in model tokens, which makes cost and model limits predictable.",
  "Sentence based chunking packs whole sentences until a token budget is reached.",
  "Paragraph based chunking splits on blank lines, respecting the author's own boundaries.",
  "Recursive character splitting tries the biggest boundary first: headings, then paragraphs, lines, sentences, and finally words. It is the most popular default.",
  "Structure aware chunking uses Markdown headings, HTML tags or JSON keys, and keeps the heading path as context.",
  "And table aware chunking groups table rows and repeats the header in every chunk, which is essential for finance data."]},

{"type": "cards", "chapter": "Chunking Strategies", "title": "Chunking Strategies 2/2: Semantic & Advanced", "cols": 4, "tsize": 28, "bsize": 23,
 "cards": [{"title": "Semantic", "tag": "embeddings", "body": "Embed sentences; split where {neighbour similarity drops}."},
           {"title": "Parent-child", "tag": "precision", "body": "Search small children, {return the larger parent} section."},
           {"title": "Hierarchical", "tag": "multi-level", "body": "Document, section, paragraph tree; {retrieve at the right level}."},
           {"title": "Contextual", "tag": "latest", "body": "Prepend an {LLM-written context line} to each chunk before embedding."},
           {"title": "Late chunking", "tag": "latest", "body": "Embed the {whole document first}, then pool token vectors per chunk."},
           {"title": "Proposition-based", "tag": "LLM", "body": "An LLM rewrites text into {atomic, self-contained facts}."},
           {"title": "Agentic chunking", "tag": "emerging", "body": "An LLM agent {chooses boundaries} and titles per document type."},
           {"title": "Multimodal", "tag": "GPT-4o", "body": "Figures and charts {described by a vision model}, then indexed."}],
 "say": ["Now the semantic and advanced strategies, including the latest techniques.",
  "Semantic chunking embeds every sentence, and starts a new chunk where the similarity between neighbouring sentences drops.",
  "Parent child chunking searches small child chunks for precision, but returns the larger parent section to the model for context.",
  "Hierarchical chunking builds a tree of document, section and paragraph, so retrieval can work at the right level.",
  "Contextual chunking prepends a short, LLM written description of where the chunk comes from, before embedding it.",
  "Late chunking embeds the whole document first with a long context model, then pools the token vectors for each chunk, so every chunk carries document context.",
  "Proposition based chunking asks an LLM to rewrite text into atomic, self contained facts.",
  "Agentic chunking lets an LLM agent choose the boundaries and titles for each document type.",
  "And multimodal chunking describes figures and charts with a vision model such as GPT-4o, so images become searchable too."]},

{"type": "code", "chapter": "Chunking in Python", "title": "Python: Recursive Chunking", "file": "src/pharma_ai/chunking/strategies.py", "fsize": 21,
 "code": r'''
SEPARATORS = ("\n## ", "\n\n", "\n", ". ", " ")

def recursive(doc: Document, max_tokens: int = 128) -> list[Chunk]:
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
''', "groups": [(1, 1, 1), (3, 7, 2), (8, 16, 3), (17, 23, 4)],
 "notes": [(1, "Separators", "From {largest} to smallest: heading, paragraph, line, sentence, word."),
           (2, "Base case", "Small enough? Keep it. Otherwise try the {next separator}."),
           (3, "Greedy packing", "Merge parts while they fit the {token budget}."),
           (4, "Recursion", "Only oversized pieces are {split again} with finer separators.")],
 "say": ["Let's implement recursive chunking in Python.",
  "We define separators from largest to smallest: a Markdown heading, a blank line, a line break, a sentence end, and finally a space.",
  "If the text already fits the token budget, we keep it. Otherwise we split on the current separator.",
  "We greedily pack neighbouring parts together while they still fit the budget, counting tokens with tiktoken.",
  "Only a piece that is still too large is split again, recursively, with the next, finer separator. That is why this method keeps sections and sentences intact."]},

{"type": "code", "chapter": "Chunking in Python", "title": "Python: Semantic Chunking", "file": "src/pharma_ai/chunking/strategies.py", "fsize": 21,
 "code": r'''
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
''', "groups": [(1, 6, 1), (7, 9, 2), (10, 17, 3)],
 "notes": [(1, "Sentences", "Split the document into sentences first."),
           (2, "Similarity", "Normalised vectors, so the {dot product is cosine} similarity."),
           (3, "Breakpoints", "Start a new chunk where similarity falls into the {lowest 25%}.")],
 "say": ["Semantic chunking uses meaning instead of size.",
  "First we split the document into sentences.",
  "We embed every sentence. Because our vectors are normalised, the dot product of two neighbours is their cosine similarity.",
  "Wherever the similarity falls into the lowest twenty five percent, the topic has probably changed, so we start a new chunk."]},

{"type": "code", "chapter": "Chunking in Python", "title": "Python: Parent-Child & Contextual Chunking", "file": "src/pharma_ai/chunking/strategies.py", "fsize": 21,
 "code": r'''
def parent_child(
    doc: Document, child_tokens: int = 64
) -> tuple[list[Chunk], list[Chunk]]:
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
    m = doc.metadata
    ctx = f"[{m['domain']} | {m['doc_type']} | {m['source']}]"
    for c in chunks:
        prior = c.metadata.get("embed_text", c.text)
        c.metadata["embed_text"] = f"{ctx} {prior}"
        c.metadata["strategy"] += "+context"
    return chunks
''', "groups": [(1, 4, 1), (5, 12, 2), (14, 21, 3)],
 "notes": [(1, "Parents", "One parent per {heading section}."),
           (2, "Children", "64-token children with overlap, each linked by {parent_id}."),
           (3, "Context", "Embed {context + text}; production uses an LLM-written context line.")],
 "say": ["Parent child and contextual chunking are two of the most effective modern patterns.",
  "Parents are the heading sections of each document.",
  "Each parent is split into sixty four token children with a small overlap. Every child stores its parent I D, so we search on the precise child but hand the full parent section to the language model.",
  "Contextual chunking prepends a context line before embedding. Here it is simple metadata. In production, a small model such as GPT-4o mini writes one sentence explaining where the chunk fits in the document."]},
]

# ------------------------------------------------------------------ Part B
import os as _os

_OUT = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "outputs")


def _out(name):
    return open(_os.path.join(_OUT, name)).read().rstrip("\n")


_CMP = "$ python scripts/compare_chunking.py\n" + _out("compare_chunking.txt")
_EMB = "$ python scripts/embeddings_demo.py\n" + _out("embeddings_demo.txt")
_RUN = "$ python scripts/run_pipeline.py\n" + _out("run_pipeline.txt")
_RUN_N = len(_RUN.split("\n"))

SCENES += [
{"type": "terminal", "chapter": "Chunking Experiment", "title": "Experiment: 9 Strategies, 15 Golden Questions", "file": "bash  —  pharma_ai_platform", "fsize": 23,
 "code": _CMP, "groups": [(1, 1, 1), (2, len(_CMP.split("\n")), 2)],
 "notes": [(1, "Golden set", "15 questions with {known answers} across R&D and Finance documents."),
           (2, "Metrics", "{hit@k}: answer in the top k. {MRR@5}: one over the rank of the first correct chunk.")],
 "say": ["Now the experiment. We ran nine chunking strategies against fifteen golden questions about Contoso Pharma documents, each with a known answer.",
  "The script runs offline with a local MiniLM embedding model, so anyone can reproduce it without an Azure subscription.",
  "Hit at one means the right chunk ranked first. Hit at three means it was somewhere in the top three. And M R R rewards ranking the right chunk higher."]},

{"type": "bars", "chapter": "Chunking Experiment", "title": "Results: Mean Reciprocal Rank (MRR@5)", "metric": "Higher is better  ·  local MiniLM embeddings  ·  15 golden questions",
 "bars": [("Parent-child", 0.82), ("Recursive 128", 0.78), ("Markdown header", 0.78), ("Token 128/16", 0.74), ("Sliding 400/100", 0.72),
          ("Semantic", 0.67), ("Structure+context", 0.66), ("Fixed 400 chars", 0.64), ("Sentence 128", 0.62)],
 "max": 1.0, "maxw": 1050, "best": {0}, "y": 270, "bh": 50, "gap": 16,
 "say": ["Here are the results, ranked by mean reciprocal rank.",
  "Parent child chunking wins with zero point eight two. Recursive and Markdown header chunking tie at zero point seven eight, clearly ahead of fixed size windows at zero point six four."]},

{"type": "bullets", "chapter": "Chunking Experiment", "title": "What the Experiment Teaches Us", "size": 32, "gap": 16,
 "items": [("{Structure wins}: recursive and heading-aware chunks beat fixed windows", "MRR 0.78 versus 0.64"),
           ("{Parent-child} gives the best of both: precise search, full context", "MRR 0.82, hit@3 0.93"),
           ("{Semantic} found answers in the top 3 (0.93) but ranked them lower", None),
           ("A plain metadata prefix {did not help} (0.66): contextual chunking needs LLM-written context", None),
           ("{Always measure} on your own documents and your Azure embedding model", "Small synthetic corpus and a local model: treat the numbers as directional")],
 "say": ["So what does this teach us?",
  "Structure wins. Chunks that follow headings and natural boundaries beat blind fixed size windows.",
  "Parent child chunking gives the best of both worlds: precise matching on small children, and full context from the parent.",
  "Semantic chunking found the answer in the top three for ninety three percent of questions, but it ranked it lower.",
  "Interesting: adding a simple metadata prefix did not help here. Real contextual chunking needs an LLM to write meaningful context.",
  "The most important lesson: always measure on your own documents, with your own Azure embedding model. This corpus is small, so treat these numbers as directional."]},

{"type": "cards", "chapter": "Embeddings", "title": "Embeddings Explained Simply", "cols": 3,
 "cards": [{"title": "Embedding", "tag": "vector", "body": "A list of numbers that {captures meaning}. Similar text lands close together."},
           {"title": "Word, sentence, document", "tag": "levels", "body": "From word vectors such as word2vec to {sentence and document} embeddings from transformers."},
           {"title": "Dense vs sparse", "tag": "types", "body": "{Dense}: every dimension carries meaning. {Sparse}: mostly zeros, keyword weights such as BM25 or SPLADE."},
           {"title": "Contextual", "tag": "transformers", "body": "Same word, different vector by context: {'cell' in biology vs Excel}."},
           {"title": "Dimensions", "tag": "size", "body": "384 (MiniLM), {1,536} (3-small), {3,072} (3-large). More dimensions, more storage."},
           {"title": "Normalisation", "tag": "L2", "body": "Scale every vector to length 1, so {dot product equals cosine}."}],
 "say": ["Now, embeddings, explained simply.",
  "An embedding is a list of numbers that captures the meaning of text. Texts with similar meaning land close together in that space.",
  "Embeddings exist at different levels: older word vectors such as word2vec, and modern sentence and document embeddings produced by transformer models.",
  "Dense embeddings use every dimension. Sparse vectors are mostly zeros and represent keyword weights, like BM25 or SPLADE.",
  "Modern embeddings are contextual. The word cell gets a different vector in a biology report than in an Excel guide.",
  "Dimensions vary by model: three hundred eighty four for MiniLM, one thousand five hundred thirty six for text embedding 3 small, and three thousand seventy two for the large model.",
  "And normalisation scales every vector to length one, so the dot product becomes exactly the cosine similarity."]},

{"type": "terminal", "chapter": "Embeddings", "title": "Python Demo: Similarity Metrics", "file": "bash  —  pharma_ai_platform", "fsize": 22,
 "code": _EMB, "groups": [(1, 4, 1), (5, len(_EMB.split("\n")), 2)],
 "notes": [(1, "Three sentences", "S1: ALX-101 reduced lung fibrosis. S2: kinase inhibitor slowed lung scarring. S3: an {invoice on hold}."),
           (2, "Meaning, not words", "S1 and S2 share almost no words yet score highest: {0.448} vs 0.212 and 0.076."),
           (3, "Distances", "Normalised vectors: {cosine = dot}. Euclidean and Manhattan: {lower is closer}.")],
 "say": ["Let's prove it with Python. We embed three sentences: two about the drug A L X one oh one reducing lung scarring, and one about a vendor invoice.",
  "Each vector has three hundred eighty four dimensions, and its length is exactly one because it is normalised.",
  "The two scientific sentences share almost no words, yet they have the highest similarity. The invoice sentence is far away. That is semantic search.",
  "Notice that cosine and dot product are identical for normalised vectors, while Euclidean and Manhattan are distances, where lower means closer."]},

{"type": "table", "chapter": "Embeddings", "title": "Similarity Metrics Compared", "fsize": 25,
 "header": ["Metric", "Idea", "Range", "Use when"], "widths": [330, 450, 450, 530],
 "rows": [["Cosine similarity", "angle between vectors", "-1 to 1, higher = closer", "default for text embeddings"],
          ["Dot product", "sum of products", "unbounded", "normalised vectors (= cosine)"],
          ["Euclidean (L2)", "straight-line distance", "0 and up, lower = closer", "spatial or image features"],
          ["Manhattan (L1)", "sum of absolute differences", "0 and up, lower = closer", "robust to single outliers"]],
 "segs": [1, 2, 3, 4], "hl": {0},
 "note": "{Similarity thresholds} are model-specific: calibrate a 'no good match' cut-off on your golden set instead of guessing.", "note_seg": 5,
 "say": ["Here are the four similarity metrics side by side.",
  "Cosine similarity measures the angle between vectors. It is the default for text embeddings.",
  "Dot product is the sum of element wise products. On normalised vectors it equals cosine, and it is cheaper to compute.",
  "Euclidean distance is the straight line distance between points.",
  "Manhattan distance sums the absolute differences along each dimension.",
  "And similarity thresholds are model specific, so calibrate your no good match cut off on a golden set, rather than guessing."]},

{"type": "table", "chapter": "Embeddings", "title": "Choosing an Embedding Model on Azure", "fsize": 25,
 "header": ["Model", "Dimensions", "Max input", "Notes"], "widths": [470, 330, 300, 660],
 "rows": [["text-embedding-3-small", "1,536 (reducible)", "8,191 tokens", "best cost / quality default"],
          ["text-embedding-3-large", "3,072 (reducible)", "8,191 tokens", "highest quality, strong multilingual"],
          ["text-embedding-ada-002", "1,536 (fixed)", "8,191 tokens", "previous generation: plan migration"],
          ["all-MiniLM-L6-v2 (local)", "384", "256 word pieces", "offline demo in this episode"]],
 "segs": [1, 2, 3, 4], "hl": {0},
 "note": "The {dimensions} parameter shortens text-embedding-3 vectors, for example 3,072 to 1,024, cutting storage and search cost. Never mix vectors from different models in one index.", "note_seg": 5,
 "say": ["Which embedding model should you use on Azure?",
  "Text embedding 3 small, with one thousand five hundred thirty six dimensions, is the best cost and quality default. It is the one our platform uses.",
  "Text embedding 3 large has three thousand seventy two dimensions, and gives the highest quality, including multilingual content.",
  "Ada zero zero two is the previous generation, so plan a migration.",
  "And the local MiniLM model, with three hundred eighty four dimensions, powers our offline demo.",
  "Text embedding 3 models also accept a dimensions parameter, so you can shorten vectors to save storage. One rule: never mix vectors from different models in the same index."]},

{"type": "code", "chapter": "Embeddings", "title": "Python: Azure OpenAI Embeddings with Entra ID", "file": "src/pharma_ai/embeddings/embedder.py", "fsize": 19,
 "code": r'''
def __init__(self, batch_size: int = 64):
    token_provider = get_bearer_token_provider(
        DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default"
    )
    self.client = AzureOpenAI(
        azure_endpoint=settings.azure_openai_endpoint,
        api_version=settings.azure_openai_api_version,
        azure_ad_token_provider=token_provider,
    )

def embed(self, texts: list[str]) -> np.ndarray:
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
''', "groups": [(1, 9, 1), (11, 21, 2), (22, 25, 3)],
 "notes": [(1, "Entra ID auth", "{Managed identity} or az login: no API keys in code or config."),
           (2, "Batching", "Up to 64 texts per call; the {dimensions} parameter sets the vector size."),
           (3, "Resilience", "Retry {HTTP 429} rate limits with exponential backoff.")],
 "say": ["Here is the production embedder for Azure OpenAI.",
  "Authentication uses Microsoft Entra I D through Default Azure Credential. In Azure it picks up the managed identity, on your laptop it uses az login. No API keys anywhere.",
  "Texts are sent in batches of sixty four, using our deployment name and the dimensions parameter.",
  "If Azure OpenAI returns HTTP four twenty nine, rate limited, we back off exponentially and retry."]},

{"type": "cards", "chapter": "Vector Search & ANN", "title": "Nearest Neighbour Search: Exact vs Approximate", "cols": 3,
 "cards": [{"title": "Exact k-NN", "tag": "exhaustive", "body": "Compare the query with {every vector}. Perfect recall, cost grows linearly. Azure: exhaustiveKnn."},
           {"title": "Approximate (ANN)", "tag": "scale", "body": "Trade a little recall for {large speed-ups}; tunable per query."},
           {"title": "HNSW", "tag": "graph", "body": "Layered small-world {graph}; greedy hops from coarse to fine layers. Params m, efConstruction, efSearch."},
           {"title": "IVF", "tag": "clusters", "body": "Inverted file: {cluster} vectors and search only the nearest clusters (nprobe)."},
           {"title": "Product quantization", "tag": "compression", "body": "Split vectors into sub-vectors and store {short codes}: far less memory."},
           {"title": "Quantization in Azure", "tag": "latest", "body": "{Scalar (int8)} and {binary} compression with rescoring on full vectors."}],
 "say": ["How does a vector index find the nearest chunks quickly?",
  "Exact k nearest neighbour search compares the query with every single vector. Recall is perfect, but the cost grows with every document. Azure calls this exhaustive K N N.",
  "Approximate nearest neighbour search trades a little recall for a large speed up, and you can tune that trade off.",
  "H N S W, hierarchical navigable small world, builds a layered graph. A query hops greedily from coarse upper layers down to fine lower layers. Its main parameters are m, ef construction and ef search.",
  "I V F, the inverted file index, clusters vectors and only searches the clusters closest to the query.",
  "Product quantization splits each vector into pieces and stores short codes, which cuts memory dramatically.",
  "And Azure AI Search supports scalar and binary quantization, with optional rescoring on the original full precision vectors."]},

{"type": "table", "chapter": "Vector Search & ANN", "title": "Vector Databases Compared", "fsize": 23, "rh": 64,
 "header": ["Engine", "Type", "Strengths", "Consider when"], "widths": [400, 250, 600, 510],
 "rows": [["Azure AI Search", "managed PaaS", "hybrid + semantic ranker, Entra ID, private link", "Azure enterprise RAG (our choice)"],
          ["PostgreSQL pgvector", "extension", "SQL joins + vectors, HNSW / IVFFlat", "data already in PostgreSQL"],
          ["FAISS", "library", "very fast, GPU, IVF / PQ / HNSW", "in-process research, batch jobs"],
          ["ChromaDB", "embedded DB", "simple local developer experience", "prototypes and notebooks"],
          ["Qdrant / Weaviate / Milvus", "open source DBs", "payload filters, horizontal scale-out", "self-hosted, e.g. on AKS"],
          ["Pinecone", "SaaS", "serverless vector database", "multi-cloud SaaS teams"]],
 "segs": [1, 2, 2, 2, 3, 3], "hl": {0},
 "say": ["There are many vector databases. Here is how they compare.",
  "Azure AI Search is a managed service with hybrid search, a semantic ranker, Entra I D and private networking. It is our choice for this enterprise platform.",
  "PostgreSQL with pgvector is great when your data already lives in Postgres. FAISS is a very fast library for in process and batch work, and ChromaDB is perfect for local prototypes.",
  "Qdrant, Weaviate and Milvus are strong open source options to self host, for example on A K S, and Pinecone is a serverless SaaS option."]},

{"type": "code", "chapter": "Azure AI Search Index", "title": "Python: Azure AI Search Vector Index Schema", "file": "src/pharma_ai/search/azure_index.py", "fsize": 20,
 "code": r'''
SearchField(
    name="content_vector",
    type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
    searchable=True,
    vector_search_dimensions=dimensions,
    vector_search_profile_name="pharma-hnsw-profile",
),

hnsw = HnswParameters(m=4, ef_construction=400, ef_search=500, metric="cosine")
vector_search = VectorSearch(
    algorithms=[HnswAlgorithmConfiguration(name="pharma-hnsw", parameters=hnsw)],
    profiles=[VectorSearchProfile(name="pharma-hnsw-profile",
                                  algorithm_configuration_name="pharma-hnsw")],
)
''', "groups": [(1, 7, 1), (9, 14, 2)],
 "notes": [(1, "Vector field", "Collection(Edm.Single) whose {dimensions} match the embedding model."),
           (2, "HNSW profile", "{m}: links per node. {efConstruction} / {efSearch}: build and query breadth. Metric: cosine."),
           (2, "Also in the index", "Filterable metadata, {allowed_groups} for security trimming, a semantic configuration.")],
 "say": ["Now the Azure AI Search index, using the azure search documents Python SDK.",
  "The vector field is a collection of single precision floats. Its dimensions must match the embedding model, and it points to a vector search profile.",
  "The profile uses the H N S W algorithm with cosine similarity. M controls the number of graph links per node, and ef construction and ef search control how broadly the graph is explored while building and while querying. The index also holds filterable metadata, allowed groups for security trimming, and a semantic configuration."]},

{"type": "diagram", "chapter": "Azure AI Search Index", "title": "Hybrid Search with Reciprocal Rank Fusion",
 "nodes": {"q": (80, 430, 230, 140, "User query", "\"Project Alpha actual spend?\"", SKY),
           "emb": (420, 280, 260, 130, "Embed query", "Azure OpenAI", AZURE),
           "vec": (790, 280, 270, 130, "Vector search", "HNSW top k", CYAN),
           "bm": (790, 590, 270, 130, "Keyword search", "BM25 full text", ORANGE),
           "rrf": (1170, 430, 250, 140, "RRF fusion", "score = sum 1 / (60 + rank)", PURPLE),
           "sem": (1530, 280, 240, 130, "Semantic ranker", "optional rerank", GREEN),
           "res": (1530, 590, 240, 130, "Top results", "with source + section", SKY)},
 "edges": [("q", "emb", ""), ("emb", "vec", "vector"), ("q", "bm", "text"), ("vec", "rrf", ""), ("bm", "rrf", ""),
           ("rrf", "sem", "top 50"), ("sem", "res", "")],
 "order": [[], ["q", 0, "emb", 1, "vec"], [2, "bm"], [3, 4, "rrf"], [5, "sem", 6, "res"]],
 "note": "Vector and keyword queries run {in parallel}; filters such as {domain eq 'Finance'} apply to both before fusion.", "note_seg": 5,
 "say": ["Hybrid search is the recommended retrieval pattern in Azure AI Search.",
  "The user's question is embedded with Azure OpenAI, and a vector query searches the H N S W graph.",
  "In parallel, the same text runs as a keyword query with B M 25. Keywords catch exact identifiers such as cost centre R D forty four ten, or batch B one oh two.",
  "Reciprocal rank fusion merges both result lists. Each document scores one over sixty plus its rank in each list, so documents that rank well in both rise to the top.",
  "Optionally, the semantic ranker reranks the top fifty results with a language model, and adds captions.",
  "Filters, such as domain equals Finance, apply to both queries, which is also how we implement security trimming."]},

{"type": "cards", "chapter": "Azure AI Search Index", "title": "Latest Azure AI Search Capabilities", "cols": 3,
 "cards": [{"title": "Integrated vectorization", "tag": "indexer", "body": "Indexer + skillset chunk and embed {inside the service}; a vectorizer embeds queries."},
           {"title": "Document Layout skill", "tag": "skill", "body": "Document Intelligence layout inside the skillset for {Markdown-aware chunking}."},
           {"title": "Text Split skill", "tag": "skill", "body": "Pages or sentences with {maximumPageLength} and {pageOverlapLength}."},
           {"title": "Azure OpenAI Embedding skill", "tag": "skill", "body": "Calls your {embedding deployment} for every chunk during indexing."},
           {"title": "Vector compression", "tag": "cost", "body": "{Scalar or binary quantization}, rescoring, and truncated dimensions."},
           {"title": "Semantic ranker", "tag": "quality", "body": "Reranks the top 50 hybrid results; adds {captions and answers}."}],
 "say": ["Azure AI Search also offers low code options that replace parts of our Python pipeline.",
  "Integrated vectorization lets an indexer and a skillset chunk and embed documents inside the service, and a vectorizer embeds queries at search time.",
  "The Document Layout skill brings Document Intelligence into the skillset, for Markdown aware chunking.",
  "The Text Split skill chunks by pages or sentences, with a maximum page length and an overlap length.",
  "The Azure OpenAI Embedding skill calls your embedding deployment for every chunk.",
  "Vector compression, with scalar or binary quantization and truncated dimensions, reduces storage cost.",
  "And the semantic ranker reranks hybrid results and can return captions and answers. Choose code first or integrated, depending on how much control you need."]},

{"type": "terminal", "chapter": "End-to-End Pipeline", "title": "Running the Complete Pipeline", "file": "bash  —  pharma_ai_platform", "fsize": 19,
 "code": _RUN, "groups": [(1, 8, 1), (9, 11, 2), (12, _RUN_N - 2, 3), (_RUN_N - 1, _RUN_N, 4)],
 "say": ["Let's run the complete pipeline end to end.",
  "It loads six documents in five formats, a PDF, a Word file, an Excel workbook, Markdown and text, and counts their tokens.",
  "It creates twenty nine structure aware chunks and embeds them.",
  "Then hybrid search answers three questions, each with its source document. The Project Alpha spend question uses a Finance only metadata filter, and finds the exact row in the budget workbook.",
  "This offline run finishes in seconds. With the Azure environment variables set, the same script creates the Azure AI Search index and uploads every vector."]},

{"type": "bullets", "chapter": "Enterprise Design", "title": "Enterprise Design: Versions, Re-embedding, Access", "size": 31, "gap": 14,
 "items": [("Store a {content hash} per document and re-embed only when it changes", "needs_reembedding() keeps nightly runs cheap"),
           ("Keep {version} and {ingested_at}; remove stale chunks by document id", None),
           ("New embedding model? Build a {new index side by side}, backfill, then switch", "Vectors from different models are not comparable"),
           ("{Security trimming}: filter on allowed_groups from the user's Entra ID groups", "R&D users never retrieve Finance-only chunks"),
           ("Keep {source, section and page} for citations and GxP audit trails", None)],
 "say": ["Now the enterprise design decisions that tutorials usually skip.",
  "Store a content hash for every document, and only re-embed documents whose content actually changed. That keeps nightly ingestion cheap.",
  "Track the version and ingestion time of every chunk, and remove stale chunks when a document is replaced.",
  "When you upgrade the embedding model, build a new index side by side, backfill it, test it, and only then switch traffic, because vectors from different models are not comparable.",
  "Security trimming filters results on the user's Microsoft Entra I D groups, so an R&D scientist never retrieves Finance only content.",
  "And always keep source, section and page metadata, so every answer can cite its evidence for GxP audits."]},

{"type": "cards", "chapter": "Performance & Security", "title": "Performance, Failure Scenarios & Security", "cols": 3,
 "cards": [{"title": "Throughput", "tag": "scale", "body": "Batch embeddings, parallel workers, respect {TPM quotas}, retry 429s."},
           {"title": "Latency", "tag": "speed", "body": "Tune efSearch, fewer dimensions, {semantic ranker only when needed}."},
           {"title": "Cost", "tag": "FinOps", "body": "3-small with reduced dimensions, compression, {re-embed only changes}."},
           {"title": "Failure modes", "tag": "resilience", "body": "Corrupt PDFs, OCR noise, timeouts: {dead-letter queue} on Service Bus plus alerts."},
           {"title": "Network security", "tag": "zero trust", "body": "{Private endpoints}, no public access, managed identity, Key Vault."},
           {"title": "Data protection", "tag": "GxP", "body": "Detect PII, {RBAC} on indexes, audit logs, ALCOA+ integrity."}],
 "say": ["Finally, performance, failure scenarios and security.",
  "For throughput, batch your embedding calls, run parallel workers, and stay within your tokens per minute quota.",
  "For latency, tune ef search, use fewer dimensions, and call the semantic ranker only when it adds value.",
  "For cost, use text embedding 3 small with reduced dimensions, compress vectors, and re-embed only what changed.",
  "Plan for failure: corrupt PDFs, noisy OCR and timeouts go to a dead letter queue on Azure Service Bus, with alerts in Azure Monitor.",
  "Secure the network with private endpoints, disable public access, and use managed identities with Key Vault.",
  "And protect data: detect personal information, apply role based access to indexes, and keep audit logs for ALCOA plus data integrity."]},

{"type": "bullets", "chapter": "Summary", "title": "Summary & Implementation Status", "size": 32, "gap": 16,
 "items": [("Documents become Markdown, tables and metadata with {Document Intelligence}", None),
           ("We compared {9 chunking strategies}: parent-child and structure-aware won", None),
           ("Embeddings and similarity metrics in Python; {text-embedding-3} on Azure", None),
           ("{Azure AI Search} index with HNSW, hybrid RRF, filters and semantic ranker", None),
           ("Status: the {knowledge layer is complete} and ready for RAG", "Next in the series: RAG architectures and evaluation in Episode 3")],
 "say": ["Let's recap what we built today.",
  "We turned PDFs, Word files, Excel workbooks and text into Markdown, tables and metadata.",
  "We compared nine chunking strategies with real metrics, and parent child and structure aware chunking came out on top.",
  "We explained embeddings and similarity metrics in Python, and chose text embedding 3 on Azure OpenAI.",
  "We designed an Azure AI Search index with H N S W, hybrid search, filters and the semantic ranker.",
  "The knowledge layer of the Contoso Pharma platform is now complete. In Episode 3, we use this index to build and evaluate retrieval augmented generation."]},

{"type": "bullets", "chapter": "Interview Questions", "title": "Interview Questions: Beginner", "size": 30, "gap": 10,
 "items": [("What is a chunk, and why do we chunk documents?", "The unit of retrieval: fits the context window and improves precision"),
           ("What is an embedding?", "A vector of numbers that captures the meaning of text"),
           ("Why add overlap between chunks?", "So facts are not cut in half at chunk boundaries"),
           ("What is cosine similarity?", "Angle-based similarity from -1 to 1; higher means closer"),
           ("What does Azure AI Search store for vector search?", "Vector fields plus searchable text and filterable metadata")],
 "say": ["Let's finish with interview questions. Pause the video and try to answer each one first. Beginner level.",
  "One. What is a chunk, and why do we chunk documents? It is the unit of retrieval. It fits the context window and improves precision.",
  "Two. What is an embedding? A vector of numbers that captures the meaning of text.",
  "Three. Why add overlap between chunks? So that facts are not cut in half at the boundaries.",
  "Four. What is cosine similarity? An angle based similarity from minus one to one, where higher means closer.",
  "Five. What does Azure AI Search store for vector search? Vector fields, plus searchable text and filterable metadata."]},

{"type": "bullets", "chapter": "Interview Questions", "title": "Interview Questions: Intermediate", "size": 30, "gap": 10,
 "items": [("Recursive vs semantic chunking: when would you use each?", "Recursive as the structural default; semantic for long text with topic shifts"),
           ("How do you chunk Excel sheets and other tables?", "Row groups with the header repeated; embed rows as column: value text"),
           ("Why normalise embeddings?", "Dot product then equals cosine: consistent, faster scoring"),
           ("What is hybrid search, and how does RRF work?", "Vector + BM25 lists merged by the sum of 1 / (k + rank)"),
           ("How do metadata filters enable security trimming?", "Filter on allowed groups taken from the user's Entra ID token")],
 "say": ["Intermediate level.",
  "One. Recursive versus semantic chunking: when would you use each? Recursive is the structural default. Semantic helps with long text that shifts topics.",
  "Two. How do you chunk Excel sheets and other tables? Group rows, repeat the header, and embed each row as column and value text.",
  "Three. Why normalise embeddings? Because the dot product then equals cosine similarity, which is consistent and faster.",
  "Four. What is hybrid search, and how does reciprocal rank fusion work? Vector and B M 25 result lists are merged by summing one over k plus rank.",
  "Five. How do metadata filters enable security trimming? We filter on allowed groups taken from the user's Entra I D token."]},

{"type": "bullets", "chapter": "Interview Questions", "title": "Interview Questions: Advanced Architecture", "size": 30, "gap": 10,
 "items": [("Design a zero-downtime upgrade to a new embedding model", "Side-by-side index, backfill, evaluate on a golden set, then switch"),
           ("How do you tune HNSW for recall versus latency?", "Adjust m, efConstruction and efSearch; measure recall@k and p95 latency"),
           ("When would you choose late or contextual chunking?", "Long, cross-referenced documents where chunks lose meaning alone"),
           ("How do you cut vector storage cost at scale?", "Fewer dimensions, scalar or binary quantization with rescoring"),
           ("Design reliable ingestion for millions of documents", "Event-driven, idempotent by content hash, dead-letter queue, monitoring")],
 "say": ["And the advanced architecture level.",
  "One. Design a zero downtime upgrade to a new embedding model. Build a side by side index, backfill it, evaluate it on a golden set, then switch.",
  "Two. How do you tune H N S W for recall versus latency? Adjust m, ef construction and ef search, and measure recall at k and ninety fifth percentile latency.",
  "Three. When would you choose late or contextual chunking? For long, cross referenced documents where a chunk loses its meaning on its own.",
  "Four. How do you cut vector storage cost at scale? Use fewer dimensions, and scalar or binary quantization with rescoring.",
  "Five. Design reliable ingestion for millions of documents. Make it event driven, idempotent using content hashes, with a dead letter queue and full monitoring."]},

{"type": "outro", "chapter": "Thanks for Watching", "sub": "Enterprise GenAI & Agentic AI on Azure  ·  Episode 2",
 "footer": "Source code, Draw.io diagrams and the dataset are linked in the description", "footer_seg": 3,
 "say": ["Thanks for watching Episode 2.",
  "If this helped you, hit the like button, and subscribe to the channel.",
  "Turn on the notification bell, share this video with your team, and tell me in the comments which chunking strategy works best on your documents.",
  "See you in the next episode."]},
]
