"""Format detection and reading. Plain rules, no AI.

Every format ends up as a list of page texts, except government JSON (e-invoice,
e-way bill), which is already structured and is mapped straight to a schema.
Scanned pages are rendered to images here; transcribing them is a vision-model
call done per page by the reading workers (see app/agents/vision.py).
"""

from dataclasses import dataclass, field
from pathlib import PurePath
from pypdf import PdfReader


MIN_TEXT_CHARS_PER_PAGE = 40

class Fmt:
    DIGITAL_PDF = "digital_pdf"
    SCANNED_PDF = "scanned_pdf"
    IMAGE = "image"
    SPREADSHEET = "spreadsheet"
    GOV_JSON = "gov_json"
    UNKNOWN = "unknown"

@dataclass
class ReadResult:
    fmt: str
    page_texts: list[str] = field(default_factory=list)
    pages_needing_vision: list[int] = field(default_factory=list)  # Page indexes (0 based) requiring vision-model processing.

    # For already structured data, used for government JSON documents.
    # for gov JSON: {"doc_type": ..., "data": {...}}
    structured: dict | None = None


def detect_format(filename: str, data: bytes) -> str:
    ext = PurePath(filename).suffix.lower()
    if ext == ".json":
        return Fmt.GOV_JSON
    if ext in {".xlsx", ".xls", ".csv"}:
        return Fmt.SPREADSHEET
    if ext in {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".webp"}:
        return Fmt.IMAGE
    if ext == ".pdf" or data[:5] == b"%PDF-":
        try:
            reader = PdfReader(io.BytesIO(data))
            texts = [(p.extract_text() or "") for p in reader.pages]
        except Exception:
            return Fmt.SCANNED_PDF
        if texts and all(len(t.strip()) >= MIN_TEXT_CHARS_PER_PAGE for t in texts):
            return Fmt.DIGITAL_PDF
        return Fmt.SCANNED_PDF
    return Fmt.UNKNOWN
