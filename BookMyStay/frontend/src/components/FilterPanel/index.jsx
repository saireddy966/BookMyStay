import { useEffect, useRef, useState } from 'react'
import { FiSliders, FiStar, FiX } from 'react-icons/fi'
import { Notice } from '../Loader'

export const stayTypes = {
  hotel: 'Hotels', resort: 'Resorts', guesthouse: 'Guesthouses', houseboat: 'Houseboats',
}
const ratings = ['', '3', '4', '4.5', '5']

export default function FilterPanel({ params, apply, clear, count, close }) {
  const dialog = useRef(null)
  const [error, setError] = useState('')
  const [rating, setRating] = useState(params.get('min_rating') || '')

  useEffect(() => {
    const element = dialog.current
    element.showModal()
    return () => { if (element.open) element.close() }
  }, [])

  return <dialog ref={dialog} className="filter-dialog" aria-labelledby="filter-title"
    onCancel={event => { event.preventDefault(); close() }}
    onClick={event => { if (event.target === event.currentTarget) close() }}>
    <form className="filter-panel" aria-label="Filter stays" onInput={() => setError('')} onSubmit={event => {
      event.preventDefault()
      const fields = Object.fromEntries(new FormData(event.currentTarget))
      if (fields.min_price !== '' && fields.max_price !== '' && Number(fields.min_price) > Number(fields.max_price)) {
        setError('Maximum price must be at least the minimum price.')
        return
      }
      apply({ ...fields, city: fields.city.trim(), min_rating: rating })
    }}>
      <div className="filter-heading">
        <h2 id="filter-title"><FiSliders aria-hidden="true" /> Filter stays</h2>
        <button type="button" className="icon-button" onClick={close} aria-label="Close filters"><FiX /></button>
      </div>
      <div className="filter-body">
        <label>City<input name="city" placeholder="Any city" maxLength="100" defaultValue={params.get('city') || ''} /></label>
        <fieldset>
          <legend>Nightly price</legend>
          <div className="price-inputs">
            <label>Min. price (INR)<input name="min_price" type="number" min="0" step="0.01" placeholder="No minimum" defaultValue={params.get('min_price') || ''} /></label>
            <label>Max. price (INR)<input name="max_price" type="number" min="0" step="0.01" placeholder="No maximum" defaultValue={params.get('max_price') || ''} /></label>
          </div>
        </fieldset>
        <fieldset>
          <legend>Minimum rating</legend>
          <div className="rating-options">
            {ratings.map(value => <button key={value} type="button" aria-pressed={rating === value} onClick={() => setRating(value)}>
              {value ? <><FiStar aria-hidden="true" /> {value}+</> : 'Any rating'}
            </button>)}
          </div>
        </fieldset>
        <Notice>{error}</Notice>
      </div>
      <div className="filter-actions">
        {count > 0 && <button type="button" className="text-button" onClick={clear}>Reset filters</button>}
        <button type="submit" className="button">Apply filters</button>
      </div>
    </form>
  </dialog>
}
