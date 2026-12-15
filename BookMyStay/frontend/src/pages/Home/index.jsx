import { FiArrowRight, FiMapPin } from 'react-icons/fi'
import { Link, useNavigate } from 'react-router-dom'
import { heroPhoto } from '../../assets/photos'
import SearchBar from '../../components/SearchBar'
import SuitesStrip from '../../components/SuitesStrip'
import RoomCard from '../../components/RoomCard'
import Loader, { Notice } from '../../components/Loader'
import useApi from '../../hooks/useApi'

export default function Home() {
  const navigate = useNavigate()
  const { data, loading, error } = useApi('/api/rooms/?ordering=-rating')
  const rooms = data?.results || []
  const cities = [...new Set(rooms.map(room => room.city))].slice(0, 5)
  return <>
    <section className="hero">
      <div className="hero-content">
        <p className="eyebrow">Hotels and escapes across India</p>
        <h1>Find your next <em>great stay.</em></h1>
        <p>Discover memorable places to stay, from slow coastal mornings to weekends in the city.</p>
        <SearchBar onSearch={search => navigate('/rooms?' + new URLSearchParams({ search }))} />
      </div>
      <img className="hero-photo" src={heroPhoto} alt="Pool and terraces at a hotel" fetchPriority="high" />
    </section>
    {cities.length > 0 && <nav className="destination-links" aria-label="Browse by destination">
      {cities.map(city => <Link key={city} to={'/rooms?' + new URLSearchParams({ search: city })}><FiMapPin aria-hidden="true" /> {city}</Link>)}
    </nav>}
    <section className="section">
      <div className="section-heading"><h2>Top-rated stays</h2><Link className="text-link" to="/rooms">Explore all stays <FiArrowRight /></Link></div>
      {loading ? <Loader /> : error ? <Notice>{error}</Notice> : rooms.length ? <div className="room-grid">{rooms.slice(0, 3).map(room => <RoomCard key={room.id} room={room} />)}</div> : <p>No rooms are listed yet.</p>}
    </section>
    <SuitesStrip />
  </>
}
