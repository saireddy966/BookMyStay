import { Link } from 'react-router-dom'
import Loader, { Notice } from '../../components/Loader'
import useApi from '../../hooks/useApi'
import { money } from '../../utils/format'

const rangeDate = new Intl.DateTimeFormat('en-IN', { day: 'numeric', month: 'short', timeZone: 'UTC' })
const dayLabel = new Intl.DateTimeFormat('en-IN', { weekday: 'short', timeZone: 'UTC' })
const shortAmount = new Intl.NumberFormat('en-IN', {
  style: 'currency', currency: 'INR', notation: 'compact', maximumFractionDigits: 2,
})

export function HostLinks() {
  return <nav aria-label="Host menu" className="host-menu">
    <Link to="/host">Overview</Link><Link to="/host/rooms">Manage rooms</Link><Link to="/host/orders">Customer bookings</Link>
  </nav>
}

export default function HostDashboard() {
  const { data, loading, error } = useApi('/api/host/dashboard/', 5000)
  const maxSales = Math.max(1, ...(data?.daily_sales || []).map(entry => Number(entry.total)))
  return <section className="section">
    <HostLinks />
    <div className="section-heading"><h1>Host dashboard</h1><Link className="button" to="/host/rooms/new">Add a stay</Link></div>
    {loading ? <Loader /> : error ? <Notice>{error}</Notice> : data && <>
      <div className="panel host-request-summary line">
        <div>
          <h2>{data.is_main_host ? 'Main host booking inbox' : 'Booking requests'}</h2>
          <p>{data.counts.pending === 0 ? 'No requests awaiting confirmation.' :
            data.counts.pending + (data.counts.pending === 1 ? ' request is' : ' requests are') + ' awaiting confirmation.'}</p>
        </div>
        <Link className="button" to="/host/orders">Review booking requests</Link>
      </div>
      <div className="room-grid metrics">
        <div className="panel">
          <p>{data.is_main_host ? 'Active rooms across all properties' : 'Active rooms'}</p>
          <strong>{data.rooms}</strong>
          <small>Publicly listed rooms</small>
        </div>
        <div className="panel">
          <p>{data.is_main_host ? 'Booked stays across all properties' : 'Booked stays'}</p>
          <strong>{data.booked_stays}</strong>
          <small>Excludes cancelled stays</small>
        </div>
        <div className="panel">
          <p>{data.is_main_host ? 'Confirmed booking value across all properties' : 'Confirmed booking value from your listings'}</p>
          <strong>{money(data.sales)}</strong>
          <small>All time</small>
        </div>
      </div>
      <section className="panel summary" aria-labelledby="weekly-sales-heading">
        <div className="line weekly-sales-heading">
          <div>
            <h2 id="weekly-sales-heading">Sales in the last 7 days</h2>
            <p>{data.is_main_host ? 'All properties' : 'Your listings'} &middot; {rangeDate.format(new Date(data.daily_sales[0].date))} to {rangeDate.format(new Date(data.daily_sales.at(-1).date))}</p>
          </div>
          <strong>{money(data.weekly_sales)}</strong>
        </div>
        <p className="weekly-sales-note">Confirmed, completed, and delivered booking value by booking date.</p>
        <ul className="weekly-chart" aria-label="Daily booking value">
          {data.daily_sales.map(entry => <li key={entry.date} title={rangeDate.format(new Date(entry.date)) + ' ' + money(entry.total)}>
            <span aria-label={money(entry.total)}>{shortAmount.format(Number(entry.total))}</span>
            <div className="chart-track" aria-hidden="true"><span className="chart-bar" style={{ height: (Number(entry.total) / maxSales * 100) + '%' }} /></div>
            <time dateTime={entry.date} aria-label={rangeDate.format(new Date(entry.date))}>{dayLabel.format(new Date(entry.date))}<br />{rangeDate.format(new Date(entry.date))}</time>
          </li>)}
        </ul>
        {Number(data.weekly_sales) === 0 && <p className="weekly-sales-note weekly-sales-empty">No confirmed booking value in this date range.</p>}
      </section>
      <div className="panel line summary">{Object.entries(data.counts).map(([status, count]) => <span key={status} className="status">{status} <strong>{count}</strong></span>)}</div>
    </>}
  </section>
}
