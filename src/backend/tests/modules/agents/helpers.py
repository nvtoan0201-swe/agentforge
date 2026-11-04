"""Scenario data for the `agents` tests.

The `proposals` stub returns, for any project ID, an `IN_PROGRESS` project between the stub client
and the stub builder, so each test uses a fresh project ID. Rows are committed in short sessions so
that API calls (which run in their own transaction) can see them.
"""

import hashlib
import io
from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

import docx

from app.modules.accounts.service import STUB_BUILDER_ID
from app.modules.agents.models import Document, DocumentChunk, LibrarySkill
from app.shared.ai import Embedder
from app.shared.ai.fake import FakeEmbedder
from app.shared.db import session_scope
from app.shared.storage import get_storage

CONTENT = b"Sunrise Clinic is open 8:00-17:00, Monday to Saturday."


def action(key: str = "check-slots", **overrides: Any) -> dict[str, Any]:
    return {
        "key": key,
        "name": "Check free slots",
        "description": "Use when the user asks for available appointment times.",
        "method": "GET",
        "url": "https://api.example-clinic.com/slots",
        "parameters": [
            {"name": "date", "type": "string", "description": "YYYY-MM-DD", "required": True}
        ],
        "mockResponse": {"slots": ["09:00", "14:30"]},
        **overrides,
    }


def skill(key: str = "billing", **overrides: Any) -> dict[str, Any]:
    return {
        "key": key,
        "name": "Billing questions",
        "whenToUse": "Questions about prices, insurance or invoices.",
        "instructions": "Answer only from the price list.",
        "documentIds": [],
        "apiActions": [],
        **overrides,
    }


def config(**overrides: Any) -> dict[str, Any]:
    return {
        "schemaVersion": 1,
        "name": "Clinic Booking Assistant",
        "description": "Answers questions about opening hours.",
        "instructions": "You are a polite assistant for Sunrise Clinic.",
        "sampleAnswers": [{"question": "When are you open?", "answer": "8:00-17:00."}],
        "documentIds": [],
        "handoffRules": [
            {
                "key": "medical-advice",
                "condition": "The user asks for medical advice.",
                "message": "A nurse will contact you shortly.",
            }
        ],
        "apiActions": [action()],
        "skills": [],
        **overrides,
    }


def create_document(
    *,
    project_id: UUID | None = None,
    library_skill_id: UUID | None = None,
    status: str = "READY",
    uploaded_by: UUID = STUB_BUILDER_ID,
    texts: list[str] | None = None,
    file_name: str = "opening-hours.txt",
    deleted: bool = False,
    embedder: Embedder | None = None,
) -> Document:
    """A committed document with its file and, when READY, one chunk per text."""
    document_id = uuid4()
    storage_key = f"tests/{document_id}.txt"
    get_storage().save(storage_key, CONTENT)
    texts = texts if texts is not None else [CONTENT.decode()]
    with session_scope() as session:
        row = Document(
            id=document_id,
            project_id=project_id,
            library_skill_id=library_skill_id,
            uploaded_by=uploaded_by,
            file_name=file_name,
            content_type="text/plain",
            size_bytes=len(CONTENT),
            sha256=hashlib.sha256(CONTENT).hexdigest(),
            storage_key=storage_key,
            status=status,
        )
        if deleted:
            row.deleted_at = datetime.now(UTC)
        session.add(row)
        session.flush()
        if status == "READY":
            vectors = (embedder or FakeEmbedder()).embed(texts)
            session.add_all(
                DocumentChunk(document_id=document_id, chunk_index=i, content=t, embedding=v)
                for i, (t, v) in enumerate(zip(texts, vectors, strict=True))
            )
    return row


def create_library_skill(builder_id: UUID = STUB_BUILDER_ID, **overrides: Any) -> LibrarySkill:
    data = skill(**overrides)
    with session_scope() as session:
        row = LibrarySkill(
            builder_id=builder_id, name=data["name"], when_to_use=data["whenToUse"], config=data
        )
        session.add(row)
        session.flush()
    return row


def minimal_pdf(text: str) -> bytes:
    """A one-page PDF whose page shows `text` (ASCII), small enough to build by hand."""
    stream = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode()
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",
        b"<< /Length %d >>\nstream\n%s\nendstream" % (len(stream), stream),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    output = b"%PDF-1.4\n"
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(output))
        output += b"%d 0 obj\n%s\nendobj\n" % (number, body)
    xref = len(output)
    output += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    output += b"".join(b"%010d 00000 n \n" % offset for offset in offsets)
    output += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (
        len(objects) + 1,
        xref,
    )
    return output


def minimal_docx(paragraphs: list[str]) -> bytes:
    document = docx.Document()
    for paragraph in paragraphs:
        document.add_paragraph(paragraph)
    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()
