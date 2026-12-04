
import logging

from fastapi import (
    FastAPI,
    HTTPException,
    UploadFile,
    File,
    Form,
)
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl
from starlette.concurrency import run_in_threadpool

from .extractor import ExtractionError, extract_job

from .agent.graph import app as job_graph
from .agent.schemas import JobRequirements

from .resume.parser import (
    ResumeParsingError,
    extract_resume_text,
)
from .resume.graph import resume_app
from .resume.schemas import ResumeProfile

from .matching.graph import matching_app
from .matching.schemas import CandidateJobMatch


logger = logging.getLogger(__name__)

app = FastAPI(title="JobApply AI", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


# --------------------------------------------------
# Request and response models
# --------------------------------------------------

class JobRequest(BaseModel):
    job_url: HttpUrl


class JobResponse(BaseModel):
    job_url: str
    title: str
    company: str
    location: str
    description: str
    source: str


class AIJobResponse(JobResponse):
    requirements: JobRequirements
    validation_errors: list[str]


class MatchAnalysisResponse(JobResponse):
    requirements: JobRequirements
    job_validation_errors: list[str]

    resume_profile: ResumeProfile

    match_report: CandidateJobMatch
    matching_validation_errors: list[str]


# --------------------------------------------------
# Health check
# --------------------------------------------------

@app.get("/api/health")
def health():
    return {"status": "ok"}


# --------------------------------------------------
# Existing endpoint: basic job extraction
# --------------------------------------------------

@app.post("/api/jobs/analyze", response_model=JobResponse)
async def analyze_job(payload: JobRequest):
    try:
        job = await extract_job(str(payload.job_url))

    except ExtractionError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    return JobResponse(
        job_url=str(payload.job_url),
        **vars(job),
    )


# --------------------------------------------------
# Existing endpoint: AI job analysis
# --------------------------------------------------

@app.post(
    "/api/jobs/analyze-ai",
    response_model=AIJobResponse,
)
async def analyze_job_with_ai(payload: JobRequest):

    # Step 1: Extract job description from URL.
    try:
        job = await extract_job(str(payload.job_url))

    except ExtractionError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    # Step 2: Build initial LangGraph state.
    initial_state = {
        "job_url": str(payload.job_url),
        "raw_description": job.description,
    }

    # Step 3: Execute job analysis graph.
    try:
        final_state = await run_in_threadpool(
            job_graph.invoke,
            initial_state,
        )

    except Exception as exc:
        logger.exception("LangGraph job analysis failed")

        raise HTTPException(
            status_code=502,
            detail="AI analysis failed. Check backend logs.",
        ) from exc

    # Step 4: Return job and requirements.
    return AIJobResponse(
        job_url=str(payload.job_url),
        **vars(job),
        requirements=JobRequirements.model_validate(
            final_state["requirements"]
        ),
        validation_errors=final_state.get(
            "validation_errors",
            [],
        ),
    )


# --------------------------------------------------
# New endpoint: complete candidate-job matching
# --------------------------------------------------

@app.post(
    "/api/matches/analyze",
    response_model=MatchAnalysisResponse,
)
async def analyze_candidate_match(
    job_url: HttpUrl = Form(...),
    resume_file: UploadFile = File(...),
):
    # Step 1: Read and parse the uploaded resume.
    try:
        file_bytes = await resume_file.read()

        if not file_bytes:
            raise HTTPException(
                status_code=422,
                detail="The uploaded resume is empty.",
            )

        # Basic upload-size protection: 10 MB.
        max_file_size = 10 * 1024 * 1024

        if len(file_bytes) > max_file_size:
            raise HTTPException(
                status_code=413,
                detail="Resume file must be 10 MB or smaller.",
            )

        resume_text = extract_resume_text(
            resume_file.filename or "",
            file_bytes,
        )

    except ResumeParsingError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    finally:
        await resume_file.close()

    # Step 2: Extract the job posting.
    try:
        job = await extract_job(str(job_url))

    except ExtractionError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    # Step 3: Run the existing job analysis graph.
    job_initial_state = {
        "job_url": str(job_url),
        "raw_description": job.description,
    }

    try:
        job_final_state = await run_in_threadpool(
            job_graph.invoke,
            job_initial_state,
        )

        job_requirements = JobRequirements.model_validate(
            job_final_state["requirements"]
        )

    except Exception as exc:
        logger.exception("Job analysis failed during matching")

        raise HTTPException(
            status_code=502,
            detail="Job analysis failed. Check backend logs.",
        ) from exc

    # Step 4: Run the resume extraction graph.
    resume_initial_state = {
        "raw_resume_text": resume_text,
    }

    try:
        resume_final_state = await run_in_threadpool(
            resume_app.invoke,
            resume_initial_state,
        )

        resume_profile = ResumeProfile.model_validate(
            resume_final_state["resume_profile"]
        )

    except Exception as exc:
        logger.exception("Resume analysis failed")

        raise HTTPException(
            status_code=502,
            detail="Resume analysis failed. Check backend logs.",
        ) from exc

    # Step 5: Run the candidate-job matching graph.
    matching_initial_state = {
        "job_requirements": job_requirements.model_dump(),
        "resume_profile": resume_profile.model_dump(),
    }

    try:
        matching_final_state = await run_in_threadpool(
            matching_app.invoke,
            matching_initial_state,
        )

        match_report = CandidateJobMatch.model_validate(
            matching_final_state["match_report"]
        )

    except Exception as exc:
        logger.exception("Candidate-job matching failed")

        raise HTTPException(
            status_code=502,
            detail="Candidate-job matching failed. Check backend logs.",
        ) from exc

    # Step 6: Return the complete analysis.
    return MatchAnalysisResponse(
        job_url=str(job_url),
        **vars(job),
        requirements=job_requirements,
        job_validation_errors=job_final_state.get(
            "validation_errors",
            [],
        ),
        resume_profile=resume_profile,
        match_report=match_report,
        matching_validation_errors=matching_final_state.get(
            "validation_errors",
            [],
        ),
    )
