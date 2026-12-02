
from pydantic import BaseModel, Field


class JobRequirements(BaseModel):

    must_have_skills: list[str] = Field(
        ...,
        description=(
            "Required technical capabilities, programming "
            "languages, frameworks, databases and analytical tools. "
            "If technologies are examples, preserve that distinction."
        )
    )

    nice_to_have_skills: list[str] = Field(
        ...,
        description=(
            "Only explicitly preferred or optional technical skills. "
            "Never include benefits, career growth or work policies."
        )
    )

    qualifications: list[str] = Field(
        default_factory=list,
        description=(
            "Required degrees, academic qualifications, "
            "certifications and language proficiency."
        )
    )

    soft_skills: list[str] = Field(
        default_factory=list,
        description=(
            "Required communication, teamwork, leadership, "
            "problem-solving and behavioral skills."
        )
    )

    responsibilities: list[str] = Field(
        default_factory=list,
        description="Actual job duties and responsibilities."
    )

    experience_level: str | None = Field(
        default=None,
        description=(
            "Exact experience requirement stated in the job. "
            "For example: Up to 3 years of post-collegiate experience."
        )
    )
