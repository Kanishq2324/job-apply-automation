"""EXERCISE 2: Define Pydantic schema for structured job requirements.

Create a class named JobRequirements(BaseModel) with fields:
  must_have_skills: list[str]
  nice_to_have_skills: list[str]
  responsibilities: list[str]
  experience_level: str | None

Hint: from pydantic import BaseModel, Field
Use Field(default_factory=list) for list defaults.
"""

from pydantic import BaseModel, Field

class JobRequirements(BaseModel):
    must_have_skills: list[str] = Field(
        ...,
        description=(
            "ALL explicitly mandatory skills and technologies. "
            "For example, if Python and FastAPI are required, "
            "return ['Python', 'FastAPI']. "
            "Use [] only if none are mentioned."
        )
    )

    nice_to_have_skills: list[str] = Field(
        ...,
        description=(
            "ALL optional, preferred, desirable, or "
            "nice-to-have skills. "
            "Use [] only if none are mentioned."
        )
    )

    responsibilities: list[str] = Field(
        default_factory=list,
        description="Main responsibilities of the job."
    )

    experience_level: str | None = Field(
        default=None,
        description="Required experience, such as 0-2 years, or null if not mentioned."
    )