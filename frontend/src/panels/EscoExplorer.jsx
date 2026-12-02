import React, { useEffect, useState } from 'react'
import { searchEsco, getEsco } from '../api.js'
import Callout from '../components/Callout.jsx'
import { Card, Skeleton } from '../components/Ui.jsx'

export default function EscoExplorer() {
  const [query, setQuery] = useState('data')
  const [list, setList] = useState(null)
  const [selected, setSelected] = useState(null)
  const [detail, setDetail] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    let alive = true
    setBusy(true)
    setError(null)
    searchEsco(query)
      .then((data) => {
        if (!alive) return
        setList(data)
        setSelected(data.selected)
      })
      .catch((err) => alive && setError(err.message))
      .finally(() => alive && setBusy(false))
    return () => {
      alive = false
    }
  }, [query])

  useEffect(() => {
    if (!selected) {
      setDetail(null)
      return
    }
    let alive = true
    getEsco(selected)
      .then((data) => alive && setDetail(data))
      .catch((err) => alive && setError(err.message))
    return () => {
      alive = false
    }
  }, [selected])

  if (list && !list.indexed) {
    return <Callout kind="info" text="ESCO matrix is being indexed." />
  }

  return (
    <>
      <Card title="European Skills, Competences and Occupations (ESCO)" hint="Standardized ontology from the European Commission indexing 3,000+ professions and verified skills.">
        <div className="field">
          <label className="field-label" htmlFor="esco-q">
            Filter Occupations (e.g. 'software', 'analyst', 'manager'):
          </label>
          <input
            id="esco-q"
            className="text-input"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Type to filter the taxonomy…"
          />
          {list ? (
            <span className="field-help">
              {list.matches} of {list.total.toLocaleString()} indexed occupations match “{query}”.
            </span>
          ) : null}
        </div>
      </Card>

      {error ? <Callout kind="error" text={`ESCO lookup failed: ${error}`} /> : null}

      {busy && !list ? <Skeleton minHeight={160} /> : null}

      {list && list.matches === 0 ? <Callout kind="info" text="No matching occupations found." /> : null}

      {list && list.options.length ? (
        <div className="cols-esco">
          <Card title="Select Occupation">
            <ul className="esco-list">
              {list.options.map((name) => (
                <li key={name}>
                  <button
                    type="button"
                    className="esco-item"
                    aria-current={name === selected}
                    onClick={() => setSelected(name)}
                  >
                    {name}
                  </button>
                </li>
              ))}
            </ul>
          </Card>

          <Card title={selected || 'Occupation detail'}>
            {!detail ? (
              <Skeleton minHeight={140} />
            ) : (
              <>
                <p>
                  <strong>Description:</strong> {detail.description}
                </p>
                <div className="grid-2">
                  <div>
                    <p className="card-hint">Essential Skills (Mandatory)</p>
                    <div className="chips">
                      {detail.essential_skills.map((sk) => (
                        <span className="chip ok" key={sk}>
                          {sk}
                        </span>
                      ))}
                    </div>
                  </div>
                  <div>
                    <p className="card-hint">Optional Competencies (Bonus)</p>
                    <div className="chips">
                      {detail.optional_skills.length ? (
                        detail.optional_skills.map((sk) => (
                          <span className="chip muted" key={sk}>
                            {sk}
                          </span>
                        ))
                      ) : (
                        <span className="chip muted">None listed.</span>
                      )}
                    </div>
                  </div>
                </div>
              </>
            )}
          </Card>
        </div>
      ) : null}
    </>
  )
}
