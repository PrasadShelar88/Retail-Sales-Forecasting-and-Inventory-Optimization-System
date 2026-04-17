const BASE_URL = 'http://127.0.0.1:8000'

async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  })
  if (!res.ok) {
    let detail = 'Request failed'
    try {
      const err = await res.json()
      detail = err.detail || JSON.stringify(err)
    } catch {
      detail = res.statusText
    }
    throw new Error(detail)
  }
  return res.json()
}

export const api = {
  health: () => request('/health'),
  generateData: (payload) => request('/generate-data', { method: 'POST', body: JSON.stringify(payload) }),
  train: () => request('/train', { method: 'POST' }),
  catalog: () => request('/catalog'),
  summary: () => request('/dashboard-summary'),
  forecast: (payload) => request('/forecast', { method: 'POST', body: JSON.stringify(payload) }),
  replenishment: (payload) => request('/replenishment', { method: 'POST', body: JSON.stringify(payload) }),
  history: (storeId, itemId) => request(`/history/${storeId}/${itemId}`),
  baseUrl: BASE_URL,
}
