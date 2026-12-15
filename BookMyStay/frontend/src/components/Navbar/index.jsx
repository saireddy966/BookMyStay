import { useState } from 'react'
import { FiMoon, FiSun } from 'react-icons/fi'
import { Link, NavLink, useNavigate } from 'react-router-dom'
import { hasRole, useAuth } from '../../context/AuthContext'
import { adminUrl } from '../../utils/format'
import { Notice } from '../Loader'

export default function Navbar() {
  const { user, loading, logout } = useAuth()
  const navigate = useNavigate()
  const [error, setError] = useState('')
  const [mode, setMode] = useState(() => {
    const value = localStorage.getItem('theme') || 'light'
    document.documentElement.dataset.theme = value
    return value
  })

  function toggleTheme() {
    const next = mode === 'light' ? 'dark' : 'light'
    document.documentElement.dataset.theme = next
    localStorage.setItem('theme', next)
    setMode(next)
  }

  async function signOut() {
    setError('')
    try { await logout() }
    catch { setError('Sign-out could not be completed. Please try again.'); return }
    navigate('/')
  }

  return <header className="site-header">
    <div className="shell nav">
      <Link to="/" className="brand"><span className="brand-mark" aria-hidden="true">B</span>BookMyStay</Link>
      <nav aria-label="Main menu">
        <NavLink to="/rooms">Explore stays</NavLink>
        {!loading && hasRole(user, 'guest') && <><NavLink to="/cart">Cart</NavLink><NavLink to="/orders">My bookings</NavLink></>}
        {!loading && hasRole(user, 'host') && <NavLink to="/host">Host dashboard</NavLink>}
        {!loading && hasRole(user, 'admin') && <a href={adminUrl}>Admin</a>}
      </nav>
      <div className="nav-actions">
        <button type="button" className="icon-button" onClick={toggleTheme} aria-label={'Switch to ' + (mode === 'light' ? 'dark' : 'light') + ' mode'}>{mode === 'light' ? <FiMoon /> : <FiSun />}</button>
        {!loading && (user ? <><span className="session-identity">{user.username} <span>{user.user_type}</span></span><button type="button" className="button secondary small" onClick={signOut}>Sign out</button></> : <><Link to="/login">Sign in</Link><Link className="button small" to="/register">Create account</Link></>)}
      </div>
    </div>
    <Notice>{error}</Notice>
  </header>
}
