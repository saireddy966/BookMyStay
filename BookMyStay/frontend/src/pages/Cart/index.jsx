import { useState } from 'react'
import { Link } from 'react-router-dom'
import Loader, { Notice } from '../../components/Loader'
import useApi from '../../hooks/useApi'
import api, { errorText } from '../../services/api'
import { money } from '../../utils/format'

export default function Cart() {
  const { data, loading, error, reload } = useApi('/api/cart/')
  const [problem, setProblem] = useState('')
  const [busy, setBusy] = useState(false)

  async function change(id, quantity) {
    setBusy(true)
    setProblem('')
    try {
      const path = '/api/cart/items/' + id + '/'
      if (quantity == null) await api.delete(path)
      else await api.patch(path, { quantity })
      reload()
    } catch (error) { setProblem(errorText(error)) }
    finally { setBusy(false) }
  }

  return <section className="section"><h1>Your cart</h1>
    <Notice>{error || problem}</Notice>
    {loading ? <Loader /> : data && !error && (data.items.length ? <>
      <div className="stack">{data.items.map(item => <article className="panel line" key={item.id}>
        <div><h2>{item.room.title}</h2><p>{item.room.hotel} ? {item.room.city}</p>{!item.room.active && <p>This room is no longer available.</p>}</div>
        <form className="inline-form" onSubmit={event => {
          event.preventDefault()
          change(item.id, Number(new FormData(event.currentTarget).get('quantity')))
        }}>
          <label>Nights<input key={item.quantity} type="number" min="1" max="30" name="quantity" defaultValue={item.quantity} required /></label>
          <button className="button secondary small" disabled={busy}>Update</button>
          <button type="button" className="button secondary small" disabled={busy} onClick={() => change(item.id)}>Remove</button>
        </form>
        <strong>{money(item.subtotal)}</strong>
      </article>)}</div>
      <div className="panel line summary"><strong>Total {money(data.total_price)}</strong><Link className="button" to="/checkout">Continue to checkout</Link></div>
    </> : <p>Your cart is empty. <Link className="text-link" to="/rooms">Explore stays</Link></p>)}
  </section>
}
