import React from 'react'

export function Card({ title, hint, children, className = '' }) {
  return (
    <section className={`card ${className}`.trim()}>
      {title ? <h2 className="card-title">{title}</h2> : null}
      {hint ? <p className="card-hint">{hint}</p> : null}
      {children}
    </section>
  )
}

export function Empty({ children }) {
  return <div className="empty">{children}</div>
}

export function Skeleton({ minHeight = 140 }) {
  return <div className="skeleton" style={{ minHeight }} role="status" aria-label="Loading" />
}

export function RankCards({ items = [], suffix = '% Match', meta }) {
  return (
    <div className="rank-cards">
      {items.map((item) => (
        <article className="rank-card" key={item.label + item.role}>
          <span className="rank-tag">{item.label}</span>
          <span className="rank-name">{item.role}</span>
          <div className="bar-track">
            <div className="bar-fill" style={{ width: `${Math.max(2, Math.min(100, item.match))}%` }} />
          </div>
          <span className="rank-meta num">
            {item.match.toFixed(1)}
            {suffix}
            {meta ? ` • ${meta}` : ''}
          </span>
        </article>
      ))}
    </div>
  )
}

export function MetricTiles({ tiles = [] }) {
  return (
    <div className="tiles">
      {tiles.map((tile) => (
        <div className="card" key={tile.label}>
          <span className="tile-value num">{tile.value}</span>
          <span className="tile-label">{tile.label}</span>
          {tile.delta ? <span className="delta num">{tile.delta}</span> : null}
          {tile.note ? (
            <span className="field-help" title={tile.note}>
              {tile.note}
            </span>
          ) : null}
        </div>
      ))}
    </div>
  )
}

export function DataTable({ columns, rows, caption, numColumns = [] }) {
  return (
    <div className="table-wrap">
      <table>
        {caption ? <caption>{caption}</caption> : null}
        <thead>
          <tr>
            {columns.map((col) => (
              <th key={col} scope="col" className={numColumns.includes(col) ? 'num' : ''}>
                {col}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, i) => (
            <tr key={i}>
              {columns.map((col) => (
                <td key={col} className={numColumns.includes(col) ? 'num' : ''}>
                  {row[col] === null || row[col] === undefined ? '—' : String(row[col])}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
