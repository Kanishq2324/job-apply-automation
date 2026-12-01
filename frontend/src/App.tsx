import { useState, type FormEvent } from 'react'

type Job = {
  job_url: string
  title: string
  company: string
  location: string
  description: string
  source: string
}

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'

export default function App() {
  const [url, setUrl] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [job, setJob] = useState<Job | null>(null)

  async function analyze(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    setLoading(true)
    setError('')
    setJob(null)
    try {
      const response = await fetch(`${API_BASE}/api/jobs/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ job_url: url.trim() }),
      })
      const data: unknown = await response.json()
      if (!response.ok) {
        const payload = data as { detail?: string | { msg?: string }[] }
        const detail = Array.isArray(payload.detail)
          ? payload.detail.map(x => x.msg || 'Invalid input').join(', ')
          : payload.detail
        throw new Error(detail || 'Could not analyze this job.')
      }
      setJob(data as Job)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="page">
      <header className="header">
        <div className="logo">JA<span>✦</span></div>
        <div><span className="eyebrow">JOBAPPLY AI</span><h1>Understand the job first.</h1></div>
        <div className="tag">MILESTONE 01</div>
      </header>
      <p className="lead">Paste a public job posting URL. We'll extract the role, employer, location and description—then later hand that structured data to LangGraph.</p>
      <form onSubmit={analyze} className="form">
        <label htmlFor="job-url">Job posting URL</label>
        <div className="input-row">
          <input id="job-url" type="url" required pattern="https://.*" placeholder="https://company.example/careers/ai-engineer" value={url} onChange={e => setUrl(e.target.value)} />
          <button type="submit" disabled={loading}>{loading ? 'Analyzing…' : 'Analyze job →'}</button>
        </div>
        <p className="hint">Public HTTPS HTML pages only. Protected, login-only or JavaScript-only pages may not work in this first version.</p>
      </form>
      {error && <div role="alert" className="error">{error}</div>}
      {job && <section className="result">
        <div className="result-top"><div><div className="eyebrow">EXTRACTED ROLE</div><h2>{job.title}</h2><p className="meta">{job.company} <span>·</span> {job.location}</p></div><span className="source">{job.source === 'structured_job_posting' ? 'Structured JobPosting' : 'HTML fallback'}</span></div>
        <div className="content-head"><h3>Job description</h3><button type="button" className="subtle" onClick={() => navigator.clipboard.writeText(job.description)}>Copy description</button></div>
        <pre className="description">{job.description}</pre>
        <p className="footnote">Step 1 complete. No resume was modified and no application was submitted.</p>
      </section>}
      <section className="roadmap"><div className="eyebrow">BUILD ROADMAP</div><div className="steps"><div className="step active">01 · URL → Job description</div><div className="step">02 · LangGraph resume tailoring</div><div className="step">03 · Browser form preparation</div><div className="step">04 · Human review / submit</div></div></section>
    </main>
  )
}
