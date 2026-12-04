
from pydantic import BaseModel, Field


# --------------------------------------------------
# Individual resume data models
# --------------------------------------------------

class ResumeExperience(BaseModel):
    company: str | None = None
    job_title: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    description: list[str] = Field(default_factory=list)


class ResumeProject(BaseModel):
    name: str
    description: list[str] = Field(default_factory=list)
    technologies: list[str] = Field(default_factory=list)



class ResumeEducation(BaseModel):
    degree: str | None = Field(
        default=None,
        description=(
            "The exact degree, diploma or qualification earned or pursued. "
            "Examples: B.Tech in Computer Science Engineering, "
            "Bachelor of Science, MBA. Extract it from the education entry, "
            "including when it appears in a combined line with the institution."
        ),
    )

    institution: str | None = Field(
        default=None,
        description="Name of the university, college or educational institution.",
    )

    graduation_year: str | None = Field(
        default=None,
        description="Graduation year or expected graduation year.",
    )

    details: list[str] = Field(
        default_factory=list,
        description=(
            "Additional education details such as GPA, grades, "
            "honors and academic dates. Do not put the degree here "
            "if it can be extracted into the degree field."
        ),
    )



class ResumeCertification(BaseModel):
    name: str
    issuer: str | None = None
    year: str | None = None


# --------------------------------------------------
# Focused extraction output schemas
# --------------------------------------------------

class ExperienceExtraction(BaseModel):
    experience: list[ResumeExperience] = Field(default_factory=list)


class ProjectsExtraction(BaseModel):
    projects: list[ResumeProject] = Field(default_factory=list)


class EducationExtraction(BaseModel):
    education: list[ResumeEducation] = Field(default_factory=list)


class SkillsExtraction(BaseModel):
    technical_skills: list[str] = Field(default_factory=list)


class AchievementsExtraction(BaseModel):
    achievements: list[str] = Field(default_factory=list)


# --------------------------------------------------
# Final combined candidate profile
# --------------------------------------------------

class ResumeProfile(BaseModel):
    full_name: str | None = None
    email: str | None = None
    phone: str | None = None

    professional_summary: str | None = None

    technical_skills: list[str] = Field(default_factory=list)

    experience: list[ResumeExperience] = Field(default_factory=list)

    projects: list[ResumeProject] = Field(default_factory=list)

    education: list[ResumeEducation] = Field(default_factory=list)

    certifications: list[ResumeCertification] = Field(default_factory=list)

    achievements: list[str] = Field(default_factory=list)
