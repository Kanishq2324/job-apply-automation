
from app.agent.llm import get_llm

from app.matching.schemas import (
    MatchingLLMAssessment,
    CandidateJobMatch,
)


# --------------------------------------------------
# Helpers
# --------------------------------------------------

def _get_job_requirements(job_requirements: dict) -> list[dict]:
    """
    Convert the existing JobRequirements output into a
    normalized list for matching.

    This does not extract requirements again.
    It only maps the existing structured fields.
    """

    requirements = []

    field_mapping = {
        "must_have_skills": "must_have_skill",
        "nice_to_have_skills": "nice_to_have_skill",
        "qualifications": "qualification",
        "soft_skills": "soft_skill",
        "responsibilities": "responsibility",
    }

    for field, category in field_mapping.items():
        values = job_requirements.get(field, [])

        for value in values:
            requirements.append({
                "requirement": value,
                "category": category,
            })

    experience_level = job_requirements.get("experience_level")

    if experience_level:
        requirements.append({
            "requirement": experience_level,
            "category": "experience",
        })

    return requirements


# --------------------------------------------------
# Node 1: LLM-based candidate-job assessment
# --------------------------------------------------

def assess_candidate_match(state: dict) -> dict:
    """
    Compare existing structured job requirements
    against the existing structured resume profile.
    """

    job_requirements = state["job_requirements"]
    resume_profile = state["resume_profile"]

    requirements_to_assess = _get_job_requirements(
        job_requirements
    )

    llm = get_llm(num_predict=2500)

    structured_llm = llm.with_structured_output(
        MatchingLLMAssessment,
        method="json_schema",
    )

    prompt = f"""
You are an evidence-based candidate-job matching system.

Your task is to compare an existing candidate resume profile
against an already extracted job requirements profile.

You are NOT extracting information from raw documents.

JOB REQUIREMENTS:
{job_requirements}

COMPLETE LIST OF REQUIREMENTS TO ASSESS:
{requirements_to_assess}

CANDIDATE RESUME PROFILE:
{resume_profile}

RULES:

1. ASSESS EVERY REQUIREMENT

- Assess every item in COMPLETE LIST OF REQUIREMENTS TO ASSESS.
- Do not silently omit requirements.
- Preserve the original requirement wording.
- Use the category provided for each requirement.

2. MATCH STATUS

Use exactly one of:

matched:
Clear resume evidence demonstrates the requirement.

partially_matched:
Some relevant evidence exists, but it does not fully
demonstrate the requirement.

not_found:
No supporting evidence exists in the resume.

3. RESUME EVIDENCE

- Every matched or partially matched requirement must
  include at least one supporting resume evidence item.
- Evidence must be based on the supplied resume profile.
- Do not invent experience, skills, metrics or achievements.
- Use the correct source_section.
- A skill listed in technical_skills proves that the
  candidate lists that skill, but does not automatically
  prove professional experience using it.
- A project can demonstrate project experience.
- A work experience entry can demonstrate professional experience.

4. TRANSFERABLE STRENGTHS

- Identify additional capabilities that could benefit the role.
- These may include technical skills not explicitly requested.
- Consider analytical ability, engineering experience,
  automation, problem-solving and relevant project achievements.
- Explain why each capability is relevant.
- Support every transferable strength with resume evidence.
- Do not invent business or product experience.

5. EXTRA SKILLS

Do not treat skills that are absent from the job description
as missing requirements.

Do not discard valuable skills simply because the employer
did not explicitly request them.

6. ROLE POSITIONING

Explain how the candidate should present their existing
experience for this particular job.

Prioritize relevant responsibilities, outcomes, projects
and achievements.

A technical background can be valuable for a non-technical role,
but do not falsely claim product ownership, stakeholder management,
business analysis or analytics experience.

7. STRENGTHS AND GAPS

- Strengths should reflect genuine areas of alignment.
- Gaps should identify important missing or partially
  demonstrated requirements.
- Do not treat optional skills as mandatory gaps.

8. OUTPUT

Return a complete structured assessment.

Do not calculate numeric scores.
Python will calculate the scores after validation.
"""

    result = structured_llm.invoke(prompt)

    return {
        "raw_match_assessment": result.model_dump()
    }


# --------------------------------------------------
# Node 2: Deterministic scoring
# --------------------------------------------------

def calculate_match_scores(state: dict) -> dict:
    """
    Calculate match scores using Python.

    The LLM does not control the arithmetic.
    """

    assessment = state["raw_match_assessment"]

    requirements = assessment.get(
        "requirement_assessments", []
    )

    # Preferred skills are assessed and displayed,
    # but are not counted as mandatory requirements.
    scored_requirements = [
        item
        for item in requirements
        if item["category"] != "nice_to_have_skill"
    ]

    status_weights = {
        "matched": 1.0,
        "partially_matched": 0.5,
        "not_found": 0.0,
    }

    if scored_requirements:
        requirement_coverage = (
            sum(
                status_weights[item["status"]]
                for item in scored_requirements
            )
            / len(scored_requirements)
        ) * 100
    else:
        requirement_coverage = 0.0

    # Experience relevance is calculated separately.
    relevant_items = [
        item
        for item in requirements
        if item["category"] in {
            "experience",
            "responsibility",
        }
    ]

    if relevant_items:
        relevant_experience = (
            sum(
                status_weights[item["status"]]
                for item in relevant_items
            )
            / len(relevant_items)
        ) * 100
    else:
        relevant_experience = 0.0

    transferable_count = len(
        assessment.get("transferable_strengths", [])
    )

    # Initial scoring formula.
    overall_match_score = (
        requirement_coverage * 0.70
        + relevant_experience * 0.30
    )

    final_report = {
        **assessment,
        "overall_match_score": round(
            overall_match_score, 2
        ),
        "scores": {
            "requirement_coverage": round(
                requirement_coverage, 2
            ),
            "relevant_experience": round(
                relevant_experience, 2
            ),
            "transferable_strengths_count": transferable_count,
        },
    }

    # Validate the final structure against Pydantic.
    validated_report = CandidateJobMatch.model_validate(
        final_report
    )

    return {
        "match_report": validated_report.model_dump()
    }


# --------------------------------------------------
# Node 3: Matching validation
# --------------------------------------------------

def validate_match_report(state: dict) -> dict:
    """
    Validate requirement coverage and evidence presence.

    This is an initial structural validation.
    We will add exact source-evidence verification separately.
    """

    report = state["match_report"]
    job_requirements = state["job_requirements"]

    errors = []

    # Check that the LLM assessed every extracted requirement.
    expected_requirements = _get_job_requirements(
        job_requirements
    )

    actual_requirements = report.get(
        "requirement_assessments", []
    )

    expected_pairs = {
        (str(item["requirement"]), item["category"])
        for item in expected_requirements
    }

    actual_pairs = {
        (str(item["requirement"]), item["category"])
        for item in actual_requirements
    }

    missing_requirements = expected_pairs - actual_pairs
    unexpected_requirements = actual_pairs - expected_pairs

    for requirement, category in missing_requirements:
        errors.append(
            f"Job requirement was not assessed: "
            f"{requirement} ({category})"
        )

    for requirement, category in unexpected_requirements:
        errors.append(
            f"Unexpected requirement was assessed: "
            f"{requirement} ({category})"
        )

    # Check evidence against the reported status.
    for item in actual_requirements:
        status = item["status"]
        evidence = item.get("evidence", [])

        if status in {
            "matched",
            "partially_matched",
        } and not evidence:
            errors.append(
                f"Requirement '{item['requirement']}' "
                f"is marked {status} without evidence."
            )

        if status == "not_found" and evidence:
            errors.append(
                f"Requirement '{item['requirement']}' "
                "is marked not_found but contains evidence."
            )

    # Check transferable strengths.
    for strength in report.get(
        "transferable_strengths", []
    ):
        if not strength.get("evidence"):
            errors.append(
                f"Transferable strength "
                f"'{strength['strength']}' has no evidence."
            )

    return {
        "validation_errors": errors
    }
