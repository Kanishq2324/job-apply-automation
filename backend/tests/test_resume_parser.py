
from pathlib import Path

import pytest

from app.resume.parser import (
    ResumeParsingError,
    extract_resume_text,
)


def test_rejects_unsupported_file_format():
    with pytest.raises(ResumeParsingError):
        extract_resume_text("resume.txt", b"some resume text")


def test_rejects_empty_pdf():
    # An empty byte string is not a valid PDF.
    with pytest.raises(ResumeParsingError):
        extract_resume_text("resume.pdf", b"")


def test_rejects_empty_docx():
    with pytest.raises(ResumeParsingError):
        extract_resume_text("resume.docx", b"")


def test_extracts_text_from_docx(tmp_path: Path):
    from docx import Document

    document = Document()
    document.add_paragraph("Software Engineer")
    document.add_paragraph("Python, SQL, and React")

    resume_path = tmp_path / "sample.docx"
    document.save(resume_path)

    extracted_text = extract_resume_text(
        "sample.docx",
        resume_path.read_bytes(),
    )

    assert "Software Engineer" in extracted_text
    assert "Python, SQL, and React" in extracted_text
