import { useState } from 'react'
import { FiChevronLeft, FiChevronRight, FiMapPin, FiStar, FiUsers } from 'react-icons/fi'
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom'
import { roomPhoto } from '../../assets/photos'
import Loader, { Notice } from '../../components/Loader'
import { useAuth } from '../../context/AuthContext'
import useApi from '../../hooks/useApi'
import api, { errorText } from '../../services/api'
import { money } from '../../utils/format'

function RoomGallery({ room }) {
  const [selected, setSelected] = useState(0)
  const photos = [...new Set([room.photo, ...(room.photos || []).map(photo => photo.image)].filter(Boolean))]
  if (!photos.length) photos.push(roomPhoto)
  const current = Math.min(selected, photos.length - 1)

  return <section className="room-gallery" aria-label="Room photos">
    <div className="gallery-cover">
      <img className="detail-image" src={photos[current]} alt={room.title + ', photo ' + (current + 1)} />
      {photos.length > 1 && <>
        <button type="button" className="icon-button gallery-prev" aria-label="Previous photo" onClick={() => setSelected((current - 1 + photos.length) % photos.length)}><FiChevronLeft /></button>
        <button type="button" className="icon-button gallery-next" aria-label="Next photo" onClick={() => setSelected((current + 1) % photos.length)}><FiChevronRight /></button>
        <span className="gallery-count" aria-live="polite">{current + 1} / {photos.length}</span>
      </>}
    </div>
    {photos.length > 1 && <div className="gallery-thumbnails">
      {photos.map((photo, index) => <button type="button" key={photo} aria-label={'Show photo ' + (index + 1)}
        aria-pressed={index === current} onClick={() => setSelected(index)}><img src={photo} alt="" loading="lazy" /></button>)}
    </div>}
  </section>
}

export default function RoomDetails() {
  const { id } = useParams()
  const { data: room, loading, error } = useApi('/api/rooms/' + id + '/')
  const { user, loading: authLoading } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [busy, setBusy] = useState(false)
  const [formError, setFormError] = useState('')

  async function add(event) {
    event.preventDefault()
    const quantity = Number(new FormData(event.currentTarget).get('quantity'))
    const bookNow = event.nativeEvent.submitter?.value !== 'cart'
    setFormError('')
    setBusy(true)
    try {
      await api.post('/api/cart/add/', { room: room.id, quantity })
      navigate(bookNow ? '/checkout' : '/cart')
    } catch (problem) { setFormError(errorText(problem)) }
    finally { setBusy(false) }
  }

  if (loading) return <Loader />
  if (error) return <Notice>{error}</Notice>
  return <section className="section">
    <Link className="text-link" to="/rooms">Back to stays</Link>
    <h1>{room.hotel}</h1>
    <div className="details-layout">
      <RoomGallery key={room.id} room={room} />
      <div className="panel">
        <div className="card-meta"><span><FiMapPin /> {room.city}</span><span><FiStar /> {room.rating}</span></div>
        <h2>{room.title}</h2>
        <p><FiUsers /> Up to {room.capacity} guests</p>
        <p className="description">{room.description}</p>
        <p><strong>{money(room.price)}</strong> / night</p>
        {!authLoading && !user && <Link className="button" to="/login" state={{ from: location.pathname }}>Sign in to book</Link>}
        {user?.user_type === 'guest' && <form className="form" onSubmit={add}>
          <label>Nights<input type="number" name="quantity" min="1" max="30" defaultValue="1" required /></label>
          <Notice>{formError}</Notice>
          <div className="inline-form">
            <button className="button" type="submit" value="book" disabled={busy}>{busy ? 'Working...' : 'Book stay'}</button>
            <button className="button secondary" type="submit" value="cart" disabled={busy}>Add to cart</button>
          </div>
        </form>}
      </div>
    </div>
  </section>
}
