
from typing import TypedDict, NotRequired


class ResumeAnalysisState(TypedDict):
    # Input: extracted text from the uploaded resume
    raw_resume_text: str

    # Output: structured candidate information
    resume_profile: NotRequired[dict[str, object]]

    # Errors encountered during processing or validation
    validation_errors: NotRequired[list[str]]
