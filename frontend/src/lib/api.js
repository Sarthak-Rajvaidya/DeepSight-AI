import axios from 'axios'

export const api = axios.create({ baseURL: '/api', timeout: 30000 })

export const errorMessage = (error) => {
  const detail = error?.response?.data?.detail
  if (typeof detail === 'string') return detail
  if (error?.response?.status >= 500 || !error?.response) return 'Cannot reach the DeepSight backend.'
  return error.message
}

export const newSessionId = () =>
  globalThis.crypto?.randomUUID?.() ?? `s-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`

export function postImage(path, blob, fields = {}, timeout = 30000) {
  const form = new FormData()
  form.append('file', blob, blob.name || 'frame.jpg')
  Object.entries(fields).forEach(([key, value]) => form.append(key, value))
  return api.post(path, form, { timeout }).then((r) => r.data)
}
