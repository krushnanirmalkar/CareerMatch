import React from 'react'

const STEPS = [
  { title: 'Discover', detail: 'Find roles that fit you' },
  { title: 'Evaluate', detail: 'Check fit for your dream role' },
  { title: 'Upskill', detail: 'Follow your learning path' }
]

/**
 * The kit's three-stage strip. `current` is the active stage index,
 * `done` a list of finished stage indexes, `onStep(i)` handles a click.
 */
export default function Stepper({ current = 0, done = [], onStep }) {
  return (
    <div className="stepper" role="group" aria-label="Career journey">
      {STEPS.map((step, i) => {
        const isCurrent = i === current
        const isDone = !isCurrent && done.includes(i)
        return (
          <button
            key={step.title}
            type="button"
            className={`step${isDone ? ' done' : ''}`}
            aria-current={isCurrent ? 'step' : undefined}
            onClick={() => onStep?.(i)}
          >
            <span className="step-num num" aria-hidden="true">
              {isDone ? '✓' : i + 1}
            </span>
            <span className="step-text">
              <b>{step.title}</b>
              <span>{step.detail}</span>
            </span>
          </button>
        )
      })}
    </div>
  )
}
