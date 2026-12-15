import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import Loader, { Notice } from '../../components/Loader'
import useApi from '../../hooks/useApi'
import api, { errorText } from '../../services/api'
import { localToday, money } from '../../utils/format'

export default function Checkout() {
  const { data, loading, error } = useApi('/api/cart/')
  const [problem, setProblem] = useState('')
  const [busy, setBusy] = useState(false)
  const navigate = useNavigate()

  async function submit(event) {
    event.preventDefault()
    setBusy(true)
    setProblem('')
    try {
      const { data: order } = await api.post('/api/orders/checkout/', Object.fromEntries(new FormData(event.currentTarget)))
      navigate('/orders/' + order.id, { replace: true })
    } catch (error) { setProblem(errorText(error)) }
    finally { setBusy(false) }
  }

  return <section className="section narrow"><Link className="text-link" to="/cart">Back to cart</Link><h1>Checkout</h1>
    <Notice>{error}</Notice>
    {loading ? <Loader /> : data && !error && (data.items.length ? <form className="panel form" onSubmit={submit}>
      <label>Check-in date<input type="date" name="check_in" min={localToday()} required /></label>
      <label>Billing address<textarea name="address" maxLength="500" rows="3" required /></label>
      <label>Meal plan<select name="meal_plan">
        <option value="room_only">Room only</option><option value="breakfast">Breakfast included</option><option value="half_board">Breakfast and dinner</option>
      </select></label>
      <fieldset className="checkout-payment">
        <legend>Payment at the property</legend>
        {[
          ['cash_at_property', 'Cash'], ['upi_at_property', 'UPI'], ['card_at_property', 'Credit or debit card'],
        ].map(([value, label], index) => <label key={value}>
          <input type="radio" name="payment_method" value={value} defaultChecked={index === 0} required />
          {label}
        </label>)}
        <p>Nothing is charged when you place the order.</p>
      </fieldset>
      <div className="checkout-lines">{data.items.map(item => <p key={item.id}>{item.room.title} ? {item.quantity} {item.quantity === 1 ? 'night' : 'nights'} <strong>{money(item.subtotal)}</strong></p>)}</div>
      <strong>Total {money(data.total_price)}</strong>
      <p className="booking-note">Placing the order sends a booking request to each room?s host. Your stay is confirmed after the host accepts it.</p>
      <Notice>{problem}</Notice>
      <button className="button" disabled={busy}>{busy ? 'Placing booking...' : 'Place order'}</button>
    </form> : <p>Add a room to your cart to check out.</p>)}
  </section>
}
