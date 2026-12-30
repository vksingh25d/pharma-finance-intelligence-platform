"""Load PDF, Word, Excel, Markdown and text files into Documents with metadata.

Production equivalent: Azure AI Document Intelligence `prebuilt-layout` returns
Markdown with headings and tables (and OCR for scanned pages).
"""
import re
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

from docx import Document as DocxDocument
from openpyxl import load_workbook
from pypdf import PdfReader

from pharma_ai.models import Document

DOMAIN_BY_PREFIX = {
    "project": ("R&D", "research_report"),
    "clinical": ("R&D", "clinical_study"),
    "lab": ("R&D", "lab_report"),
    "regulatory": ("R&D", "regulatory_guideline"),
    "finance": ("Finance", "finance_policy"),
    "rd_budget": ("Finance", "budget_workbook"),
}


def _metadata(path: Path, text: str) -> dict:
    domain, doc_type = next(
        (v for k, v in DOMAIN_BY_PREFIX.items() if path.stem.startswith(k)), ("General", "other")
    )
    return {
        "source": path.name,
        "file_type": path.suffix.lstrip("."),
        "domain": domain,
        "doc_type": doc_type,
        "content_hash": sha256(text.encode()).hexdigest()[:16],
        "ingested_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "version": 1,
    }


_PDF_HEADING = re.compile(r"^\d+\.\s+[A-Z][A-Za-z ,&-]+$")


def load_pdf(path: Path) -> str:
    """Text layer + numbered headings promoted to Markdown (what layout models return)."""
    lines = []
    for i, page in enumerate(PdfReader(path).pages):
        for n, line in enumerate((page.extract_text() or "").splitlines()):
            if i == 0 and n == 0:
                lines.append(f"# {line}")
            elif _PDF_HEADING.match(line.strip()):
                lines.append(f"\n## {line.strip()}")
            else:
                lines.append(line)
    return "\n".join(lines)


def load_docx(path: Path) -> str:
    lines = []
    for p in DocxDocument(path).paragraphs:
        if not p.text.strip():
            continue
        if p.style.name == "Title":
            lines.append(f"# {p.text}")
        elif p.style.name.startswith("Heading"):
            lines.append(f"## {p.text}")
        else:
            lines.append(p.text)
    return "\n\n".join(lines)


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


LOADERS = {".pdf": load_pdf, ".docx": load_docx, ".xlsx": load_xlsx,
           ".md": lambda p: p.read_text(encoding="utf-8"), ".txt": lambda p: p.read_text(encoding="utf-8")}


def load_documents(folder: Path) -> list[Document]:
    docs = []
    for path in sorted(folder.iterdir()):
        loader = LOADERS.get(path.suffix.lower())
        if loader is None:
            continue
        text = loader(path).strip()
        docs.append(Document(path.stem, text, _metadata(path, text)))
    return docs
