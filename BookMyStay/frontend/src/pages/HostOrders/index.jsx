import { useState } from 'react'
import Loader, { Notice } from '../../components/Loader'
import useApi from '../../hooks/useApi'
import api, { errorText } from '../../services/api'
import { localToday, mealPlans, money } from '../../utils/format'
import { HostLinks } from '../HostDashboard'

function BookingRow({ item, busy, update }) {
  return <article className="panel">
    <div className="line booking-row-header">
      <div><small>{item.booking_reference}</small><h3>{item.room_title}</h3><p>{item.hotel}</p></div>
      <span className={'status booking-status status-' + item.status}>{item.status}</span>
    </div>
    <dl className="booking-meta">
      <div><dt>Guest</dt><dd>{item.customer}</dd></div>
      <div><dt>Stay dates</dt><dd>{item.check_in} to {item.check_out}</dd></div>
      <div><dt>Payment</dt><dd>{item.payment_method || 'Pay at property'}</dd></div>
      <div><dt>Total</dt><dd>{money(item.price * item.quantity)}</dd></div>
      <div><dt>Meal plan</dt><dd>{mealPlans[item.meal_plan]}</dd></div>
      {!item.is_owner && <div><dt>Listing host</dt><dd>{item.property_host}</dd></div>}
    </dl>
    <div className="inline-form">
      {item.status === 'pending' && <button className="button small" disabled={busy} onClick={() => update(item.id, 'confirmed')}>Confirm stay</button>}
      {item.is_owner && item.status === 'confirmed' && item.check_out <= localToday() && <button className="button small" disabled={busy} onClick={() => update(item.id, 'completed')}>Complete stay</button>}
      {item.is_owner && ['pending', 'confirmed'].includes(item.status) && <button className="button secondary small" disabled={busy} onClick={() => update(item.id, 'delivered')}>Mark delivered</button>}
      {item.is_owner && ['pending', 'confirmed'].includes(item.status) && <button className="button secondary small" disabled={busy} onClick={() => update(item.id, 'cancelled')}>Cancel stay</button>}
    </div>
  </article>
}

export default function HostOrders() {
  const { data, loading, error, reload } = useApi('/api/host/orders/', 5000)
  const [problem, setProblem] = useState('')
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)
  const [search, setSearch] = useState('')
  const allBookings = data || []
  const query = search.trim().toLowerCase()
  const matching = allBookings.filter(item =>
    [item.booking_reference, item.customer, item.hotel, item.room_title].some(value => value.toLowerCase().includes(query)))
  const requests = matching.filter(item => item.status === 'pending')
  const processed = matching.filter(item => item.status !== 'pending')
  const pendingCount = allBookings.filter(item => item.status === 'pending').length

  async function update(id, status) {
    setBusy(true)
    setProblem('')
    setMessage('')
    try {
      const { data: booking } = await api.patch('/api/host/orders/' + id + '/', { status })
      setMessage(booking.booking_reference + ' is now ' + booking.status + '.')
      reload()
    } catch (error) { setProblem(errorText(error)) }
    finally { setBusy(false) }
  }

  return <section className="section">
    <HostLinks /><h1>Customer bookings</h1>
    <Notice>{error || problem}</Notice>
    {message && <p role="status">{message}</p>}
    {loading ? <Loader /> : !error && <>
      <label className="booking-search">Find a booking
        <input type="search" value={search} onChange={event => setSearch(event.target.value)} placeholder="Booking reference, guest, or property" />
      </label>
      <section className="booking-queue">
        <h2>Pending requests <span className="status booking-status status-pending">{pendingCount}</span></h2>
        {requests.length ? <div className="stack">{requests.map(item => <BookingRow key={item.id} item={item} busy={busy} update={update} />)}</div> :
          <p>{query ? 'No pending requests match this search.' : 'No booking requests awaiting confirmation.'}</p>}
      </section>
      {processed.length > 0 && <section className="booking-queue">
        <h2>Other bookings</h2>
        <div className="stack">{processed.map(item => <BookingRow key={item.id} item={item} busy={busy} update={update} />)}</div>
      </section>}
    </>}
  </section>
}
