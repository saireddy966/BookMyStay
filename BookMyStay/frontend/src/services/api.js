import axios from 'axios'

export const apiBase = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '')
const session = axios.create({
  baseURL: apiBase, withCredentials: true, headers: { 'X-BookMyStay-Session': '1' },
})
const api = axios.create({ baseURL: apiBase, withCredentials: true })
let refreshRequest

const publicAuth = ['/api/users/login/', '/api/users/register/', '/api/users/password-reset/']

api.interceptors.request.use(config => {
  if (config.url === '/api/users/login/' || config.url === '/api/users/logout/' || config.method !== 'get') {
    config.headers.set('X-BookMyStay-Session', '1')
  }
  return config
})

api.interceptors.response.use(response => response, async error => {
  const config = error.config
  if (error.response?.status !== 401 || !config || config.retried ||
      (config.method === 'get' && config.url.startsWith('/api/rooms/')) ||
      publicAuth.some(path => config.url.startsWith(path)) ||
      config.url === '/api/users/logout/') throw error

  config.retried = true
  if (!refreshRequest) {
    refreshRequest = session.post('/api/users/refresh/').catch(refreshError => {
      if ([400, 401, 403].includes(refreshError.response?.status)) {
        window.dispatchEvent(new Event('bookmystay:logout'))
      }
      throw refreshError
    }).finally(() => { refreshRequest = undefined })
  }
  try {
    await refreshRequest
  } catch {
    throw error
  }
  return api(config)
})

export async function beginSession(credentials) {
  if (refreshRequest) await refreshRequest.catch(() => {})
  const { data } = await api.post('/api/users/login/', credentials)
  return data.user
}

export async function endSession() {
  if (refreshRequest) await refreshRequest.catch(() => {})
  await session.post('/api/users/logout/')
}

export function errorText(error) {
  const data = error.response?.data
  if (typeof data === 'string' || !data) return 'Could not connect. Please try again.'
  return Object.entries(data).map(([field, value]) => {
    const message = Array.isArray(value) ? value.join(' ') : String(value)
    return ['detail', 'non_field_errors'].includes(field) ? message : field.replaceAll('_', ' ') + ': ' + message
  }).join(' ')
}

export default api
