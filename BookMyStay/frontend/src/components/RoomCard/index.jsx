import { FiArrowUpRight, FiMapPin, FiStar } from 'react-icons/fi'
import { Link } from 'react-router-dom'
import { roomPhoto } from '../../assets/photos'
import { money } from '../../utils/format'

export default function RoomCard({ room }) {
  return <article className="room-card">
    <Link to={'/rooms/' + room.id} tabIndex={-1} aria-hidden="true">
      <img src={room.photo || roomPhoto} alt="" loading="lazy" onError={event => {
        if (!event.currentTarget.src.endsWith(roomPhoto)) event.currentTarget.src = roomPhoto
      }} />
    </Link>
    <div className="card-body">
      <div className="card-meta"><span><FiMapPin /> {room.city}</span><span><FiStar /> {Number(room.rating).toFixed(1)}</span></div>
      <h3><Link to={'/rooms/' + room.id}>{room.hotel}</Link></h3>
      <p>{room.title}</p>
      <div className="card-price"><span><strong>{money(room.price)}</strong> / night</span><Link className="stay-card-link" to={'/rooms/' + room.id} aria-label={'View stay: ' + room.title}>View stay <FiArrowUpRight aria-hidden="true" /></Link></div>
    </div>
  </article>
}
