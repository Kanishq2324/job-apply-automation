
from typing import Literal

from pydantic import BaseModel, Field


class RequirementEvidence(BaseModel):
    requirement: str = Field(
        description="The requirement supported by this evidence."
    )

    category: Literal[
        "must_have_skills",
        "nice_to_have_skills",
        "qualifications",
        "soft_skills",
        "responsibilities",
        "experience_level",
    ]

    examples: list[str] = Field(default_factory=list)

    source_quote: str = Field(
        description="Exact text copied from the job description."
    )

    source_section: str | None = Field(default=None)


# LLM Call 1: Candidate requirements
# Original field descriptions preserved
class CandidateRequirements(BaseModel):

    must_have_skills: list[str] = Field(
        ...,
        description=(
            "Required technical capabilities, programming "
            "languages, frameworks, databases and analytical tools. "
            "If technologies are examples, preserve that distinction."
        ),
    )

    nice_to_have_skills: list[str] = Field(
        ...,
        description=(
            "Only explicitly preferred or optional technical skills. "
            "Never include benefits, career growth or work policies."
        ),
    )

    qualifications: list[str] = Field(
        default_factory=list,
        description=(
            "Required degrees, academic qualifications, "
            "certifications and language proficiency."
        ),
    )

    soft_skills: list[str] = Field(
        default_factory=list,
        description=(
            "Required communication, teamwork, leadership, "
            "problem-solving and behavioral skills."
        ),
    )

    experience_level: str | None = Field(
        default=None,
        description=(
            "Exact experience requirement stated in the job. "
            "For example: Up to 3 years of post-collegiate experience."
        ),
    )


# Complete six-category requirements model
class CoreJobRequirements(CandidateRequirements):

    responsibilities: list[str] = Field(
        default_factory=list,
        description="Actual job duties and responsibilities.",
    )


# LLM Call 2: Responsibilities from duties section
class DutiesResult(BaseModel):

    responsibilities: list[str] = Field(
        default_factory=list,
        description="Actual job duties and responsibilities.",
    )


# LLM Call 3: Supporting evidence
class EvidenceResult(BaseModel):

    requirement_evidence: list[RequirementEvidence] = Field(
        default_factory=list,
        description=(
            "Supporting source quotes linked to extracted requirements."
        ),
    )


# Final combined model used by FastAPI and React
class JobRequirements(CoreJobRequirements):

    requirement_evidence: list[RequirementEvidence] = Field(
        default_factory=list,
        description=(
            "Supporting source quotes linked to extracted requirements."
        ),
    )
