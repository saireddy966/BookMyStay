import { Link } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import useApi from '../../hooks/useApi'
import Loader, { Notice } from '../Loader'
import RoomCard from '../RoomCard'

export default function SuitesStrip() {
  const { user } = useAuth()
  return <SuitesContent key={user?.id || 'guest'} user={user} />
}

function SuitesContent({ user }) {
  const { data, loading, error } = useApi('/api/rooms/suites/')
  return <section className="section suites-section">
    <div className="section-heading"><h2>Suites worth a longer stay</h2></div>
    {!user ? <div className="panel line suites-banner">
      <p>Sign in to explore our suites.</p><Link className="button" to="/login">Sign in</Link>
    </div> : loading ? <Loader /> : error ? <Notice>{error}</Notice> :
      data?.length ? <div className="room-grid">{data.slice(0, 3).map(room => <RoomCard key={room.id} room={room} />)}</div>
        : <p>There are no listed suites right now.</p>}
  </section>
}
