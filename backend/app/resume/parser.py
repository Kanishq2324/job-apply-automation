from pathlib import Path
from io import BytesIO
import re

from docx import Document
from pypdf import PdfReader


class ResumeParsingError(Exception):
    """Raised when a resume cannot be parsed."""


def extract_text_from_pdf(file_bytes: bytes) -> str:
    try:
        reader = PdfReader(BytesIO(file_bytes))

        text_parts = []

        for page in reader.pages:
            page_text = page.extract_text() or ""
            text_parts.append(page_text)

        return "\n".join(text_parts).strip()

    except Exception as exc:
        raise ResumeParsingError(
            "Could not read the PDF file."
        ) from exc


def extract_text_from_docx(file_bytes: bytes) -> str:
    try:
        document = Document(BytesIO(file_bytes))

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        return "\n".join(paragraphs).strip()

    except Exception as exc:
        raise ResumeParsingError(
            "Could not read the DOCX file."
        ) from exc


def extract_resume_text(filename: str, file_bytes: bytes) -> str:
    extension = Path(filename).suffix.lower()

    if extension == ".pdf":
        text = extract_text_from_pdf(file_bytes)

    elif extension == ".docx":
        text = extract_text_from_docx(file_bytes)

    else:
        raise ResumeParsingError(
            "Unsupported file format. Please upload a PDF or DOCX file."
        )

    if not text:
        raise ResumeParsingError(
            "No readable text was found. The resume may be scanned or image-based."
        )

    return text


def _normalize_heading(line: str) -> str:
    """Normalize a line before checking whether it is a section heading."""

    line = re.sub(r"^[\s•◦▪●\-]+", "", line)
    return line.strip().rstrip(":").strip().lower()


SECTION_HEADINGS = {
    "education": "education",
    "experience": "experience",
    "research project": "research_project",
    "projects": "projects",
    "skills summary": "skills_summary",
    "academic achievements and awards": "achievements",
}


def split_resume_sections(resume_text: str) -> dict[str, str]:
    """
    Split resume text into sections using recognized headings.

    Content before the first recognized heading is treated as
    the resume header.
    """

    sections = {
        "header": [],
        "education": [],
        "experience": [],
        "research_project": [],
        "projects": [],
        "skills_summary": [],
        "achievements": [],
    }

    current_section = "header"

    for line in resume_text.splitlines():
        normalized = _normalize_heading(line)

        detected_section = SECTION_HEADINGS.get(normalized)

        if detected_section:
            current_section = detected_section
            continue

        sections[current_section].append(line)

    return {
        section: "\n".join(lines).strip()
        for section, lines in sections.items()
    }


def extract_personal_details(header_text: str) -> dict[str, str | None]:
    """Extract basic contact details from the resume header."""

    email_match = re.search(
        r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",
        header_text,
    )

    phone_match = re.search(
        r"\+?\d[\d\s().-]{7,}\d",
        header_text,
    )

    first_line = header_text.splitlines()[0] if header_text else ""

    # Remove email and everything following its label.
    name = re.split(
        r"\bEmail\s*:",
        first_line,
        maxsplit=1,
        flags=re.IGNORECASE,
    )[0].strip()

    # Remove contact information if it appears on the same line.
    name = re.sub(
        r"\b(?:Portfolio|Github|GitHub|LinkedIn|Mobile)\b.*$",
        "",
        name,
        flags=re.IGNORECASE,
    ).strip()

    return {
        "full_name": name or None,
        "email": email_match.group(0) if email_match else None,
        "phone": phone_match.group(0).strip() if phone_match else None,
    }
