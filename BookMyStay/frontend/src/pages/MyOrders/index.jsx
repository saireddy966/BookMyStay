import { useState } from 'react'
import { FiArrowLeft, FiArrowRight, FiCalendar, FiCreditCard, FiMapPin, FiBriefcase } from 'react-icons/fi'
import { Link, useParams } from 'react-router-dom'
import { roomPhoto } from '../../assets/photos'
import Loader, { Notice } from '../../components/Loader'
import useApi from '../../hooks/useApi'
import api, { errorText } from '../../services/api'
import { localToday, mealPlans, money } from '../../utils/format'

const dateFormat = new Intl.DateTimeFormat('en-IN', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' })
const formatDate = value => dateFormat.format(new Date(value))
const statusLabels = {
  pending: 'Awaiting confirmation', confirmed: 'Confirmed', completed: 'Completed',
  delivered: 'Delivered', cancelled: 'Cancelled', mixed: 'Mixed status',
}
const tabs = [['all', 'All bookings'], ['upcoming', 'Upcoming'], ['past', 'Past & cancelled']]

function BookingStatus({ value }) {
  return <span className={'guest-status guest-status-' + value}>{statusLabels[value] || value}</span>
}

function StayPhoto({ item }) {
  return <img src={item?.photo || roomPhoto} alt="" loading="lazy" onError={event => {
    if (!event.currentTarget.src.endsWith(roomPhoto)) event.currentTarget.src = roomPhoto
  }} />
}

function BookingCard({ order }) {
  const first = order.items[0]
  const extra = order.items.length - 1
  return <article className="guest-booking-card">
    <div className="guest-booking-photo"><StayPhoto item={first} /></div>
    <div className="guest-booking-body">
      <div className="line">
        <span className="booking-number">Booking #{order.booking_number}</span>
        <BookingStatus value={order.status} />
      </div>
      <h2>{first?.hotel || 'Stay booking'}</h2>
      {first && <>
        <p>{first.room_title}{extra > 0 && (' + ' + extra + (extra === 1 ? ' stay' : ' stays'))}</p>
        <p><FiCalendar aria-hidden="true" /> {formatDate(first.check_in)} to {formatDate(first.check_out)}</p>
      </>}
      <div className="line guest-booking-footer">
        <span>Total <strong>{money(order.total_price)}</strong></span>
        <Link className="button secondary small" to={'/orders/' + order.id}>
          View booking <FiArrowRight aria-hidden="true" />
        </Link>
      </div>
    </div>
  </article>
}

export default function MyOrders() {
  const { id } = useParams()
  const { data, loading, error, reload } = useApi(id ? '/api/orders/' + id + '/' : '/api/orders/', 4000)
  const [tab, setTab] = useState('all')
  const [problem, setProblem] = useState('')
  const [busy, setBusy] = useState(false)
  const today = localToday()

  async function cancel() {
    setBusy(true)
    setProblem('')
    try { await api.post('/api/orders/' + id + '/cancel/'); reload() }
    catch (error) { setProblem(errorText(error)) }
    finally { setBusy(false) }
  }

  const bookings = !id && Array.isArray(data) ? data : []
  const upcoming = bookings.filter(order => order.items.some(item =>
    item.check_out > today && ['pending', 'confirmed'].includes(item.status)))
  const past = bookings.filter(order => !upcoming.includes(order))
  const visible = tab === 'upcoming' ? upcoming : tab === 'past' ? past : bookings
  const order = id ? data : null

  return <section className="section guest-bookings">
    <header className="guest-bookings-header">
      {id && <Link className="text-link" to="/orders"><FiArrowLeft aria-hidden="true" /> My bookings</Link>}
      <h1>{id ? (order ? 'Booking #' + order.booking_number : 'Booking details') : 'My bookings'}</h1>
      {order && <div className="booking-detail-labels">
        <BookingStatus value={order.status} />
        <span>Reference <strong>{order.booking_reference}</strong></span>
      </div>}
    </header>
    <Notice>{error || problem}</Notice>
    {loading ? <Loader /> : error ? <button type="button" className="button secondary" onClick={reload}>Try again</button> :
      id && order ? <div className="guest-booking-detail">
        <div className="stack">
          {order.items.some(item => item.status === 'pending') && <p className="booking-note">
            Your request was sent. Pending stays are waiting for host confirmation.
          </p>}
          {order.items.map(item => <article className="guest-booking-card booking-stay" key={item.id}>
            <div className="guest-booking-photo"><StayPhoto item={item} /></div>
            <div className="guest-booking-body">
              <BookingStatus value={item.status} />
              <h2>{item.hotel}</h2>
              <p>{item.room_title}</p>
              <dl className="guest-receipt-grid">
                <div><dt>Check-in</dt><dd>{formatDate(item.check_in)}</dd></div>
                <div><dt>Check-out</dt><dd>{formatDate(item.check_out)}</dd></div>
                <div><dt>Nights</dt><dd>{item.quantity}</dd></div>
              </dl>
            </div>
          </article>)}
        </div>
        <aside className="panel guest-receipt">
          <h2>Booking summary</h2>
          <dl>
            <div><dt><FiCreditCard aria-hidden="true" /> Payment</dt><dd>{order.payment?.method_label || 'Pay at property'} <span className="status">({order.payment?.payment_status || 'unpaid'})</span></dd></div>
            <div><dt>Meal plan</dt><dd>{mealPlans[order.meal_plan]}</dd></div>
            <div><dt><FiMapPin aria-hidden="true" /> Billing address</dt><dd>{order.address}</dd></div>
            <div className="receipt-total"><dt>Total</dt><dd>{money(order.total_price)}</dd></div>
          </dl>
          {order.items.some(item => item.check_in > today && ['pending', 'confirmed'].includes(item.status)) &&
            <button type="button" className="button secondary" disabled={busy} onClick={cancel}>{busy ? 'Cancelling...' : 'Cancel eligible stays'}</button>}
        </aside>
      </div> : <>
        <div className="guest-booking-tabs" aria-label="Filter bookings">
          {tabs.map(([key, label]) => <button type="button" key={key} aria-pressed={tab === key} onClick={() => setTab(key)}>
            {label} <span>{(key === 'all' ? bookings : key === 'upcoming' ? upcoming : past).length}</span>
          </button>)}
        </div>
        {visible.length ? <div className="guest-booking-list">{visible.map(booking => <BookingCard key={booking.id} order={booking} />)}</div>
          : <div className="panel guest-booking-empty">
            <FiBriefcase aria-hidden="true" />
            <h2>{tab === 'all' ? 'No bookings yet' : tab === 'upcoming' ? 'No upcoming stays' : 'No past or cancelled stays'}</h2>
            {tab !== 'past' && <Link className="button" to="/rooms">Explore stays <FiArrowRight aria-hidden="true" /></Link>}
          </div>}
      </>}
  </section>
}
