from app.agent.llm import get_llm
import re


from app.resume.parser import (
    split_resume_sections,
    extract_personal_details,
)

from app.resume.schemas import (
    ResumeProfile,
    ExperienceExtraction,
    ProjectsExtraction,
    EducationExtraction,
    SkillsExtraction,
    AchievementsExtraction,
)



def _extract_section(
    llm,
    schema,
    section_name: str,
    section_text: str,
    extra_instructions: str = "",
):
    """
    Run one focused structured extraction call.
    """

    if not section_text.strip():
        return schema()

    structured_llm = llm.with_structured_output(
        schema,
        method="json_schema",
    )

    prompt = f"""
    You are a precise resume information extraction system.

    Extract information ONLY from the resume section provided below.

    SECTION: {section_name}

    RULES:
    1. Extract every relevant fact explicitly stated in this section.
    2. Do not invent or assume information.
    3. Preserve names, dates, technologies and metrics accurately.
    4. Do not omit relevant information.
    5. Do not combine separate entries.
    6. If a field is not available, leave it null or use an empty list.
    7. Return only information belonging to this section.

    ADDITIONAL SECTION INSTRUCTIONS:
    {extra_instructions}

    RESUME SECTION:
    {section_text}
    """

    return structured_llm.invoke(prompt)



def extract_resume_profile(state: dict) -> dict:
    """
    Extract a factual candidate profile using section-wise LLM calls.

    This node does not evaluate the candidate or compare them
    against any job requirements.
    """

    resume_text = state["raw_resume_text"]

    # Step 1: Split the resume into sections using Python.
    sections = split_resume_sections(resume_text)

    # Step 2: Extract simple contact details deterministically.
    personal_details = extract_personal_details(
        sections["header"]
    )

    # Step 3: Initialize the local LLM.
    llm = get_llm(num_predict=1800)

    # Step 4: Extract each section independently.

    experience_result = _extract_section(
        llm,
        ExperienceExtraction,
        "Work Experience",
        sections["experience"],
    )

    projects_text = "\n\n".join(
        part
        for part in [
            sections["research_project"],
            sections["projects"],
        ]
        if part.strip()
    )

    projects_result = _extract_section(
        llm,
        ProjectsExtraction,
        "Research Projects and Projects",
        projects_text,
    )

    
    education_result = _extract_section(
        llm,
        EducationExtraction,
        "Education",
        sections["education"],
        extra_instructions="""
        Each education entry may contain the degree, institution,
        location, GPA and dates together on the same line.

        IMPORTANT:
        - Extract the actual degree into the degree field.
        - For example, "B.Tech in Computer Science Engineering"
        must populate degree with that exact qualification.
        - Do not put the degree in details when it belongs in degree.
        - Extract the institution separately.
        - Put GPA and academic dates in details when appropriate.
        - Do not confuse the graduation year with the degree.
        """,
    )


    # Deterministic fallback for degree extraction.
    for education in education_result.education:
        if not education.degree:
            for detail in education.details:
                match = re.search(
                    r"\b(?:B\.?Tech|B\.?E\.?|M\.?Tech|M\.?E\.?|"
                    r"B\.?Sc|M\.?Sc|B\.?A\.?|M\.?A\.?|"
                    r"MBA|Ph\.?D\.?|Bachelor|Master|Diploma)"
                    r"\b.*",
                    detail,
                    flags=re.IGNORECASE,
                )

                if match:
                    education.degree = match.group(0).strip()
                    break



    skills_result = _extract_section(
        llm,
        SkillsExtraction,
        "Technical Skills",
        sections["skills_summary"],
    )

    achievements_result = _extract_section(
        llm,
        AchievementsExtraction,
        "Academic Achievements",
        sections["achievements"],
    )

    # Step 5: Combine all extracted information.
    profile = ResumeProfile(
        full_name=personal_details["full_name"],
        email=personal_details["email"],
        phone=personal_details["phone"],

        technical_skills=skills_result.technical_skills,

        experience=experience_result.experience,

        projects=projects_result.projects,

        education=education_result.education,

        achievements=achievements_result.achievements,

        certifications=[],

        professional_summary=None,
    )

    return {
        "resume_profile": profile.model_dump()
    }
