const BASE = '/api'

async function request(path, options = {}) {
  const res = await fetch(BASE + path, options)
  let data = null
  try {
    data = await res.json()
  } catch (err) {
    data = { error: `Request failed (${res.status})` }
  }
  if (!res.ok) {
    throw new Error(data && data.error ? data.error : `Request failed (${res.status})`)
  }
  return data
}

function postJson(path, body) {
  return request(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body)
  })
}

export function getHealth() {
  return request('/health')
}

export function getMeta() {
  return request('/meta')
}

export function parseResume(file) {
  const form = new FormData()
  form.append('file', file, file.name)
  return request('/parse', { method: 'POST', body: form })
}

export function evaluate(profile, targetRole) {
  return postJson('/evaluate', { ...profile, target_role: targetRole })
}

export function discover(profile) {
  return postJson('/discover', profile)
}

export function searchEsco(query) {
  return request('/esco?q=' + encodeURIComponent(query))
}

export function getEsco(name) {
  return request('/esco/' + encodeURIComponent(name))
}

export function getMetrics() {
  return request('/metrics')
}
