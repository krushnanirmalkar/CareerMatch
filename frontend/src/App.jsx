import React, { useEffect, useState } from 'react'
import { getHealth, getMeta } from './api.js'
import Stepper from './components/Stepper.jsx'
import TargetRole from './panels/TargetRole.jsx'
import CareerDiscovery from './panels/CareerDiscovery.jsx'
import EscoExplorer from './panels/EscoExplorer.jsx'
import ModelStats from './panels/ModelStats.jsx'

const TABS = [
  {
    id: 'target',
    label: 'Target Role Analysis',
    caption: null,
    Panel: TargetRole
  },
  {
    id: 'discover',
    label: 'Career Discovery',
    caption:
      'Instance-based recommendation engine matching your attributes against verified student and professional trajectories.',
    Panel: CareerDiscovery
  },
  {
    id: 'esco',
    label: 'Industry Competencies (ESCO)',
    caption:
      'Standardized ontology from the European Commission indexing 3,000+ professions and verified skills.',
    Panel: EscoExplorer
  },
  {
    id: 'stats',
    label: 'Model Evaluation & Stats',
    caption:
      'Model performance comparison across 55 discrete career classes evaluated on an 80/20 stratified test set.',
    Panel: ModelStats
  }
]

export default function App() {
  const [tab, setTab] = useState('target')
  const [meta, setMeta] = useState(null)
  const [metaError, setMetaError] = useState(null)
  const [apiOk, setApiOk] = useState(null)
  const [parsed, setParsed] = useState({ education: '', specialization: '', interest: '', skills: [] })
  const [dark, setDark] = useState(() => {
    const saved = window.localStorage.getItem('drishti-theme')
    if (saved === 'dark' || saved === 'light') return saved === 'dark'
    return window.matchMedia?.('(prefers-color-scheme: dark)').matches ?? false
  })

  useEffect(() => {
    document.documentElement.dataset.theme = dark ? 'dark' : 'light'
    window.localStorage.setItem('drishti-theme', dark ? 'dark' : 'light')
  }, [dark])

  useEffect(() => {
    getHealth()
      .then((res) => setApiOk(res.status === 'ok'))
      .catch(() => setApiOk(false))
    getMeta()
      .then(setMeta)
      .catch((err) => setMetaError(err.message))
  }, [])

  const active = TABS.find((t) => t.id === tab) || TABS[0]
  const stepIndex = tab === 'discover' ? 0 : tab === 'target' ? 1 : null
  const doneSteps = parsed.skills.length ? [0] : []

  function goStep(i) {
    if (i === 0) {
      setTab('discover')
      return
    }
    setTab('target')
    if (i !== 2) return
    // the roadmap only exists once a profile has been evaluated
    window.setTimeout(() => {
      const plan = document.getElementById('upskilling')
      if (!plan) return
      plan.open = true
      const calm = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
      plan.scrollIntoView({ block: 'start', behavior: calm ? 'auto' : 'smooth' })
    }, 80)
  }

  return (
    <div className="shell">
      <nav className="rail" aria-label="Sections">
        <div className="brand">
          <div className="brand-name">
            <span aria-hidden="true">🧭</span> Drishti
          </div>
        </div>

        <div className="nav" role="tablist" aria-orientation="vertical">
          {TABS.map((item, i) => (
            <button
              key={item.id}
              role="tab"
              type="button"
              className="nav-item"
              aria-selected={item.id === tab}
              aria-current={item.id === tab ? 'page' : undefined}
              onClick={() => setTab(item.id)}
            >
              <span className="nav-index num">0{i + 1}</span>
              <span className="nav-label">{item.label}</span>
            </button>
          ))}
        </div>

        <div className="rail-foot">
          <span className="rail-row">
            <span className={`dot ${apiOk === null ? '' : apiOk ? 'ok' : 'bad'}`} />
            <span className="rail-text">
              {apiOk === null ? 'Checking engine…' : apiOk ? 'Engine online' : 'Engine offline'}
            </span>
          </span>
          <span className="rail-text">Flask API • 127.0.0.1:5000</span>
          <button
            type="button"
            role="switch"
            aria-checked={dark}
            className="theme-switch"
            onClick={() => setDark((d) => !d)}
          >
            <span className="theme-track" aria-hidden="true">
              <span className="theme-knob" />
            </span>
            Dark mode
          </button>
        </div>
      </nav>

      <main className="main">
        {stepIndex === null ? null : (
          <Stepper current={stepIndex} done={doneSteps} onStep={goStep} />
        )}

        <header className="page-head">
          <div>
            <h1 className="page-title">{active.label}</h1>
            {active.caption ? <p className="page-caption">{active.caption}</p> : null}
          </div>
        </header>

        {metaError ? (
          <div className="callout error" role="alert">
            <p>
              <strong>Engine not reachable.</strong> Start the API with{' '}
              <code>python api.py</code> and reload this page. ({metaError})
            </p>
          </div>
        ) : null}

        <active.Panel meta={meta} parsed={parsed} onParsed={setParsed} />

        <footer className="footer">
          Drishti • Institutional Career Intelligence Engine • Capstone Project
        </footer>
      </main>
    </div>
  )
}
