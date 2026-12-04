
from pathlib import Path
import re

from app.resume.parser import extract_resume_text
from app.resume.graph import resume_app


def redact_personal_information(text: str) -> str:
    """Redact common email addresses and phone numbers before printing."""

    text = re.sub(
        r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',
        '[EMAIL REDACTED]',
        text,
    )

    text = re.sub(
        r'\+?\d[\d\s()-]{8,}\d',
        '[PHONE REDACTED]',
        text,
    )

    return text


def main():
    resume_path = Path("sample_resume.pdf")

    if not resume_path.exists():
        print(f"Resume file not found: {resume_path}")
        return

    print("Reading resume...")

    file_bytes = resume_path.read_bytes()

    try:
        resume_text = extract_resume_text(
            filename=resume_path.name,
            file_bytes=file_bytes,
        )

        for heading in [
            "Education",
            "Experience",
            "Projects",
            "Skills Summary",
            "Academic Achievements",
        ]:
            print(
                f"{heading}:",
                heading.lower() in resume_text.lower()
            )

            
    except Exception as exc:
        print(f"Resume parsing failed: {exc}")
        return

    print("Resume text extracted successfully.")

    # Diagnostic output: inspect what the PDF parser actually extracted.
    safe_text = redact_personal_information(resume_text)

    print("\n" + "=" * 60)
    print("EXTRACTED RESUME TEXT")
    print("=" * 60)
    print(f"Total characters: {len(resume_text)}")
    print("\nExtracted content (first 5000 characters):\n")
    print(safe_text[:5000])

    print("\n" + "=" * 60)
    print("SENDING RESUME TO QWEN 2.5 7B")
    print("=" * 60)

    try:
        result = resume_app.invoke({
            "raw_resume_text": resume_text
        })
    except Exception as exc:
        print(f"\nAI extraction failed: {exc}")
        return

    profile = result["resume_profile"]

    print("\n" + "=" * 60)
    print("STRUCTURED RESUME PROFILE")
    print("=" * 60)

    for field, value in profile.items():
        print(f"\n{field.replace('_', ' ').title()}:")

        if isinstance(value, list):
            if not value:
                print("  No information extracted.")
            else:
                for item in value:
                    print(f"  - {item}")
        elif value is None:
            print("  Not available.")
        else:
            print(f"  {value}")


if __name__ == "__main__":
    main()
