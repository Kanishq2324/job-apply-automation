
import { useState, type FormEvent } from 'react'
import './style.css'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'

type JobRequirements = {
  must_have_skills: string[]
  nice_to_have_skills: string[]
  qualifications: string[]
  soft_skills: string[]
  responsibilities: string[]
  experience_level: string | null
}

type ResumeEvidence = {
  evidence: string
  source_section: string
}

type RequirementAssessment = {
  requirement: string
  category: string
  status: 'matched' | 'partially_matched' | 'not_found'
  evidence: ResumeEvidence[]
  explanation: string
}

type TransferableStrength = {
  strength: string
  relevance: string
  evidence: ResumeEvidence[]
}

type MatchReport = {
  overall_match_score: number
  scores: {
    requirement_coverage: number
    relevant_experience: number
    transferable_strengths_count: number
  }
  requirement_assessments: RequirementAssessment[]
  transferable_strengths: TransferableStrength[]
  strengths: string[]
  gaps: string[]
  role_positioning: string
}

type ResumeProfile = {
  professional_summary?: string | null
  technical_skills: string[]
  experience: {
    company?: string | null
    job_title?: string | null
    start_date?: string | null
    end_date?: string | null
    description: string[]
  }[]
  projects: {
    name: string
    description: string[]
    technologies: string[]
  }[]
  education: {
    degree?: string | null
    institution?: string | null
    graduation_year?: string | null
    details: string[]
  }[]
  certifications: {
    name: string
    issuer?: string | null
    year?: string | null
  }[]
  achievements: string[]
}

type MatchResponse = {
  job_url: string
  title: string
  company: string
  location: string
  description: string
  source: string
  requirements: JobRequirements
  job_validation_errors: string[]
  resume_profile: ResumeProfile
  match_report: MatchReport
  matching_validation_errors: string[]
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

function isStringList(value: unknown): value is string[] {
  return Array.isArray(value) && value.every((item) => typeof item === 'string')
}

function parseMatchResponse(data: unknown): MatchResponse {
  if (
    !isRecord(data) ||
    !isRecord(data.requirements) ||
    !isRecord(data.match_report) ||
    !isRecord(data.resume_profile)
  ) {
    throw new Error('The backend returned an incomplete matching response.')
  }

  const req = data.requirements
  const report = data.match_report
  const scores = report.scores
  const profile = data.resume_profile

  if (
    !isRecord(scores) ||
    !Array.isArray(report.requirement_assessments) ||
    !Array.isArray(report.transferable_strengths)
  ) {
    throw new Error('The backend returned an invalid match report.')
  }

  for (const field of ['title', 'company', 'description', 'job_url'] as const) {
    if (typeof data[field] !== 'string') {
      throw new Error(`Missing or invalid job field: ${field}`)
    }
  }

  if (
    typeof report.overall_match_score !== 'number' ||
    typeof scores.requirement_coverage !== 'number' ||
    typeof scores.relevant_experience !== 'number' ||
    !isStringList(report.strengths) ||
    !isStringList(report.gaps) ||
    typeof report.role_positioning !== 'string'
  ) {
    throw new Error('The backend returned an unexpected match report structure.')
  }

  if (
    !isStringList(req.must_have_skills) ||
    !isStringList(req.nice_to_have_skills) ||
    !isStringList(req.responsibilities)
  ) {
    throw new Error('The job requirements structure is invalid.')
  }

  return data as unknown as MatchResponse
}

function RequirementCard({
  title,
  items,
  emptyText = 'None explicitly listed',
}: {
  title: string
  items: string[]
  emptyText?: string
}) {
  return (
    <section className="requirement-card" aria-label={title}>
      <div className="card-heading">
        <h4>{title}</h4>
        {items.length > 0 && <span className="count">{items.length}</span>}
      </div>

      {items.length === 0 ? (
        <p className="empty-note">{emptyText}</p>
      ) : (
        <ul className="card-list">
          {items.map((item, index) => (
            <li key={`${index}-${item}`}>{item}</li>
          ))}
        </ul>
      )}
    </section>
  )
}

function StatusBadge({ status }: { status: RequirementAssessment['status'] }) {
  const labels = {
    matched: 'Matched',
    partially_matched: 'Partial match',
    not_found: 'Not found',
  }

  return (
    <span className={`status-badge ${status}`}>
      {labels[status]}
    </span>
  )
}

function ValidationWarnings({
  title,
  errors,
}: {
  title: string
  errors: string[]
}) {
  if (errors.length === 0) return null

  return (
    <div className="warning" role="status">
      <strong>{title}</strong>
      <ul>
        {errors.map((error, index) => (
          <li key={`${index}-${error}`}>{error}</li>
        ))}
      </ul>
    </div>
  )
}

export default function App() {
  const [url, setUrl] = useState('')
  const [resumeFile, setResumeFile] = useState<File | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState<MatchResponse | null>(null)

  async function analyze(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    if (!resumeFile) {
      setError('Please upload your resume first.')
      return
    }

    const extension = resumeFile.name.split('.').pop()?.toLowerCase()

    if (!extension || !['pdf', 'docx'].includes(extension)) {
      setError('Please upload a PDF or DOCX resume.')
      return
    }

    if (resumeFile.size > 10 * 1024 * 1024) {
      setError('Your resume must be 10 MB or smaller.')
      return
    }

    setLoading(true)
    setError('')
    setResult(null)

    try {
      const formData = new FormData()
      formData.append('job_url', url.trim())
      formData.append('resume_file', resumeFile)

      const response = await fetch(`${API_BASE}/api/matches/analyze`, {
        method: 'POST',
        body: formData,
      })

      const data: unknown = await response.json()

      if (!response.ok) {
        let message = `Request failed (HTTP ${response.status})`

        if (isRecord(data) && typeof data.detail === 'string') {
          message = data.detail
        } else if (isRecord(data) && Array.isArray(data.detail)) {
          message = data.detail
            .map((item) =>
              isRecord(item) && typeof item.msg === 'string'
                ? item.msg
                : 'Invalid input',
            )
            .join(', ')
        }

        throw new Error(message)
      }

      setResult(parseMatchResponse(data))
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : 'Something went wrong. Please try again.',
      )
    } finally {
      setLoading(false)
    }
  }

  async function copyDescription() {
    if (!result) return

    try {
      await navigator.clipboard.writeText(result.description)
    } catch {
      setError('Could not copy the job description.')
    }
  }

  return (
    <main className="page">
      <header className="header">
        <div className="logo" aria-hidden="true">
          JA<span>✦</span>
        </div>

        <div className="header-content">
          <span className="eyebrow">JOBAPPLY AI</span>
          <h1>Understand where you stand.</h1>
        </div>

        <span className="tag">MILESTONE 03</span>
      </header>

      <p className="lead">
        Add a public job posting and your resume. Our local LangGraph + Ollama
        workflow will analyze the requirements, identify relevant experience,
        and show where your profile aligns.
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
          />
        </div>

        <div className="upload-field">
          <label htmlFor="resume-file">Your resume</label>

          <input
            id="resume-file"
            type="file"
            accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            required
            onChange={(event) => {
              setResumeFile(event.target.files?.[0] ?? null)
            }}
          />

          <p className="hint">
            PDF or DOCX · Maximum 10 MB
          </p>

          {resumeFile && (
            <p className="selected-file">
              Selected: {resumeFile.name}
            </p>
          )}
        </div>

        <button className="primary-button" type="submit" disabled={loading}>
          {loading ? 'Analyzing your profile…' : 'Analyze my match →'}
        </button>

        <p className="hint">
          Your resume is used for this analysis. Review the results before
          making application decisions.
        </p>

        {loading && (
          <p className="loading-line" role="status">
            Extracting the job and resume, then running the matching workflow.
            This may take a few minutes on a local model.
          </p>
        )}
      </form>

      {error && (
        <div role="alert" className="error">
          {error}
        </div>
      )}

      {result && (
        <>
          <section className="result" aria-label="Candidate matching results">
            <div className="result-top">
              <div>
                <span className="eyebrow">MATCH ANALYSIS</span>
                <h2>{result.title}</h2>
                <p className="meta">
                  {result.company}
                  {result.location ? ` · ${result.location}` : ''}
                </p>
              </div>

              <span className="source">
                {result.source === 'structured_job_posting'
                  ? 'Structured JobPosting'
                  : 'HTML fallback'}
              </span>
            </div>

            <section className="score-section">
              <div className="score-main">
                <span className="eyebrow">OVERALL MATCH SCORE</span>
                <div className="score-value">
                  {result.match_report.overall_match_score.toFixed(1)}
                  <span>/ 100</span>
                </div>
                <p className="score-note">
                  An initial rule-based score from the extracted assessments,
                  not a hiring probability.
                </p>
              </div>

              <div className="score-breakdown">
                <div className="score-item">
                  <span>Requirement coverage</span>
                  <strong>
                    {result.match_report.scores.requirement_coverage.toFixed(1)}%
                  </strong>
                </div>

                <div className="score-item">
                  <span>Relevant experience</span>
                  <strong>
                    {result.match_report.scores.relevant_experience.toFixed(1)}%
                  </strong>
                </div>

                <div className="score-item">
                  <span>Transferable strengths</span>
                  <strong>
                    {result.match_report.scores.transferable_strengths_count}
                  </strong>
                </div>
              </div>
            </section>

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
                items={result.requirements.must_have_skills}
              />

              <RequirementCard
                title="Preferred technical skills"
                items={result.requirements.nice_to_have_skills}
              />

              <RequirementCard
                title="Qualifications"
                items={result.requirements.qualifications ?? []}
              />

              <section className="requirement-card">
                <div className="card-heading">
                  <h4>Experience</h4>
                </div>
                <p className="experience-text">
                  {result.requirements.experience_level ?? 'Not specified'}
                </p>
              </section>

              <RequirementCard
                title="Soft skills"
                items={result.requirements.soft_skills ?? []}
              />

              <RequirementCard
                title="Responsibilities"
                items={result.requirements.responsibilities}
              />
            </div>

            <div className="section-heading">
              <div>
                <span className="eyebrow">CANDIDATE COMPARISON</span>
                <h3>Requirement-by-requirement assessment</h3>
              </div>
            </div>

            <div className="assessment-list">
              {result.match_report.requirement_assessments.map((item, index) => (
                <article
                  className="assessment-card"
                  key={`${index}-${item.requirement}`}
                >
                  <div className="assessment-heading">
                    <div>
                      <span className="assessment-category">
                        {item.category.replaceAll('_', ' ')}
                      </span>
                      <h4>{item.requirement}</h4>
                    </div>

                    <StatusBadge status={item.status} />
                  </div>

                  <p className="assessment-explanation">
                    {item.explanation}
                  </p>

                  {item.evidence.length > 0 && (
                    <div className="resume-evidence">
                      <strong>Resume evidence</strong>

                      {item.evidence.map((evidence, evidenceIndex) => (
                        <div
                          className="evidence-item"
                          key={`${evidenceIndex}-${evidence.source_section}`}
                        >
                          <span className="evidence-section">
                            {evidence.source_section.replaceAll('_', ' ')}
                          </span>
                          <p>{evidence.evidence}</p>
                        </div>
                      ))}
                    </div>
                  )}
                </article>
              ))}
            </div>

            <div className="section-heading">
              <div>
                <span className="eyebrow">ADDITIONAL VALUE</span>
                <h3>Transferable strengths</h3>
              </div>
            </div>

            {result.match_report.transferable_strengths.length === 0 ? (
              <p className="empty-note">
                No additional transferable strengths were identified.
              </p>
            ) : (
              <div className="strength-grid">
                {result.match_report.transferable_strengths.map((item, index) => (
                  <article className="requirement-card" key={`${index}-${item.strength}`}>
                    <h4>{item.strength}</h4>
                    <p className="assessment-explanation">{item.relevance}</p>

                    {item.evidence.map((evidence, evidenceIndex) => (
                      <div className="evidence-item" key={evidenceIndex}>
                        <span className="evidence-section">
                          {evidence.source_section.replaceAll('_', ' ')}
                        </span>
                        <p>{evidence.evidence}</p>
                      </div>
                    ))}
                  </article>
                ))}
              </div>
            )}

            <div className="section-heading">
              <div>
                <span className="eyebrow">YOUR PROFILE</span>
                <h3>Strengths and gaps</h3>
              </div>
            </div>

            <div className="requirements-grid">
              <RequirementCard
                title="Matching strengths"
                items={result.match_report.strengths}
                emptyText="No strengths returned."
              />

              <RequirementCard
                title="Areas to improve"
                items={result.match_report.gaps}
                emptyText="No gaps returned."
              />
            </div>

            <section className="positioning-card">
              <span className="eyebrow">ROLE POSITIONING</span>
              <h3>How to present your experience</h3>
              <p>{result.match_report.role_positioning}</p>
            </section>

            <ValidationWarnings
              title="Job extraction warnings"
              errors={result.job_validation_errors}
            />

            <ValidationWarnings
              title="Matching validation warnings"
              errors={result.matching_validation_errors}
            />

            <details className="original-description">
              <summary>View original job description</summary>
              <div className="content-head">
                <h3>Job description</h3>
                <button
                  type="button"
                  className="subtle"
                  onClick={copyDescription}
                >
                  Copy description
                </button>
              </div>
              <pre className="description">{result.description}</pre>
            </details>

            <p className="footnote">
              Analysis only. Your resume has not been modified and no
              application has been submitted. Scores are preliminary and
              should not be treated as hiring predictions.
            </p>
          </section>
        </>
      )}

      <section className="roadmap" aria-label="Build roadmap">
        <span className="eyebrow">BUILD ROADMAP</span>

        <div className="steps">
          <div className="step complete">✓ 01 · URL → Job description</div>
          <div className="step complete">✓ 02 · LangGraph requirements analysis</div>
          <div className="step active">03 · Resume matching and tailoring</div>
          <div className="step">04 · Browser form preparation + review</div>
        </div>
      </section>
    </main>
  )
}
