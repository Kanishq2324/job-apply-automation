from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl

from .extractor import ExtractionError, extract_job

from starlette.concurrency import run_in_threadpool

from .agent.graph import app as job_graph
from .agent.schemas import JobRequirements
import logging

logger = logging.getLogger(__name__)


app = FastAPI(title="JobApply AI", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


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



@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/jobs/analyze", response_model=JobResponse)
async def analyze_job(payload: JobRequest):
    try:
        job = await extract_job(str(payload.job_url))
    except ExtractionError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return JobResponse(
        job_url=str(payload.job_url),
        **vars(job)
    )



@app.post(
    "/api/jobs/analyze-ai",
    response_model=AIJobResponse
)


async def analyze_job_with_ai(payload: JobRequest):

    # Step 1: Extract job description from URL
    try:
        job = await extract_job(str(payload.job_url))

    except ExtractionError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        ) from exc

    # Step 2: Build initial LangGraph state
    initial_state = {
        "job_url": str(payload.job_url),
        "raw_description": job.description
    }

    # Step 3: Execute LangGraph
    try:
        final_state = await run_in_threadpool(
            job_graph.invoke,
            initial_state
        )

    except Exception as exc:
        logger.exception(
            "LangGraph job analysis failed"
        )

        raise HTTPException(
            status_code=502,
            detail="AI analysis failed. Check backend logs."
        ) from exc

    # Step 4: Return extracted and analyzed data
    return AIJobResponse(
        job_url=str(payload.job_url),
        **vars(job),
        requirements=JobRequirements.model_validate(
            final_state["requirements"]
        ),
        validation_errors=final_state.get(
            "validation_errors", []
        )
    )
