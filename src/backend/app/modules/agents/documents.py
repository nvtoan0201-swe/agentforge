"""Reading uploaded documents: file type, safe file name, text extraction and chunking.

Chunks follow ADR-004 (architecture.md): about 400 characters with 80 characters of overlap,
because the embedding model reads at most about 128 tokens per text.
"""

import io
import re
import unicodedata
import zipfile
from pathlib import PurePosixPath, PureWindowsPath

import docx
from docx.opc.exceptions import OpcError
from pypdf import PdfReader
from pypdf.errors import PdfReadError

from app.modules.agents.models import CONTENT_TYPES

CHUNK_SIZE = 400
CHUNK_OVERLAP = 80
MAX_FILE_NAME_LENGTH = 120

PDF, PLAIN_TEXT, MARKDOWN, DOCX = CONTENT_TYPES
CONTENT_TYPE_BY_EXTENSION = {".pdf": PDF, ".txt": PLAIN_TEXT, ".md": MARKDOWN, ".docx": DOCX}

_UNSAFE_CHARACTERS = re.compile(r'[\x00-\x1f\x7f<>:"/\\|?*]')


class UnreadableDocumentError(ValueError):
    """The file cannot be read as its type, or contains no text."""


def content_type_for(file_name: str) -> str | None:
    """The stored content type for an allowed extension, or None for any other file."""
    return CONTENT_TYPE_BY_EXTENSION.get(PurePosixPath(file_name.lower()).suffix)


def sanitize_file_name(file_name: str) -> str:
    """Keep only the base name, without path parts, control characters or reserved characters."""
    base = PureWindowsPath(PurePosixPath(file_name).name).name
    cleaned = " ".join(_UNSAFE_CHARACTERS.sub("", unicodedata.normalize("NFC", base)).split())
    suffix = PurePosixPath(cleaned).suffix
    stem = cleaned[: len(cleaned) - len(suffix)].strip(". ")
    stem = stem[: MAX_FILE_NAME_LENGTH - len(suffix)].rstrip(". ") or "document"
    return f"{stem}{suffix.lower()}"


def extract_text(content: bytes, content_type: str) -> str:
    """Plain text of the file; raises UnreadableDocumentError when there is none."""
    try:
        if content_type == PDF:
            text = _pdf_text(content)
        elif content_type == DOCX:
            text = _docx_text(content)
        else:
            text = content.decode("utf-8-sig")
    except (
        PdfReadError,
        OpcError,
        zipfile.BadZipFile,
        UnicodeDecodeError,
        ValueError,
        KeyError,
        OSError,
    ) as exc:
        raise UnreadableDocumentError(f"cannot read the file as {content_type}") from exc
    if not text.strip():
        raise UnreadableDocumentError("the file contains no text")
    return text


def split_into_chunks(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split text into chunks of at most `size` characters that overlap by about `overlap`.

    Chunks end at a space when possible, so words are not cut in half.
    """
    text = " ".join(text.split())
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            space = text.rfind(" ", start + size // 2, end)
            end = space if space != -1 else end
        chunks.append(text[start:end].strip())
        if end >= len(text):
            break
        start = _next_start(text, start, end, overlap)
    return [chunk for chunk in chunks if chunk]


def _next_start(text: str, start: int, end: int, overlap: int) -> int:
    """Start the next chunk `overlap` characters before `end`, at the beginning of a word."""
    candidate = max(end - overlap, start + 1)
    space = text.find(" ", candidate, end)
    return space + 1 if space != -1 else candidate


def _pdf_text(content: bytes) -> str:
    reader = PdfReader(io.BytesIO(content))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def _docx_text(content: bytes) -> str:
    document = docx.Document(io.BytesIO(content))
    parts = [paragraph.text for paragraph in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text for cell in row.cells))
    return "\n".join(parts)
