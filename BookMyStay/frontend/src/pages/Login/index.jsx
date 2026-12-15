import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import AuthLayout from '../../components/AuthLayout'
import { Notice } from '../../components/Loader'
import { hasRole, useAuth } from '../../context/AuthContext'
import { errorText } from '../../services/api'

export default function Login() {
  const { login } = useAuth()
  const location = useLocation()
  const navigate = useNavigate()
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(event) {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      const user = await login(Object.fromEntries(new FormData(event.currentTarget)))
      navigate(hasRole(user, 'host') ? '/host' : location.state?.from || '/', { replace: true })
    } catch (problem) { setError(errorText(problem)) }
    finally { setBusy(false) }
  }

  return <AuthLayout title="Sign in">
    <form className="form" onSubmit={submit}>
      <label>Username<input name="username" autoComplete="username" required /></label>
      <label>Password<input type="password" name="password" autoComplete="current-password" required /></label>
      <Link className="text-link forgot-link" to="/forgot-password">Forgot password?</Link>
      <Notice>{error}</Notice>
      <button className="button" disabled={busy}>{busy ? 'Signing in...' : 'Sign in'}</button>
    </form>
    <p className="auth-footer">New to BookMyStay? <Link className="text-link" to="/register">Create an account</Link></p>
  </AuthLayout>
}
