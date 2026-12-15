import { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import AuthLayout from '../../components/AuthLayout'
import { announceSessionChange } from '../../context/AuthContext'
import { Notice } from '../../components/Loader'
import api, { errorText } from '../../services/api'

export function ForgotPassword() {
  const [sent, setSent] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  async function submit(event) {
    event.preventDefault()
    const email = new FormData(event.currentTarget).get('email')
    setError('')
    setBusy(true)
    try {
      await api.post('/api/users/password-reset/', { email })
      setSent(true)
    } catch (problem) {
      setError(errorText(problem))
    } finally {
      setBusy(false)
    }
  }

  return <AuthLayout title="Forgot your password?">
    {sent ? <p role="status">If an account matches that email, a reset link is on its way. The link expires in one hour.</p> :
      <form className="form" onSubmit={submit}>
        <p>Enter the email address you used to create your account.</p>
        <label>Email address<input name="email" type="email" autoComplete="email" maxLength="254" required /></label>
        <Notice>{error}</Notice>
        <button className="button" disabled={busy}>{busy ? 'Sending...' : 'Send reset link'}</button>
      </form>}
    <p className="auth-footer"><Link className="text-link" to="/login">Back to sign in</Link></p>
  </AuthLayout>
}

export function ResetPassword() {
  const { hash } = useLocation()
  const params = new URLSearchParams(hash.slice(1))
  const uid = params.get('uid')
  const token = params.get('token')
  const [done, setDone] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  async function submit(event) {
    event.preventDefault()
    const fields = new FormData(event.currentTarget)
    const password = fields.get('new_password')
    if (password !== fields.get('confirm_password')) {
      setError('The passwords do not match.')
      return
    }
    setError('')
    setBusy(true)
    try {
      await api.post('/api/users/password-reset/confirm/', { uid, token, new_password: password })
      window.dispatchEvent(new Event('bookmystay:logout'))
      announceSessionChange()
      setDone(true)
    } catch (problem) {
      setError(errorText(problem))
    } finally {
      setBusy(false)
    }
  }

  return <AuthLayout title={done ? 'Password updated' : 'Choose a new password'}>
    {done ? <><p role="status">Your new password is ready to use.</p><Link className="button" to="/login" replace>Sign in</Link></> :
      <>
        {uid && token ? <form className="form" onSubmit={submit}>
          <label>New password<input name="new_password" type="password" autoComplete="new-password" minLength="8" maxLength="128" required /></label>
          <label>Confirm password<input name="confirm_password" type="password" autoComplete="new-password" minLength="8" maxLength="128" required /></label>
          <Notice>{error}</Notice>
          <button className="button" disabled={busy}>{busy ? 'Updating...' : 'Update password'}</button>
        </form> : <Notice>This reset link is incomplete.</Notice>}
        <p className="auth-footer"><Link className="text-link" to="/forgot-password" replace>Request a new link</Link></p>
      </>}
  </AuthLayout>
}
