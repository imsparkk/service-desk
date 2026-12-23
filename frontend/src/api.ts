import type { Attachment, AuditLog, Category, HistoryItem, Ticket, TicketResponse, Tokens, User } from './types'

const API_BASE = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '') + '/api/v1'
let accessToken = localStorage.getItem('sd_access_token') || ''
let refreshToken = localStorage.getItem('sd_refresh_token') || ''
let refreshing: Promise<boolean> | null = null

export function saveTokens(tokens: Tokens) {
  accessToken = tokens.access_token
  refreshToken = tokens.refresh_token
  localStorage.setItem('sd_access_token', accessToken)
  localStorage.setItem('sd_refresh_token', refreshToken)
}
export function clearTokens() {
  accessToken = ''; refreshToken = ''
  localStorage.removeItem('sd_access_token'); localStorage.removeItem('sd_refresh_token')
}
export function hasSession() { return Boolean(accessToken) }

async function refreshSession(): Promise<boolean> {
  if (!refreshToken) return false
  if (!refreshing) {
    refreshing = fetch(`${API_BASE}/auth/refresh`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ refresh_token: refreshToken }),
    }).then(async r => {
      if (!r.ok) return false
      saveTokens(await r.json() as Tokens); return true
    }).catch(() => false).finally(() => { refreshing = null })
  }
  return refreshing
}

async function request<T>(path: string, init: RequestInit = {}, retry = true): Promise<T> {
  const headers = new Headers(init.headers)
  if (accessToken) headers.set('Authorization', `Bearer ${accessToken}`)
  if (!(init.body instanceof FormData) && init.body !== undefined) headers.set('Content-Type', 'application/json')
  let response = await fetch(`${API_BASE}${path}`, { ...init, headers })
  if (response.status === 401 && retry && refreshToken && !path.startsWith('/auth/')) {
    if (await refreshSession()) return request<T>(path, init, false)
    clearTokens()
  }
  if (!response.ok) {
    let message = `Ошибка запроса (${response.status})`
    try { const body = await response.json(); message = body.detail || body.message || message } catch { /* empty */ }
    throw new Error(message)
  }
  if (response.status === 204) return undefined as T
  const contentType = response.headers.get('content-type') || ''
  if (contentType.includes('application/json')) return await response.json() as T
  return await response.blob() as T
}
const json = (method: string, body?: unknown): RequestInit => ({ method, ...(body === undefined ? {} : { body: JSON.stringify(body) }) })

export const api = {
  login: (email: string, password: string) => request<Tokens>('/auth/login', json('POST', { email, password })),
  register: (email: string, password: string) => request<User>('/users/', json('POST', { email, password })),
  logout: async () => { try { if (refreshToken) await request('/auth/logout', json('POST', { refresh_token: refreshToken }), false) } finally { clearTokens() } },
  me: () => request<User>('/users/me'),
  users: () => request<User[]>('/users/'),
  updateRole: (id: string, role: string) => request<User>(`/users/${id}/role`, json('PATCH', { role })),
  updateEmail: (email: string) => request<User>('/users/me/email', json('PATCH', { email })),
  updatePassword: (current_password: string, new_password: string) => request<void>('/users/me/password', json('PATCH', { current_password, new_password })),
  categories: () => request<Category[]>('/categories/'),
  createCategory: (name: string) => request<Category>('/categories/', json('POST', { name })),
  updateCategory: (id: string, name: string) => request<Category>(`/categories/${id}`, json('PATCH', { name })),
  deleteCategory: (id: string) => request<void>(`/categories/${id}`, json('DELETE')),
  tickets: () => request<Ticket[]>('/tickets/'),
  ticket: (id: string) => request<Ticket>(`/tickets/${id}`),
  createTicket: (payload: { topic: string; description: string; category_uuid: string }) => request<Ticket>('/tickets/', json('POST', payload)),
  updateTicket: (id: string, payload: { topic?: string; description?: string }) => request<Ticket>(`/tickets/${id}`, json('PATCH', payload)),
  assignTicket: (id: string, performer_uuid: string) => request<Ticket>(`/tickets/${id}/assign`, json('PATCH', { performer_uuid })),
  updateStatus: (id: string, status: string) => request<Ticket>(`/tickets/${id}/status`, json('PATCH', { status })),
  updatePriority: (id: string, priority: string) => request<Ticket>(`/tickets/${id}/priority`, json('PATCH', { priority })),
  deleteTicket: (id: string) => request<void>(`/tickets/${id}`, json('DELETE')),
  response: (id: string) => request<TicketResponse>(`/tickets/${id}/response`),
  createResponse: (id: string, response_text: string) => request<TicketResponse>(`/tickets/${id}/response`, json('POST', { response_text })),
  history: (id: string) => request<HistoryItem[]>(`/tickets/${id}/history`),
  attachments: (id: string) => request<Attachment[]>(`/attachments/tickets/${id}`),
  upload: (id: string, file: File) => { const form = new FormData(); form.append('file', file); return request<Attachment>(`/attachments/tickets/${id}`, { method: 'POST', body: form }) },
  download: (id: string) => request<Blob>(`/attachments/${id}`),
  deleteAttachment: (id: string) => request<void>(`/attachments/${id}`, json('DELETE')),
  audit: () => request<AuditLog[]>('/audit-logs/'),
}
