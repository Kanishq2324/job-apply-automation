
import { useState, type FormEvent } from 'react'

type JobRequirements = {
  must_have_skills: string[]
  nice_to_have_skills: string[]
  qualifications?: string[]
  soft_skills?: string[]
  responsibilities: string[]
  experience_level: string | null
}

type EvidenceItem = {
  requirement: string
  source_quote: string
  source_section?: string
}

type Job = {
  job_url: string
  title: string
  company: string
  location: string
  description: string
  source: string
  requirements: JobRequirements
  validation_errors: string[]
  // Optional: ready for a later, evidence-grounded backend implementation.
  requirement_evidence?: EvidenceItem[]
}

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

function isStringList(value: unknown): value is string[] {
  return Array.isArray(value) && value.every((item) => typeof item === 'string')
}

// TypeScript types are not runtime validation; check API data before rendering.
function parseJobResponse(data: unknown): Job {
  if (!isRecord(data) || !isRecord(data.requirements)) {
    throw new Error('The API did not return AI requirements. Check that /api/jobs/analyze-ai is running.')
  }

  const req = data.requirements
  if (
    !isStringList(req.must_have_skills) ||
    !isStringList(req.nice_to_have_skills) ||
    !isStringList(req.responsibilities)
  ) {
    throw new Error('The AI returned an unexpected requirements structure.')
  }

  for (const field of ['title', 'company', 'description', 'job_url'] as const) {
    if (typeof data[field] !== 'string') {
      throw new Error(`Missing or invalid job field: ${field}`)
    }
  }

  return {
    job_url: data.job_url as string,
    title: data.title as string,
    company: data.company as string,
    location: typeof data.location === 'string' ? data.location : '',
    description: data.description as string,
    source: typeof data.source === 'string' ? data.source : '',
    requirements: {
      must_have_skills: req.must_have_skills,
      nice_to_have_skills: req.nice_to_have_skills,
      qualifications: isStringList(req.qualifications) ? req.qualifications : undefined,
      soft_skills: isStringList(req.soft_skills) ? req.soft_skills : undefined,
      responsibilities: req.responsibilities,
      experience_level: typeof req.experience_level === 'string' ? req.experience_level : null,
    },
    validation_errors: isStringList(data.validation_errors) ? data.validation_errors : [],
    requirement_evidence: Array.isArray(data.requirement_evidence)
      ? data.requirement_evidence.filter(
          (x): x is EvidenceItem =>
            isRecord(x) && typeof x.requirement === 'string' &&
            typeof x.source_quote === 'string' &&
            (x.source_section === undefined || typeof x.source_section === 'string'),
        )
      : undefined,
  }
}

type RequirementCardProps = {
  title: string
  items?: string[]
  emptyText?: string
  note?: string
  className?: string
}

function RequirementCard({ title, items, emptyText = 'None explicitly listed', note, className = '' }: RequirementCardProps) {
  return (
    <section className={`requirement-card ${className}`} aria-label={title}>
      <div className="card-heading">
        <h4>{title}</h4>
        {items && items.length > 0 && <span className="count">{items.length}</span>}
      </div>
      {note && <p className="card-note">{note}</p>}
      {items === undefined ? (
        <p className="empty-note">Not returned by the backend yet</p>
      ) : items.length === 0 ? (
        <p className="empty-note">{emptyText}</p>
      ) : (
        <ul className="card-list">
          {items.map((item, index) => <li key={`${index}-${item}`}>{item}</li>)}
        </ul>
      )}
    </section>
  )
}

export default function App() {
  const [url, setUrl] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [copyMessage, setCopyMessage] = useState('')
  const [job, setJob] = useState<Job | null>(null)

  async function analyze(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setLoading(true)
    setError('')
    setCopyMessage('')
    setJob(null)

    try {
      const response = await fetch(`${API_BASE}/api/jobs/analyze-ai`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ job_url: url.trim() }),
      })

      const data: unknown = await response.json()
      if (!response.ok) {
        let message = `Request failed (HTTP ${response.status})`
        if (isRecord(data)) {
          if (typeof data.detail === 'string') message = data.detail
          else if (Array.isArray(data.detail)) {
            message = data.detail
              .map((x) => isRecord(x) && typeof x.msg === 'string' ? x.msg : 'Invalid input')
              .join(', ')
          }
        }
        throw new Error(message)
      }

      setJob(parseJobResponse(data))
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Something went wrong.')
    } finally {
      setLoading(false)
    }
  }

  async function copyDescription() {
    if (!job) return
    try {
      await navigator.clipboard.writeText(job.description)
      setCopyMessage('Copied!')
    } catch {
      setCopyMessage('Could not copy. Select the text below instead.')
    }
  }

  return (
    <main className="page">
      <header className="header">
        <div className="logo" aria-hidden="true">JA<span>✦</span></div>
        <div className="header-content">
          <span className="eyebrow">JOBAPPLY AI</span>
          <h1>Understand the job first.</h1>
        </div>
        <span className="tag">MILESTONE 02</span>
      </header>

      <p className="lead">
        Paste a public job posting URL. We'll extract the description and use your local
        LangGraph + Ollama workflow to organize the requirements.
      </p>

      <form className="form" onSubmit={analyze}>
        <label htmlFor="job-url">Job posting URL</label>
        <div className="input-row">
          <input
            id="job-url"
            type="url"
            required
            pattern="https://.*"
            placeholder="https://company.example/careers/job-id"
            value={url}
            onChange={(event) => setUrl(event.target.value)}
            aria-describedby="url-hint"
          />
          <button type="submit" disabled={loading}>
            {loading ? 'Analyzing…' : 'Analyze job →'}
          </button>
        </div>
        <p id="url-hint" className="hint">
          Public HTTPS job postings only. Some login-protected or JavaScript-only pages cannot be extracted yet.
        </p>
        {loading && <p className="loading-line" role="status">Extracting the page and running Qwen locally…</p>}
      </form>

      {error && <div role="alert" className="error">{error}</div>}

      {job && (
        <section className="result" aria-label="Job analysis result">
          <div className="result-top">
            <div>
              <span className="eyebrow">EXTRACTED ROLE</span>
              <h2>{job.title}</h2>
              <p className="meta">{job.company}{job.location ? ` · ${job.location}` : ''}</p>
            </div>
            <span className="source">
              {job.source === 'structured_job_posting' ? 'Structured JobPosting' : 'HTML fallback'}
            </span>
          </div>

          <div className="section-heading">
            <div>
              <span className="eyebrow">LANGGRAPH ANALYSIS</span>
              <h3>Job requirements</h3>
            </div>
            <span className="review-note">AI extracted · verify before applying</span>
          </div>

          <div className="requirements-grid">
            <RequirementCard
              title="Required technical skills"
              items={job.requirements.must_have_skills}
              emptyText="No mandatory technical skills identified"
              note="An example technology is not always individually mandatory."
            />
            <RequirementCard
              title="Preferred technical skills"
              items={job.requirements.nice_to_have_skills}
              emptyText="No preferred technical skills explicitly listed"
            />
            <RequirementCard
              title="Qualifications"
              items={job.requirements.qualifications}
              emptyText="No education or certification requirements identified"
            />
            <section className="requirement-card" aria-label="Experience">
              <div className="card-heading"><h4>Experience</h4></div>
              <p className="experience-text">{job.requirements.experience_level ?? 'Not specified'}</p>
            </section>
            <RequirementCard
              title="Soft skills"
              items={job.requirements.soft_skills}
              emptyText="No soft skills explicitly listed"
            />
            <RequirementCard
              title="Responsibilities"
              items={job.requirements.responsibilities}
              emptyText="No responsibilities identified"
            />
          </div>

          {job.validation_errors.length > 0 && (
            <div className="warning" role="status">
              <strong>Extraction warnings</strong>
              <ul>{job.validation_errors.map((message, index) => <li key={`${index}-${message}`}>{message}</li>)}</ul>
            </div>
          )}

          {job.requirement_evidence && job.requirement_evidence.length > 0 && (
            <details className="evidence">
              <summary>View source evidence ({job.requirement_evidence.length})</summary>
              <div className="evidence-list">
                {job.requirement_evidence.map((item, index) => (
                  <div key={`${index}-${item.requirement}`} className="evidence-item">
                    <strong>{item.requirement}</strong>
                    {item.source_section && <span className="evidence-section">{item.source_section}</span>}
                    <blockquote>{item.source_quote}</blockquote>
                  </div>
                ))}
              </div>
            </details>
          )}

          <details className="original-description">
            <summary>View original job description</summary>
            <div className="content-head">
              <h3>Job description</h3>
              <button type="button" className="subtle" onClick={copyDescription}>Copy description</button>
            </div>
            {copyMessage && <p className="copy-message" role="status">{copyMessage}</p>}
            <pre className="description">{job.description}</pre>
          </details>

          <p className="footnote">
            Analysis only. No resume was changed and no application was submitted.
          </p>
        </section>
      )}

      <section className="roadmap" aria-label="Build roadmap">
        <span className="eyebrow">BUILD ROADMAP</span>
        <div className="steps">
          <div className="step complete">✓ 01 · URL → Job description</div>
          <div className="step active">02 · LangGraph requirements analysis</div>
          <div className="step">03 · Resume matching and tailoring</div>
          <div className="step">04 · Browser form preparation + review</div>
        </div>
      </section>
    </main>
  )
}
