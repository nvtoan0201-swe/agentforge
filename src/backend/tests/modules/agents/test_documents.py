"""Text extraction, chunking and file names of uploaded documents (ADR-004)."""

import itertools

import pytest

from app.modules.agents.documents import (
    DOCX,
    MARKDOWN,
    PDF,
    PLAIN_TEXT,
    UnreadableDocumentError,
    content_type_for,
    extract_text,
    sanitize_file_name,
    split_into_chunks,
)
from tests.modules.agents.helpers import minimal_docx, minimal_pdf


def test_extracts_text_from_every_allowed_type() -> None:
    assert "Open from 8 to 5" in extract_text(minimal_pdf("Open from 8 to 5"), PDF)
    assert "Giờ mở cửa" in extract_text(minimal_docx(["Giờ mở cửa: 8 giờ"]), DOCX)
    assert extract_text("Giá bánh: 35 đô".encode(), PLAIN_TEXT) == "Giá bánh: 35 đô"
    assert extract_text(b"\xef\xbb\xbf# FAQ", MARKDOWN) == "# FAQ"


@pytest.mark.parametrize(
    ("content", "content_type"),
    [
        (b"%PDF-1.4 broken", PDF),
        (b"not a zip file", DOCX),
        (b"\xff\xfe\xfa", PLAIN_TEXT),
        (b"   \n ", MARKDOWN),
    ],
    ids=["broken-pdf", "broken-docx", "not-utf8", "empty"],
)
def test_unreadable_files_raise(content: bytes, content_type: str) -> None:
    with pytest.raises(UnreadableDocumentError):
        extract_text(content, content_type)


def test_chunks_are_about_400_characters_with_overlap() -> None:
    words = [f"word{i}" for i in range(400)]
    chunks = split_into_chunks(" ".join(words))

    assert len(chunks) > 1
    assert all(len(chunk) <= 400 for chunk in chunks)
    assert all(len(chunk) >= 200 for chunk in chunks[:-1])
    for previous, current in itertools.pairwise(chunks):
        first_word = current.split()[0]
        assert first_word in previous.split()  # the next chunk repeats the end of the previous
        assert len(previous) - previous.index(first_word) <= 80
    assert chunks[-1].endswith("word399")


def test_short_text_is_one_chunk_and_whitespace_is_normalised() -> None:
    assert split_into_chunks("  Open\n\n8:00-17:00\t daily ") == ["Open 8:00-17:00 daily"]


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("price-list.pdf", "application/pdf"),
        ("FAQ.MD", "text/markdown"),
        ("notes.txt", "text/plain"),
        ("policy.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
        ("script.exe", None),
        ("archive.pdf.zip", None),
        ("no-extension", None),
    ],
)
def test_content_type_comes_from_the_extension(name: str, expected: str | None) -> None:
    assert content_type_for(name) == expected


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("../../etc/passwd.txt", "passwd.txt"),
        ("C:\\Users\\me\\Bảng giá.docx", "Bảng giá.docx"),
        ('bad<>:"|?*name.pdf', "badname.pdf"),
        ("..pdf", "document.pdf"),
        ("x" * 300 + ".md", "x" * 117 + ".md"),
    ],
)
def test_file_names_are_sanitised(name: str, expected: str) -> None:
    assert sanitize_file_name(name) == expected
