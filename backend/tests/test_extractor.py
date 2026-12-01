from fastapi.testclient import TestClient

from app.extractor import ExtractionError, parse_job_html, validate_public_job_url
from app.main import app

SAMPLE = """
<html><head><script type="application/ld+json">
{"@context":"https://schema.org", "@type":"JobPosting",
 "title":"AI Engineer", "hiringOrganization":{"name":"Example Startup"},
 "jobLocation":{"address":{"addressLocality":"Delhi", "addressCountry":"India"}},
 "description":"<p>Build LangGraph agents and Python APIs.</p><p>Work with PostgreSQL.</p>"}
</script></head><body></body></html>
"""


def test_structured_job_posting_extraction():
    job = parse_job_html(SAMPLE)
    assert job.title == "AI Engineer"
    assert job.company == "Example Startup"
    assert "Delhi" in job.location
    assert "LangGraph" in job.description
    assert job.source == "structured_job_posting"


def test_rejects_local_url():
    try:
        validate_public_job_url("https://127.0.0.1/internal")
    except ExtractionError:
        pass
    else:
        raise AssertionError("Should reject local addresses")


def test_health_endpoint():
    response = TestClient(app).get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_invalid_url_payload():
    response = TestClient(app).post("/api/jobs/analyze", json={"job_url": "not a url"})
    assert response.status_code == 422
