import React from 'react'
import Md from './Md.jsx'

/** info / success / warning / error notice, same wording as the original app. */
export default function Callout({ kind = 'info', text, className = '' }) {
  if (!text) return null
  return (
    <div className={`callout ${kind} ${className}`.trim()} role={kind === 'error' ? 'alert' : 'status'}>
      <Md text={text} />
    </div>
  )
}
