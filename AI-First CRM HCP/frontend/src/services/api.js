const API_BASE = import.meta.env.VITE_API_URL || '/api'

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || `Request failed: ${res.status}`)
  }
  return res.json()
}

export const api = {
  getHcps: (q) => request(`/hcps${q ? `?q=${encodeURIComponent(q)}` : ''}`),
  createHcp: (data) => request('/hcps', { method: 'POST', body: JSON.stringify(data) }),
  createInteraction: (data) => request('/interactions', { method: 'POST', body: JSON.stringify(data) }),
  updateInteraction: (id, data) => request(`/interactions/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  chat: (message, history, interactionId) =>
    request('/chat', {
      method: 'POST',
      body: JSON.stringify({ message, history, interaction_id: interactionId }),
    }),
}
