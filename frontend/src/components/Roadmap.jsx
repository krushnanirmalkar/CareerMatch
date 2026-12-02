import React from 'react'
import Md from './Md.jsx'

/**
 * The kit's upskilling roadmap: one dot per phase on a saffron→teal rail.
 * `phases` is result.upskilling — [{ label, text }], shown exactly as the engine wrote it.
 */
export default function Roadmap({ phases = [] }) {
  if (!phases.length) return null

  return (
    <ol className="road">
      {phases.map((phase) => (
        <li className="stop" key={phase.label}>
          <div className="stop-label">{phase.label}</div>
          <div className="stop-text">
            <Md tag="span" text={phase.text} />
          </div>
        </li>
      ))}
    </ol>
  )
}
