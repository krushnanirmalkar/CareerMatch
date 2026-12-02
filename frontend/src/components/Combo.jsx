import React, { useEffect, useMemo, useRef, useState } from 'react'

/** Searchable single-select listbox. options: array of strings. */
export default function Combo({ id, label, options = [], value, onChange, help }) {
  const [open, setOpen] = useState(false)
  const [query, setQuery] = useState('')
  const [active, setActive] = useState(0)
  const wrapRef = useRef(null)
  const searchRef = useRef(null)

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase()
    const list = q ? options.filter((o) => o.toLowerCase().includes(q)) : options
    return list.slice(0, 200)
  }, [options, query])

  useEffect(() => {
    if (!open) return
    const onDocDown = (e) => {
      if (wrapRef.current && !wrapRef.current.contains(e.target)) setOpen(false)
    }
    document.addEventListener('mousedown', onDocDown)
    return () => document.removeEventListener('mousedown', onDocDown)
  }, [open])

  useEffect(() => {
    if (open && searchRef.current) searchRef.current.focus()
    setActive(0)
  }, [open])

  const choose = (option) => {
    onChange(option)
    setQuery('')
    setOpen(false)
  }

  const onKeyDown = (e) => {
    if (e.key === 'ArrowDown') {
      e.preventDefault()
      setActive((i) => Math.min(i + 1, filtered.length - 1))
    } else if (e.key === 'ArrowUp') {
      e.preventDefault()
      setActive((i) => Math.max(i - 1, 0))
    } else if (e.key === 'Enter') {
      e.preventDefault()
      if (filtered[active]) choose(filtered[active])
    } else if (e.key === 'Escape') {
      setOpen(false)
    }
  }

  return (
    <div className="field" ref={wrapRef} style={{ position: 'relative' }}>
      <span className="field-label" id={`${id}-label`}>
        {label}
      </span>
      <button
        type="button"
        className="combo-trigger"
        aria-haspopup="listbox"
        aria-expanded={open}
        aria-labelledby={`${id}-label`}
        onClick={() => setOpen((o) => !o)}
      >
        {value || '—'}
      </button>
      {help ? <span className="field-help">{help}</span> : null}
      {open ? (
        <div className="combo-menu" role="listbox" aria-labelledby={`${id}-label`} onKeyDown={onKeyDown}>
          <input
            ref={searchRef}
            className="text-input"
            placeholder="Type to filter…"
            value={query}
            onChange={(e) => {
              setQuery(e.target.value)
              setActive(0)
            }}
            aria-label={`Filter ${label}`}
          />
          {filtered.length === 0 ? (
            <div className="combo-empty">No match found.</div>
          ) : (
            filtered.map((option, i) => (
              <button
                type="button"
                key={option}
                role="option"
                className={`combo-option${i === active ? ' active' : ''}`}
                aria-selected={option === value}
                onMouseEnter={() => setActive(i)}
                onClick={() => choose(option)}
              >
                {option}
              </button>
            ))
          )}
        </div>
      ) : null}
    </div>
  )
}
