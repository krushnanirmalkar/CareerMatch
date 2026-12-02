import React, { useRef, useState } from 'react'
import { parseResume } from '../api.js'
import Callout from './Callout.jsx'

/** Resume drop zone: POSTs the file to /api/parse and hands the profile up. */
export default function DropZone({ onParsed }) {
  const inputRef = useRef(null)
  const [over, setOver] = useState(false)
  const [busy, setBusy] = useState(false)
  const [file, setFile] = useState(null)
  const [error, setError] = useState(null)

  const handle = async (picked) => {
    if (!picked) return
    setFile(picked)
    setError(null)
    setBusy(true)
    try {
      const data = await parseResume(picked)
      onParsed(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="field">
      <span className="field-label">Upload Resume (PDF / TXT)</span>
      <div
        className={`dropzone${over ? ' over' : ''}`}
        role="button"
        tabIndex={0}
        onClick={() => inputRef.current?.click()}
        onKeyDown={(e) => {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault()
            inputRef.current?.click()
          }
        }}
        onDragOver={(e) => {
          e.preventDefault()
          setOver(true)
        }}
        onDragLeave={() => setOver(false)}
        onDrop={(e) => {
          e.preventDefault()
          setOver(false)
          handle(e.dataTransfer.files?.[0])
        }}
      >
        <strong>{busy ? 'Reading resume…' : 'Drop your resume here'}</strong>
        <span>or click to browse • PDF or TXT</span>
      </div>
      <input
        ref={inputRef}
        type="file"
        accept=".pdf,.txt"
        aria-label="Upload Resume (PDF / TXT)"
        className="visually-hidden"
        onChange={(e) => handle(e.target.files?.[0])}
      />
      {file ? (
        <div className="file-chip">
          <span>{file.name}</span>
          <span className="picker-count">{busy ? 'parsing…' : 'parsed'}</span>
        </div>
      ) : null}
      {error ? <Callout kind="error" text={error} /> : null}
      <span className="field-help">
        Parses education, specialization, and technical competencies automatically.
      </span>
    </div>
  )
}
