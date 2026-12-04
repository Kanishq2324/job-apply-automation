
from typing import TypedDict, NotRequired


class MatchingState(TypedDict):
    # Output from the existing job extraction graph.
    job_requirements: dict[str, object]

    # Output from the existing resume extraction graph.
    resume_profile: dict[str, object]

    # Intermediate structured assessment from the LLM.
    raw_match_assessment: NotRequired[dict[str, object]]

    # Final report after Python calculates the scores.
    match_report: NotRequired[dict[str, object]]

    # Errors found during validation.
    validation_errors: NotRequired[list[str]]
