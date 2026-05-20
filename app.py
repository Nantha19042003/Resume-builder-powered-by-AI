
import React, { useMemo, useState } from 'react'
import {
  Sparkles,
  Wand2,
  FileText,
  Target,
  AlertTriangle,
  Copy,
  Download,
  RefreshCcw,
  Bot,
  BadgeCheck,
  ArrowRight,
  ShieldCheck,
  Zap,
  LayoutPanelLeft,
  BotMessageSquare,
} from 'lucide-react'

const API_BASE = import.meta.env.VITE_API_BASE_URL || ''

const starterResume = `NANTHA KUMAR R
Full Stack Developer | React | Python | Shopify

SUMMARY
Results-focused developer with 2+ years of experience building responsive web apps, Shopify storefronts, and backend tools. Comfortable with React, Python, REST APIs, SQL, and performance optimization.

SKILLS
React, JavaScript, TypeScript, Python, FastAPI, Shopify, Liquid, REST APIs, SQL, Git, HTML, CSS

EXPERIENCE
Front-End Developer
- Built reusable UI components for ecommerce flows, improving maintainability.
- Optimized page speed and reduced layout shifts across key product pages.
- Collaborated with designers and stakeholders to ship on-brand experiences.

PROJECTS
Resume Generator
- Created a web app that turns job descriptions into optimized resume suggestions.
- Implemented scoring and keyword analysis to improve ATS alignment.`

const starterJd = `We are looking for a React and Python developer who can build modern web applications, work with REST APIs, optimize user experience, and collaborate with product and design teams. Strong knowledge of JavaScript, TypeScript, FastAPI, SQL, and performance optimization is preferred. Experience with AI-driven workflows and content generation is a plus.`

const defaultAnalysis = {
  ats_score: 0,
  headline: 'Drop your resume and job description to get a tailored optimization plan.',
  summary: 'The system will score keyword alignment, highlight missing skills, and suggest stronger bullets.',
  matched_keywords: [],
  missing_keywords: [],
  section_feedback: [
    'Use a clear headline and summary.',
    'Add measurable impact where possible.',
    'Mirror key terms from the job description.',
  ],
  rewritten_summary: 'Add a 2-line summary that matches the target role and includes your strongest skills.',
  cover_letter: 'A personalized cover letter draft will appear here.',
  bullets: [
    'Replace vague bullets with action + impact + metric.',
    'Use stronger verbs like built, shipped, improved, reduced, launched.',
    'Keep each bullet concise and specific.',
  ],
  action_items: [
    'Add 5–8 relevant keywords from the job post.',
    'Quantify at least 2 achievements.',
    'Place the most relevant experience near the top.',
  ],
  resume_health: {
    completeness: 64,
    clarity: 66,
    impact: 61,
    alignment: 58,
  },
}

function splitKeywords(text) {
  return text.toLowerCase().replace(/[^a-z0-9+.#\s]/g, ' ').split(/\s+/).filter(Boolean)
}
function unique(arr) { return [...new Set(arr)] }

function Badge({ children, tone = 'soft' }) {
  return <span className={`badge badge-${tone}`}>{children}</span>
}
function SectionTitle({ icon: Icon, title, subtitle }) {
  return (
    <div className="section-title">
      <div className="section-title-icon"><Icon size={18} /></div>
      <div><h3>{title}</h3><p>{subtitle}</p></div>
    </div>
  )
}
function ScoreRing({ score }) {
  const normalized = Math.max(0, Math.min(100, score))
  const dash = 2 * Math.PI * 44
  const offset = dash - (dash * normalized) / 100
  return (
    <div className="score-ring-wrap">
      <svg viewBox="0 0 110 110" className="score-ring">
        <circle cx="55" cy="55" r="44" className="score-ring-bg" />
        <circle cx="55" cy="55" r="44" className="score-ring-progress" strokeDasharray={dash} strokeDashoffset={offset} />
      </svg>
      <div className="score-ring-copy"><div className="score-number">{normalized}</div><div className="score-label">ATS score</div></div>
    </div>
  )
}

export default function App() {
  const [resumeText, setResumeText] = useState(starterResume)
  const [jdText, setJdText] = useState(starterJd)
  const [analysis, setAnalysis] = useState(defaultAnalysis)
  const [loading, setLoading] = useState(false)
  const [tab, setTab] = useState('resume')
  const [notice, setNotice] = useState('Ready to optimize.')
  const [lastCopied, setLastCopied] = useState('')

  const summaryStats = useMemo(() => {
    const chars = resumeText.length
    const words = resumeText.trim().split(/\s+/).filter(Boolean).length
    const lines = resumeText.split('\n').filter(Boolean).length
    return { chars, words, lines }
  }, [resumeText])

  function setPreset(type) {
    if (type === 'designer') {
      setResumeText(`PRIYA S
Product Designer | UX | Research | Prototyping

SUMMARY
Creative product designer focused on intuitive interfaces and evidence-based design systems.

SKILLS
Figma, UX Research, Wireframing, Prototyping, Design Systems, Accessibility

EXPERIENCE
Product Designer
- Reworked onboarding screens to reduce drop-off.
- Collaborated with engineering and product to ship responsive interfaces.`)
      setJdText(`We need a product designer who can translate research into clean user experiences, create reusable design systems, and partner with engineering on accessible web products.`)
    } else if (type === 'developer') {
      setResumeText(starterResume)
      setJdText(starterJd)
    } else {
      setResumeText(`M. KUMAR
Data Analyst | SQL | Python | BI Dashboards

SUMMARY
Analytical data professional with a focus on reporting, automation, and business insights.

SKILLS
SQL, Python, Excel, Power BI, Tableau, Statistics, Data Cleaning

EXPERIENCE
Data Analyst
- Built dashboards for leadership reporting.
- Automated recurring reports and improved data accuracy.`)
      setJdText(`We are hiring a data analyst with strong SQL, Python, dashboarding, and storytelling skills. Experience translating business questions into insights is essential.`)
    }
    setNotice('Loaded a sample profile.')
  }

  async function callApi(path, payload) {
    const res = await fetch(`${API_BASE}${path}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
    if (!res.ok) throw new Error(`Request failed (${res.status})`)
    return res.json()
  }

  async function runAnalysis() {
    setLoading(true)
    setNotice('Analyzing keywords, structure, and role fit...')
    try {
      const data = await callApi('/api/analyze', { resume_text: resumeText, job_description: jdText })
      setAnalysis(data)
      setNotice('Optimization complete.')
    } catch {
      setNotice('Backend unavailable. Showing the built-in fallback analysis.')
      setAnalysis(buildFallbackAnalysis(resumeText, jdText))
    } finally {
      setLoading(false)
    }
  }

  async function buildSummary() {
    setLoading(true)
    try {
      const data = await callApi('/api/summary', { resume_text: resumeText, job_description: jdText })
      setAnalysis((current) => ({ ...current, rewritten_summary: data.summary }))
      setNotice('Summary refreshed.')
    } catch {
      const summary = buildFallbackSummary(resumeText, jdText)
      setAnalysis((current) => ({ ...current, rewritten_summary: summary }))
      setNotice('Summary generated locally.')
    } finally {
      setLoading(false)
    }
  }

  async function buildCoverLetter() {
    setLoading(true)
    try {
      const data = await callApi('/api/cover-letter', { resume_text: resumeText, job_description: jdText })
      setAnalysis((current) => ({ ...current, cover_letter: data.cover_letter }))
      setNotice('Cover letter drafted.')
    } catch {
      const cover = buildFallbackCover(resumeText, jdText)
      setAnalysis((current) => ({ ...current, cover_letter: cover }))
      setNotice('Cover letter generated locally.')
    } finally {
      setLoading(false)
    }
  }

  async function improveBullets() {
    setLoading(true)
    try {
      const data = await callApi('/api/bullets', { resume_text: resumeText, job_description: jdText })
      setAnalysis((current) => ({ ...current, bullets: data.bullets }))
      setNotice('Bullets upgraded.')
    } catch {
      const bullets = buildFallbackBullets(resumeText, jdText)
      setAnalysis((current) => ({ ...current, bullets }))
      setNotice('Bullet improvements generated locally.')
    } finally {
      setLoading(false)
    }
  }

  async function copyText(text, label) {
    await navigator.clipboard.writeText(text)
    setLastCopied(label)
    setTimeout(() => setLastCopied(''), 1600)
  }

  const healthColor = analysis.ats_score >= 80 ? 'excellent' : analysis.ats_score >= 65 ? 'good' : 'needs-work'

  return (
    <div className="app-shell">
      <div className="bg-glow bg-glow-one" />
      <div className="bg-glow bg-glow-two" />
      <header className="hero">
        <div className="hero-copy">
          <div className="hero-badge"><Sparkles size={14} /><span>ResumeForge AI</span></div>
          <h1>Stunning AI Resume Builder for ATS wins, stronger bullets, and job-fit tailoring.</h1>
          <p>Paste a resume, paste a job description, and let the studio score alignment, surface gaps, generate polished summaries, and rewrite bullets with stronger impact.</p>
          <div className="hero-actions">
            <button className="primary-btn" onClick={runAnalysis} disabled={loading}><Bot size={18} />Analyze resume</button>
            <button className="secondary-btn" onClick={() => setPreset('developer')}><RefreshCcw size={18} />Load sample</button>
          </div>
          <div className="hero-tags">
            <Badge tone="accent">ATS score</Badge>
            <Badge tone="accent">Keyword gap scan</Badge>
            <Badge tone="accent">Bullet rewriter</Badge>
            <Badge tone="accent">Cover letter</Badge>
            <Badge tone="accent">Summary builder</Badge>
          </div>
        </div>
        <div className="hero-panel">
          <ScoreRing score={analysis.ats_score} />
          <div className={`health-pill ${healthColor}`}>
            <ShieldCheck size={16} />
            <span>{healthColor === 'excellent' ? 'Strong fit' : healthColor === 'good' ? 'Good direction' : 'Needs tuning'}</span>
          </div>
          <div className="mini-grid">
            <div className="mini-card"><div className="mini-label">Matched</div><div className="mini-value">{analysis.matched_keywords?.length || 0}</div></div>
            <div className="mini-card"><div className="mini-label">Missing</div><div className="mini-value">{analysis.missing_keywords?.length || 0}</div></div>
            <div className="mini-card"><div className="mini-label">Words</div><div className="mini-value">{summaryStats.words}</div></div>
            <div className="mini-card"><div className="mini-label">Sections</div><div className="mini-value">{summaryStats.lines}</div></div>
          </div>
        </div>
      </header>

      <main className="workspace">
        <section className="editor-card">
          <div className="card-header">
            <SectionTitle icon={LayoutPanelLeft} title="Build and edit" subtitle="Edit the resume and target job description side by side." />
            <div className="preset-row">
              <button className="chip-btn" onClick={() => setPreset('developer')}>Developer</button>
              <button className="chip-btn" onClick={() => setPreset('designer')}>Designer</button>
              <button className="chip-btn" onClick={() => setPreset('analyst')}>Analyst</button>
            </div>
          </div>

          <div className="tabs">
            <button className={tab === 'resume' ? 'tab active' : 'tab'} onClick={() => setTab('resume')}><FileText size={16} /> Resume text</button>
            <button className={tab === 'jd' ? 'tab active' : 'tab'} onClick={() => setTab('jd')}><Target size={16} /> Job description</button>
          </div>

          <div className="editor-wrap">
            {tab === 'resume' ? (
              <textarea value={resumeText} onChange={(e) => setResumeText(e.target.value)} className="editor" placeholder="Paste your resume here..." />
            ) : (
              <textarea value={jdText} onChange={(e) => setJdText(e.target.value)} className="editor" placeholder="Paste the job description here..." />
            )}
          </div>

          <div className="action-row">
            <button className="primary-btn" onClick={runAnalysis} disabled={loading}><Zap size={18} />{loading ? 'Working...' : 'Run AI analysis'}</button>
            <button className="secondary-btn" onClick={improveBullets} disabled={loading}><Wand2 size={18} />Improve bullets</button>
            <button className="secondary-btn" onClick={buildSummary} disabled={loading}><BotMessageSquare size={18} />Generate summary</button>
            <button className="secondary-btn" onClick={buildCoverLetter} disabled={loading}><ArrowRight size={18} />Draft cover letter</button>
          </div>

          <div className="status-bar">
            <span>{notice}</span>
            {lastCopied ? <span className="copied">{lastCopied} copied</span> : null}
          </div>

          <div className="stats-strip">
            <div><small>Chars</small><strong>{summaryStats.chars}</strong></div>
            <div><small>Words</small><strong>{summaryStats.words}</strong></div>
            <div><small>Sections</small><strong>{summaryStats.lines}</strong></div>
            <div><small>API</small><strong>{API_BASE ? 'Custom' : 'Local'}</strong></div>
          </div>
        </section>

        <section className="insights-grid">
          <div className="panel">
            <SectionTitle icon={BadgeCheck} title="ATS alignment" subtitle="Matching keywords and likely resume improvements." />
            <div className="pill-wrap">{(analysis.matched_keywords || []).slice(0, 12).map((k) => <Badge key={k} tone="success">{k}</Badge>)}</div>
            <div className="divider" />
            <div className="pill-wrap">{(analysis.missing_keywords || []).slice(0, 12).map((k) => <Badge key={k} tone="warn">{k}</Badge>)}</div>
          </div>

          <div className="panel">
            <SectionTitle icon={AlertTriangle} title="Priority fixes" subtitle="What to improve first." />
            <ul className="bullets">{(analysis.action_items || []).map((item) => <li key={item}>{item}</li>)}</ul>
          </div>

          <div className="panel wide">
            <SectionTitle icon={Sparkles} title="AI summary" subtitle="A stronger version of your professional summary." />
            <p className="copy-block">{analysis.rewritten_summary}</p>
            <button className="copy-btn" onClick={() => copyText(analysis.rewritten_summary, 'Summary')}><Copy size={16} /> Copy summary</button>
          </div>

          <div className="panel wide">
            <SectionTitle icon={Bot} title="Bullet upgrades" subtitle="Sharper, more specific resume lines." />
            <div className="bullet-cards">
              {(analysis.bullets || []).map((bullet, index) => (
                <article key={index} className="bullet-card">
                  <div className="bullet-index">{index + 1}</div>
                  <p>{bullet}</p>
                  <button className="mini-copy" onClick={() => copyText(bullet, `Bullet ${index + 1}`)}><Copy size={14} /> Copy</button>
                </article>
              ))}
            </div>
          </div>

          <div className="panel wide">
            <SectionTitle icon={FileText} title="Cover letter draft" subtitle="Fast first draft aligned to the target role." />
            <p className="copy-block">{analysis.cover_letter}</p>
            <button className="copy-btn" onClick={() => copyText(analysis.cover_letter, 'Cover letter')}><Copy size={16} /> Copy cover letter</button>
          </div>

          <div className="panel">
            <SectionTitle icon={Target} title="Resume health" subtitle="A quick breakdown of your document quality." />
            <div className="health-list">
              {Object.entries(analysis.resume_health || {}).map(([key, value]) => (
                <div key={key} className="health-row"><span>{key}</span><strong>{value}%</strong></div>
              ))}
            </div>
            <div className="detail-note">Improve these by adding metrics, better verbs, and more keywords from the job post.</div>
          </div>

          <div className="panel">
            <SectionTitle icon={Download} title="Export-ready" subtitle="Designed for clean copy-paste and print workflows." />
            <div className="export-note">Use browser print or save the rewritten content into your ATS-friendly resume template.</div>
            <button className="secondary-btn full" onClick={() => window.print()}><Download size={18} />Print / save PDF</button>
          </div>
        </section>
      </main>
    </div>
  )
}

function buildFallbackAnalysis(resumeText, jdText) {
  const resumeTokens = new Set(splitKeywords(resumeText))
  const jdTokens = unique(splitKeywords(jdText))
  const meaningful = jdTokens.filter((token) => token.length > 3)
  const matched = meaningful.filter((token) => resumeTokens.has(token))
  const missing = unique(meaningful.filter((token) => !resumeTokens.has(token))).slice(0, 20)
  const score = Math.max(20, Math.min(96, Math.round(
    38 +
      matched.length * 4.5 +
      Math.min(16, (resumeText.match(/\b\d+\b/g) || []).length) * 2 +
      Math.min(10, resumeText.split('\n').length) +
      (resumeText.toLowerCase().includes('summary') ? 7 : 0) +
      (resumeText.toLowerCase().includes('experience') ? 7 : 0) -
      Math.max(0, missing.length - 8) * 1.2
  )))
  return {
    ...defaultAnalysis,
    ats_score: score,
    matched_keywords: matched.slice(0, 16),
    missing_keywords: missing,
    headline: matched.length > 0 ? `Good start: ${matched.length} target terms already overlap with the role.` : 'This resume needs stronger keyword alignment with the job description.',
    summary: matched.length > 0
      ? 'Your resume already shares language with the job post. Strengthen the top summary, add measurable outcomes, and mirror the most important target skills.'
      : 'The resume and job description have low overlap. Add target keywords, rewrite bullets with impact, and reposition the strongest evidence near the top.',
    section_feedback: [
      resumeText.toLowerCase().includes('summary') ? 'Summary section exists.' : 'Add a short summary at the top.',
      resumeText.toLowerCase().includes('experience') ? 'Experience section exists.' : 'Make sure experience is easy to scan.',
      matched.length > 0 ? 'Keyword overlap is present.' : 'Mirror terminology from the job post more closely.',
    ],
    rewritten_summary: buildFallbackSummary(resumeText, jdText),
    cover_letter: buildFallbackCover(resumeText, jdText),
    bullets: buildFallbackBullets(resumeText, jdText),
    action_items: buildFallbackActions(matched, missing),
    resume_health: {
      completeness: Math.max(48, Math.min(94, 58 + (resumeText.toLowerCase().includes('summary') ? 10 : 0) + (resumeText.toLowerCase().includes('experience') ? 8 : 0) + (resumeText.toLowerCase().includes('projects') ? 8 : 0))),
      clarity: Math.max(44, Math.min(95, 55 + (resumeText.split('\n').length > 8 ? 10 : 0) + (resumeText.includes('-') ? 8 : 0))),
      impact: Math.max(42, Math.min(90, 51 + Math.min(20, (resumeText.match(/\b\d+%?\b/g) || []).length * 4))),
      alignment: score,
    },
  }
}
function buildFallbackSummary(resumeText, jdText) {
  const lines = resumeText.split('\n').map((s) => s.trim()).filter(Boolean)
  const title = lines.find((line) => /developer|designer|engineer|analyst|manager|specialist|consultant/i.test(line)) || 'Professional'
  const jdWords = unique(splitKeywords(jdText)).filter((t) => t.length > 4).slice(0, 4)
  const emphasis = jdWords.length ? jdWords.join(', ') : 'relevant product and technical skills'
  return `${title} with hands-on experience across ${emphasis}. Strong at turning requirements into polished, user-friendly results, improving performance, and delivering clear impact through measurable outcomes.`
}
function buildFallbackBullets(resumeText, jdText) {
  const jdWords = unique(splitKeywords(jdText)).filter((t) => t.length > 4).slice(0, 6)
  const focus = jdWords.length ? jdWords.join(', ') : 'business goals and user needs'
  return [
    `Built and improved features aligned to ${focus}, helping the team ship cleaner and faster experiences.`,
    'Reduced friction in day-to-day workflows by simplifying complex tasks and improving usability across key screens.',
    'Collaborated with cross-functional teams to deliver better results, stronger quality, and more consistent outcomes.',
  ]
}
function buildFallbackActions(matched, missing) {
  return [
    matched.length ? `Keep ${matched.slice(0, 4).join(', ')} near the top of the resume.` : 'Add a role-specific headline and summary at the top.',
    missing.length ? `Add 4–6 missing terms such as ${missing.slice(0, 3).join(', ')}.` : 'Keep the skills section targeted and role-specific.',
    'Quantify 2–4 achievements with numbers, percentages, or time saved.',
  ]
}
function buildFallbackCover(resumeText, jdText) {
  const jdWords = unique(splitKeywords(jdText)).filter((t) => t.length > 4).slice(0, 5)
  const focus = jdWords.length ? jdWords.join(', ') : 'the role'
  const title = resumeText.split('\n').map((s) => s.trim()).find((line) => /developer|designer|engineer|analyst|manager|specialist|consultant/i.test(line)) || 'professional'
  return `Dear Hiring Team,

I am excited to apply for this opportunity because it aligns strongly with my background as a ${title}. My experience spans ${focus}, and I enjoy building thoughtful, high-quality work that supports both users and business goals.

Across projects and day-to-day delivery, I have focused on collaboration, clarity, and measurable results. I would welcome the chance to bring that same mindset to your team and contribute from day one.

Thank you for your time and consideration.
Sincerely,
[Your Name]`
}
