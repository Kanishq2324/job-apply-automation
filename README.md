
# JobApply AI

### Understand the job first. Apply with confidence.

**JobApply AI** is an open-source, AI-powered job application assistant designed to make the job application process more transparent, efficient, and personalized.

Instead of manually reading lengthy job descriptions, identifying requirements, and guessing whether a role matches your experience, JobApply AI helps you understand what employers are actually looking for.

Built with **LangGraph, LangChain, Ollama, Qwen2.5, FastAPI, and React**, the project uses local large language models and structured AI workflows to turn job descriptions into actionable information.

> **Our vision:** Help job seekers spend less time decoding job postings and more time preparing meaningful, relevant applications.

**Current stage:** Job URL analysis, section-aware requirement extraction, and source-evidence validation are implemented. Resume matching, tailoring, and application automation are planned.

---

## The Problem We're Solving

Applying for jobs is often more difficult than it needs to be.

Job seekers regularly encounter:

- **Long, complicated job descriptions** that make it difficult to identify actual requirements.
- **Unclear technical expectations**, where example technologies are mistaken for mandatory skills.
- **Repetitive manual work**, comparing every job posting with the same resume.
- **Generic applications** that fail to highlight the most relevant experience.
- **Limited transparency**, making it difficult to understand why a particular skill matters.

For someone applying to multiple jobs, these challenges can add up quickly.

**JobApply AI aims to simplify that process, step by step.**

We want to build a system that helps candidates understand opportunities, evaluate their fit, tailor truthful applications, and eventually prepare application forms with human oversight.

---

## What JobApply AI Can Do Today

### 1. Analyze Real Job Postings

Paste a public job posting URL into the React dashboard.

JobApply AI extracts available information, including:

- Job title
- Company
- Location
- Original job description
- Structured job requirements

This provides a foundation for understanding the role without manually organizing the entire description.

### 2. Extract Six Requirement Categories

The AI organizes job descriptions into six meaningful categories:

| Category | What It Identifies |
|---|---|
| Required Technical Skills | Technical knowledge and capabilities expected from candidates |
| Preferred Technical Skills | Skills explicitly described as desirable or optional |
| Qualifications | Education, certifications, and language requirements |
| Experience | Stated professional experience requirements |
| Soft Skills | Communication, teamwork, adaptability, and behavioral skills |
| Responsibilities | Tasks and activities involved in the role |

The goal is to distinguish what an applicant needs to know from what they would actually do on the job.

### 3. Understand Job Description Sections

Job descriptions are not always structured consistently.

Some companies use headings such as:

- What You'll Do
- What You'll Bring
- Key Responsibilities
- Required Skills & Experience

JobApply AI identifies supported section patterns and separates job responsibilities from candidate requirements before running focused LLM extraction tasks.

For postings without recognizable headings, the system uses a full-description extraction fallback.

This approach helps reduce common classification errors, such as treating everyday responsibilities as mandatory technical qualifications.

### 4. Extract Supporting Evidence

JobApply AI doesn't only ask an LLM to identify requirements. It can also ask the model to locate supporting text from the original posting.

For example:

**Extracted requirement:** Python

**Supporting quote:** `- Python`

**Source section:** `Required skills`

A Python validation step checks whether the quoted content exists in the original job description and whether it is linked to an extracted requirement.

Currently, evidence extraction is limited to a subset of technical requirements while this feature is being developed.

**Important:** A matching source quote establishes traceability, not guaranteed semantic correctness. AI-generated classifications should still be reviewed.

### 5. Run AI Locally with Ollama

JobApply AI uses a locally hosted LLM through Ollama.

The current development setup uses:

**Qwen2.5 7B**

This lets developers experiment with LLM-powered extraction without needing a paid hosted inference API.

Inference runs locally, although downloading models and retrieving external job postings still require network access.

### 6. Display Results in a React Dashboard

The frontend provides:

- A job URL submission form
- Extracted job information
- Categorized technical and nontechnical requirements
- Expandable job descriptions
- Extraction and validation warnings
- Responsive result cards

The interface is designed to make complex job information easier to understand at a glance.

---

## How It Works

```mermaid
flowchart TD
    A["User enters job URL"] --> B["FastAPI Backend"]
    B --> C["Extract job description"]
    C --> D["LangGraph Workflow"]

    D --> E["Clean job description"]
    E --> F["Identify job sections"]

    F --> G["Candidate requirements extraction"]
    F --> H["Responsibilities extraction"]

    G --> I["Merge six categories"]
    H --> I

    I --> J["Evidence extraction"]
    J --> K["Python validation"]
    K --> L["Structured API response"]
    L --> M["React Dashboard"]
```

### Behind the Scenes

**Step 1 — URL Extraction**

The backend retrieves available job information from the provided public URL.

**Step 2 — Description Cleaning**

Python normalizes the extracted text while preserving useful section boundaries and line breaks.

**Step 3 — Section Identification**

The workflow attempts to separate employer responsibilities from candidate requirements.

**Step 4 — LLM-Based Classification**

Qwen processes the relevant sections and generates structured outputs using Pydantic schemas.

**Step 5 — Evidence Extraction**

A separate LLM task searches for supporting quotes for selected technical requirements.

**Step 6 — Deterministic Validation**

Python checks extracted values for issues such as duplicates, source mismatches, missing categories, and suspicious entries.

**Step 7 — Results**

FastAPI returns the structured analysis to the React dashboard.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI |
| Agent Orchestration | LangGraph |
| LLM Integration | LangChain, LangChain Ollama |
| Local LLM Runtime | Ollama |
| Current Language Model | Qwen2.5 7B |
| Data Validation | Pydantic |
| Development Tools | uv, Git, VS Code |

### Why LangGraph?

Job analysis involves more than a single question to an LLM.

It requires multiple coordinated operations:

- Cleaning source text
- Understanding job sections
- Extracting candidate requirements
- Extracting responsibilities
- Finding evidence
- Validating and combining results

LangGraph provides a structured way to organize these operations as a workflow.

As JobApply AI grows, this architecture can support additional agents for resume matching, tailoring, and application preparation.

---

## Project Structure

```text
jobapply-ai-starter/
|
|-- backend/
|   |-- app/
|   |   |-- agent/
|   |   |   |-- state.py
|   |   |   |-- schemas.py
|   |   |   |-- llm.py
|   |   |   |-- nodes.py
|   |   |   |-- graph.py
|   |   |
|   |   |-- extractor.py
|   |   |-- main.py
|   |
|   |-- tests/
|   |-- run_agent.py
|   |-- pyproject.toml
|
|-- frontend/
|   |-- src/
|   |   |-- App.tsx
|   |   |-- style.css
|   |
|   |-- package.json
|
|-- README.md
```

### Important Files

**`extractor.py`** — Retrieves job information from public job postings.

**`schemas.py`** — Defines Pydantic models for extracted requirements and supporting evidence.

**`state.py`** — Defines the LangGraph workflow state.

**`llm.py`** — Configures the local Ollama model.

**`nodes.py`** — Implements cleaning, section-aware extraction, evidence generation, and validation logic.

**`graph.py`** — Connects workflow nodes in their execution order.

**`main.py`** — Exposes the FastAPI endpoints used by the frontend.

**`App.tsx`** — Implements the React job-analysis interface.

---

## Getting Started

### Prerequisites

Install the following before running the project:

- Python (use a version compatible with `backend/pyproject.toml`)
- [uv](https://docs.astral.sh/uv/)
- [Node.js and npm](https://nodejs.org/)
- [Ollama](https://ollama.com/)
- Git

A machine with sufficient RAM or GPU memory is recommended for running a 7B-parameter model locally.

### 1. Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
cd jobapply-ai-starter
```

Replace `YOUR_REPOSITORY_URL` with this project's actual GitHub clone URL.

### 2. Download the Language Model

Make sure Ollama is installed and running.

```bash
ollama pull qwen2.5:7b
```

Verify the installation:

```bash
ollama list
```

The installed model name should match the model configured in `backend/app/agent/llm.py`.

### 3. Set Up the Backend

Open a terminal in the project directory:

```bash
cd backend
```

Install Python dependencies:

```bash
uv sync
```

Start the FastAPI server:

```bash
uv run python -m uvicorn app.main:app --reload
```

The backend should be available at:

`http://127.0.0.1:8000`

FastAPI's interactive API documentation is available at:

`http://127.0.0.1:8000/docs`

Keep this terminal running.

### 4. Set Up the Frontend

Open another terminal from the project root:

```bash
cd frontend
npm install
npm run dev
```

Open the URL displayed by Vite, typically:

`http://localhost:5173`

### 5. Analyze a Job

1. Open the React application.
2. Paste a public job posting URL.
3. Click **Analyze job**.
4. Review the structured requirements.
5. Check any extraction warnings against the original posting.

The first request may take longer because Ollama needs to load the model.

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Backend health check |
| POST | `/api/jobs/analyze` | Extract job details |
| POST | `/api/jobs/analyze-ai` | Extract job details and run AI analysis |

### Example Request

```http
POST /api/jobs/analyze-ai
Content-Type: application/json

{
  "job_url": "https://example.com/jobs/sample-role"
}
```

### Simplified Example Response

The response contains job information, six requirement categories, supporting evidence, and validation warnings.

```json
{
  "job_url": "https://example.com/jobs/sample-role",
  "title": "AI Engineer",
  "company": "Example Company",
  "location": "Remote",
  "description": "...",
  "source": "...",
  "requirements": {
    "must_have_skills": [
      "Python",
      "FastAPI"
    ],
    "nice_to_have_skills": [
      "Docker"
    ],
    "qualifications": [
      "Bachelor's degree"
    ],
    "soft_skills": [
      "Communication"
    ],
    "responsibilities": [
      "Build backend APIs"
    ],
    "experience_level": "1-3 years",
    "requirement_evidence": [
      {
        "requirement": "Python",
        "category": "must_have_skills",
        "examples": [],
        "source_quote": "- Python",
        "source_section": "Required skills"
      }
    ]
  },
  "validation_errors": []
}
```

This is an illustrative response, not output from a live request.

---

## Development and Testing

To run the local LangGraph example:

```bash
cd backend
uv run python run_agent.py
```

This runs the workflow against a sample AI Engineer description without requiring the React frontend.

For real-world testing, use publicly accessible job postings and compare the extracted results with the original descriptions.

Useful things to inspect:

- Whether required and preferred skills are correctly distinguished
- Whether responsibilities are separated from qualifications
- Whether experience is preserved accurately
- Whether example technologies are treated as alternatives
- Whether evidence quotes match the source
- Whether unsupported claims are flagged

---

## Current Limitations

JobApply AI is under active development.

**Extraction accuracy:** Local LLMs can still misclassify requirements, omit information, or generate unsupported claims.

**Job website compatibility:** Some sites require authentication, render content dynamically, or block automated retrieval.

**Section detection:** Not every job posting uses recognizable headings. The workflow includes a fallback, but results may be less consistent.

**Evidence coverage:** Supporting evidence is currently generated for only a limited number of required technical skills.

**Validation limitations:** Deterministic source matching cannot guarantee that an AI-generated interpretation is semantically correct.

**Application submission:** The current application analyzes job postings. It does not automatically submit job applications.

Always review the original posting before making an application decision.

---

## Roadmap

JobApply AI is being developed incrementally.

| Milestone | Feature | Status |
|---|---|---|
| 1 | Extract job data from public URLs | Implemented |
| 2 | LangGraph + Ollama requirement analysis | Implemented |
| 3 | Section-aware extraction and evidence validation | Working; improving |
| 4 | PDF/DOCX resume parsing | Planned |
| 5 | Explainable resume-to-job matching | Planned |
| 6 | Job-specific resume tailoring | Planned |
| 7 | Application form preparation with Playwright | Planned |
| 8 | Human review and controlled submission workflow | Planned |

### Next: Resume Parsing and Matching

The next major feature will allow users to provide a resume and compare their documented skills, projects, qualifications, and experience with a job's requirements.

The goal is to generate an explainable match report showing:

- Requirements supported by the resume
- Relevant projects and experience
- Missing or unverified qualifications
- Suggestions for improving application relevance

**No experience, skills, degrees, or achievements should be invented.**

### Future: Resume Tailoring

Future versions aim to generate job-specific resume drafts that emphasize existing, verified experience without fabricating qualifications.

### Future: Application Automation

The longer-term vision includes browser automation to help prepare application forms.

The intended workflow will keep the user in control, including review of application information and explicit confirmation before final submission. CAPTCHA and other human-verification requirements will not be bypassed.

---

## How This Can Help Real Job Seekers

JobApply AI is being designed around practical, everyday challenges.

**Less manual reading**

Turn long job postings into structured summaries that are easier to evaluate.

**Better understanding of requirements**

Distinguish mandatory capabilities from examples, optional skills, and routine responsibilities.

**More transparent AI decisions**

Use source evidence and validation warnings instead of treating every model-generated claim as unquestionable truth.

**More relevant applications**

As resume matching and tailoring are implemented, help users emphasize experience that genuinely relates to a particular role.

**Human control**

Keep applicants responsible for reviewing their information and deciding where and how to apply.

The objective isn't to apply to hundreds of jobs blindly. It's to help people make more informed applications with less repetitive effort.

---

## Responsible AI Principles

JobApply AI is being built with several principles in mind:

1. **Accuracy over automation speed.** Incorrect requirements can lead to misleading resume recommendations.
2. **Evidence over unsupported claims.** Important conclusions should be traceable to the original posting where possible.
3. **No fabricated qualifications.** Resume tailoring must reflect real candidate experience.
4. **Privacy-conscious design.** Local LLM inference reduces reliance on external inference providers, though public job extraction still involves network requests.
5. **Human oversight.** Users should review AI-generated information and control final application decisions.

---

## Contributing

Contributions, suggestions, bug reports, and ideas are welcome.

Areas of particular interest include:

- Improving extraction accuracy across different job websites
- Adding more reliable job-section detection
- Evaluating different local LLMs
- Expanding source-evidence coverage
- Improving resume parsing and matching
- Writing regression tests for real-world job descriptions
- Enhancing accessibility and frontend usability

If you find an issue, please include the relevant reproduction steps and non-sensitive sample input where possible.

---

## Project Vision

Finding a job should involve demonstrating your abilities—not spending hours interpreting inconsistent job descriptions and repeating the same application work.

**JobApply AI is an effort to make job applications more understandable, explainable, personalized, and efficient.**

We're building it one reliable feature at a time.

---

**JobApply AI — Understand the job. Know your strengths. Apply with confidence.**
