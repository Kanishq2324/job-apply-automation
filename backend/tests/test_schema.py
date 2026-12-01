from app.agent.schemas import JobRequirements

job = JobRequirements(
    must_have_skills=["Python", "LangGraph"],
    nice_to_have_skills=["Docker"],
    responsibilities=["Build AI agents"],
    experience_level="1-3 years"
)

print(job.model_dump())