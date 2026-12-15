import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { hasRole, useAuth } from '../../context/AuthContext'
import Loader from '../Loader'

export default function ProtectedRoute({ role }) {
  const { user, loading } = useAuth()
  const location = useLocation()
  if (loading) return <Loader />
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname + location.search }} />
  if (!hasRole(user, role)) return <Navigate to={hasRole(user, 'host') ? '/host' : '/rooms'} replace />
  return <Outlet key={user.id} />
}
