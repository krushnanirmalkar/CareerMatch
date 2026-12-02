import React, { useEffect, useState } from 'react'
import { getMeta } from './api.js'
import TargetRole from './panels/TargetRole.jsx'
import CareerDiscovery from './panels/CareerDiscovery.jsx'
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
  const [parsed, setParsed] = useState({ education: '', specialization: '', interest: '', skills: [] })

  useEffect(() => {
    getMeta()
      .then(setMeta)
      .catch((err) => setMetaError(err.message))
  }, [])

  const active = TABS.find((t) => t.id === tab) || TABS[0]

  return (
    <div className="shell">
      <nav className="rail" aria-label="Sections">
        <div className="brand">
          <div className="brand-name">Drishti</div>
          <p className="brand-sub">Career Intelligence &amp; Readiness</p>
        </div>

        <div className="nav" role="tablist" aria-orientation="vertical">
          {TABS.map((item) => (
            <button
              key={item.id}
              role="tab"
              type="button"
              className="nav-item"
              aria-selected={item.id === tab}
              aria-current={item.id === tab ? 'page' : undefined}
              onClick={() => setTab(item.id)}
            >
              <span className="nav-label">{item.label}</span>
            </button>
          ))}
        </div>

      </nav>

      <main className="main">
        <header className="page-head">
          <div>
            <h1 className="page-title">{active.label}</h1>
            {active.caption ? <p className="page-caption">{active.caption}</p> : null}
          </div>
        </header>

        {metaError ? (
          <div className="callout error" role="alert">
            <p>
              <strong>Engine not reachable.</strong> Reload this page — the
              analysis service may still be starting up. Running locally, start
              it with <code>python api.py</code> and reload. ({metaError})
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
