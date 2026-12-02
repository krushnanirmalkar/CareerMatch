import React, { useMemo, useState } from 'react'

/** Multiselect over the known skill list, with chips for what is chosen. */
export default function SkillPicker({ label, options = [], value = [], onChange, help, placeholder }) {
  const [query, setQuery] = useState('')

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase()
    return q ? options.filter((s) => s.toLowerCase().includes(q)) : options
  }, [options, query])

  const toggle = (skill) => {
    onChange(value.includes(skill) ? value.filter((s) => s !== skill) : [...value, skill])
  }

  return (
    <div className="field">
      <span className="field-label" id={`${label.replace(/\W+/g, ' ').trim()}-label`}>
        {label}
      </span>
      <div className="picker">
        <input
          className="text-input"
          placeholder={placeholder}
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          aria-label={`Filter skills for ${label}`}
        />
        <div className="chips">
          {value.length === 0 ? (
            <span className="picker-count">Nothing selected yet.</span>
          ) : (
            value.map((skill) => (
              <span className="chip ok" key={skill}>
                {skill}
                <button
                  type="button"
                  className="chip-x"
                  onClick={() => toggle(skill)}
                  aria-label={`Remove ${skill}`}
                >
                  ×
                </button>
              </span>
            ))
          )}
        </div>
        <div className="picker-list" role="group" aria-labelledby={`${label.replace(/\W+/g, ' ').trim()}-label`}>
          {filtered.length === 0 ? (
            <div className="combo-empty">No skill matches “{query}”.</div>
          ) : (
            filtered.map((skill) => (
              <label className="picker-row" key={skill}>
                <input type="checkbox" checked={value.includes(skill)} onChange={() => toggle(skill)} />
                <span>{skill}</span>
              </label>
            ))
          )}
        </div>
        <span className="picker-count">
          {value.length} of {options.length} selected
        </span>
      </div>
      {help ? <span className="field-help">{help}</span> : null}
    </div>
  )
}
