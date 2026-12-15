import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import AuthLayout from '../../components/AuthLayout'
import { Notice } from '../../components/Loader'
import api, { errorText } from '../../services/api'

export default function Register() {
  const navigate = useNavigate()
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(event) {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      await api.post('/api/users/register/', Object.fromEntries(new FormData(event.currentTarget)))
      navigate('/login')
    } catch (problem) { setError(errorText(problem)) }
    finally { setBusy(false) }
  }

  return <AuthLayout title="Create your account">
    <form className="form" onSubmit={submit}>
      <label>Username<input name="username" autoComplete="username" required /></label>
      <label>Email<input name="email" type="email" autoComplete="email" required /></label>
      <label>Password<input name="password" type="password" minLength="8" autoComplete="new-password" required /></label>
      <label>Account type<select name="user_type"><option value="guest">Guest</option><option value="host">Host</option></select></label>
      <Notice>{error}</Notice>
      <button className="button" disabled={busy}>{busy ? 'Creating account...' : 'Create account'}</button>
    </form>
    <p className="auth-footer">Already have an account? <Link className="text-link" to="/login">Sign in</Link></p>
  </AuthLayout>
}
