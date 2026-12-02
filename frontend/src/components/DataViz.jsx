import React from 'react'

export function ScoreRing({ value, kind }) {
  const exact = Math.max(0, Math.min(100, Number(value) || 0))
  // the arc sweeps with an integer custom property; the number is drawn as text
  // so it always shows the real score, decimals included
  const pct = Math.round(exact)
  const tone = kind === 'success' ? 'ok' : kind === 'warning' ? 'warn' : 'bad'

  return (
    <div
      key={pct}
      className={`dial ${tone}`}
      role="img"
      aria-label={`Readiness score ${exact}%`}
      style={{ '--target': pct }}
    >
      <span className="dial-value">{Number.isInteger(exact) ? exact : exact.toFixed(1)}%</span>
      <span className="dial-cap">Readiness</span>
    </div>
  )
}

export function BreakdownBars({ breakdown }) {
  if (!breakdown) return null
  const w = breakdown.weights || { skills: 50, model: 25, degree: 25 }
  const rows = [
    { label: `Skill Alignment (${w.skills}%)`, value: breakdown.skill_overlap_pct },
    { label: `Model Class Probability (${w.model}%)`, value: breakdown.model_fit_pct },
    { label: `Degree Level (${w.degree}%)`, value: breakdown.degree_factor_pct }
  ]
  return (
    <div className="bars">
      {rows.map((row) => {
        const v = Math.max(0, Math.min(100, Number(row.value) || 0))
        const tone = v >= 75 ? '' : v >= 45 ? 'warn' : 'bad'
        return (
          <div className="bar-row" key={row.label}>
            <div className="bar-head">
              <span>{row.label}</span>
              <span className="num">{v}%</span>
            </div>
            <div className="bar-track">
              <div className={`bar-fill ${tone}`.trim()} style={{ width: `${v}%` }} />
            </div>
          </div>
        )
      })}
    </div>
  )
}

/** Benchmark coverage radar: one axis per benchmark skill, full = acquired, inner = gap. */
export function SkillRadar({ benchmark = [], matched = [] }) {
  const axes = benchmark.slice(0, 8)
  if (axes.length < 3) return null
  const have = new Set(matched)
  const size = 260
  const cx = size / 2
  const cy = size / 2
  const max = size / 2 - 46
  const angle = (i) => (Math.PI * 2 * i) / axes.length - Math.PI / 2
  const point = (i, radius) => [cx + Math.cos(angle(i)) * radius, cy + Math.sin(angle(i)) * radius]
  const ringPath = (radius) =>
    axes.map((_, i) => point(i, radius).join(',')).join(' ') + ' ' + point(0, radius).join(',')
  const shape = axes
    .map((skill, i) => point(i, have.has(skill) ? max : max * 0.18).join(','))
    .join(' ')

  return (
    <div className="radar-wrap">
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} role="img" aria-label="Benchmark skill coverage radar">
        {[0.34, 0.67, 1].map((f) => (
          <polygon
            key={f}
            points={ringPath(max * f)}
            fill="none"
            strokeWidth="1"
            style={{ stroke: 'var(--line-strong)' }}
          />
        ))}
        {axes.map((_, i) => {
          const [x, y] = point(i, max)
          return (
            <line
              key={i}
              x1={cx}
              y1={cy}
              x2={x}
              y2={y}
              strokeWidth="1"
              style={{ stroke: 'var(--line-strong)' }}
            />
          )
        })}
        <polygon points={shape} strokeWidth="2" style={{ fill: 'var(--tint-ok)', stroke: 'var(--accent)' }} />
        {axes.map((skill, i) => {
          const [x, y] = point(i, have.has(skill) ? max : max * 0.18)
          return (
            <circle
              key={skill}
              cx={x}
              cy={y}
              r="3.5"
              style={{ fill: have.has(skill) ? 'var(--accent)' : 'var(--bad)' }}
            />
          )
        })}
        {axes.map((skill, i) => {
          const [x, y] = point(i, max + 22)
          return (
            <text
              key={skill}
              x={x}
              y={y}
              textAnchor={x > cx + 4 ? 'start' : x < cx - 4 ? 'end' : 'middle'}
              fontSize="9"
              style={{ fill: 'var(--ink-muted)' }}
            >
              {skill.length > 14 ? skill.slice(0, 13) + '…' : skill}
            </text>
          )
        })}
      </svg>
      <div className="chips">
        <span className="chip ok">
          {matched.length}/{axes.length} benchmark skills covered
        </span>
      </div>
    </div>
  )
}
