from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl

from .extractor import ExtractionError, extract_job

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


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/jobs/analyze", response_model=JobResponse)
async def analyze_job(payload: JobRequest):
    try:
        job = await extract_job(str(payload.job_url))
    except ExtractionError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return JobResponse(job_url=str(payload.job_url), **vars(job))
