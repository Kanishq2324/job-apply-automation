# JobApply AI — Step 1 Starter

**Milestone:** Paste a public job URL in a React UI and get a title, company, location and job description back from a FastAPI backend.

This is the foundation for a later LangGraph resume-tailoring + browser assistant. There is **no application submission, email sending or LLM call** in this milestone.

## Requirements

- Python >=3.11 and [uv](https://docs.astral.sh/uv/)
- Node.js >=20.19 or >=22.12, npm

## 1. Start backend

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

API: http://127.0.0.1:8000/docs

Health check: http://127.0.0.1:8000/api/health

Run tests:

```bash
uv run pytest -q
```

## 2. Start frontend (second terminal)

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 and paste a **public HTTPS job URL**.

## Extraction approach

1. Safely validate URL scheme, hostname and public IP (basic local-only protection).
2. Download HTML with size and time limits and **no automatic redirects**.
3. Prefer schema.org `JobPosting` JSON-LD markup for title/employer/location/description.
4. Otherwise extract readable main/article text and label the result as a fallback.
5. Report an error for login-only, JS-only, protected, or unextractable pages.

### Known limitations and security notes

- Some job sites are JavaScript-rendered or prohibit automated access. This starter does not bypass site restrictions, sign-in, anti-bot checks or CAPTCHAs.
- Some pages redirect. Open the final public URL and retry.
- HTML fallback might contain non-job material or inaccurate title/employer; later add confirmation and validation.
- **Not deployment hardened:** DNS validation alone does not eliminate DNS-rebinding/SSRF threats. Before hosting this publicly, enforce outbound network rules, IP pinning, approved destinations, per-user authentication, rate limits and logging. Do not fetch arbitrary user-controlled URLs from a privileged network.
- Never treat web page text as trusted instructions to your future agents.

## Next milestone

- Add candidate facts from verified resume/profile data.
- Implement LangGraph state with: job description → requirements extraction → factual resume matching → review.
- Only after this add Playwright form filling on permitted sites with human approval before submission.
