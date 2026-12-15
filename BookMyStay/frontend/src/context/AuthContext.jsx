import { createContext, useContext, useEffect, useRef, useState } from 'react'
import api, { beginSession, endSession } from '../services/api'

const AuthContext = createContext(null)
const sessionEventKey = 'bookmystay:session-changed'

export function announceSessionChange() {
  localStorage.setItem(sessionEventKey, crypto.randomUUID())
}

export function hasRole(user, role) {
  return user?.user_type === role && (role === 'admin' || !user.is_staff)
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const request = useRef(null)

  useEffect(() => {
    function clearProfile() {
      request.current?.abort()
      setUser(null)
      setLoading(false)
    }

    function readProfile() {
      request.current?.abort()
      const controller = new AbortController()
      request.current = controller
      setUser(null)
      setLoading(true)
      api.get('/api/users/me/', { signal: controller.signal })
        .then(({ data }) => { if (!controller.signal.aborted) setUser(data) })
        .catch(() => {})
        .finally(() => { if (!controller.signal.aborted) setLoading(false) })
    }

    function onStorage(event) {
      if (event.key === sessionEventKey) readProfile()
    }

    function onPageShow(event) {
      if (event.persisted) readProfile()
    }

    window.addEventListener('bookmystay:logout', clearProfile)
    window.addEventListener('storage', onStorage)
    window.addEventListener('pageshow', onPageShow)
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    readProfile()
    return () => {
      request.current?.abort()
      window.removeEventListener('bookmystay:logout', clearProfile)
      window.removeEventListener('storage', onStorage)
      window.removeEventListener('pageshow', onPageShow)
    }
  }, [])

  async function login(credentials) {
    const profile = await beginSession(credentials)
    request.current?.abort()
    setUser(profile)
    setLoading(false)
    announceSessionChange()
    return profile
  }

  async function logout() {
    await endSession()
    request.current?.abort()
    setUser(null)
    setLoading(false)
    announceSessionChange()
  }

  return <AuthContext.Provider value={{ user, loading, login, logout }}>{children}</AuthContext.Provider>
}

export const useAuth = () => useContext(AuthContext)
