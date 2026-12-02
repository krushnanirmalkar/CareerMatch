import React from 'react'

/** Renders the **bold** / blank-line markers used by the original message strings. */
export default function Md({ text, tag = 'p' }) {
  const paragraphs = String(text ?? '')
    .split('\n\n')
    .map((chunk) => chunk.trim())
    .filter(Boolean)

  const render = (chunk) =>
    chunk.split('**').map((part, i) =>
      i % 2 === 1 ? <strong key={i}>{part}</strong> : <React.Fragment key={i}>{part}</React.Fragment>
    )

  if (paragraphs.length <= 1) {
    const Tag = tag
    return <Tag>{render(paragraphs[0] ?? '')}</Tag>
  }

  return (
    <>
      {paragraphs.map((chunk, i) => (
        <p key={i}>{render(chunk)}</p>
      ))}
    </>
  )
}
