import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import Loader, { Notice } from '../../components/Loader'
import useApi from '../../hooks/useApi'
import api, { errorText } from '../../services/api'
import { money } from '../../utils/format'
import { HostLinks } from '../HostDashboard'

function StayForm({ editing, onSaved, onCancel }) {
  const [problem, setProblem] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(event) {
    event.preventDefault()
    const payload = new FormData(event.currentTarget)
    payload.set('active', String(payload.has('active')))
    if (!payload.get('image').size) payload.delete('image')
    if (!payload.get('photo_uploads').size) payload.delete('photo_uploads')
    setBusy(true)
    setProblem('')
    try {
      const response = editing
        ? await api.patch('/api/rooms/' + editing.id + '/', payload)
        : await api.post('/api/rooms/', payload)
      onSaved(response.data)
    } catch (error) {
      setProblem(errorText(error))
    } finally {
      setBusy(false)
    }
  }

  return (
      <form className="panel form" onSubmit={submit}>
        {editing && <h2>Edit stay</h2>}
        <label>Stay title<input name="title" maxLength="120" defaultValue={editing?.title} required /></label>
        <label>Property name<input name="hotel" maxLength="120" defaultValue={editing?.hotel} required /></label>
        <label>Property type<select name="stay_type" defaultValue={editing?.stay_type || 'hotel'}>
          <option value="hotel">Hotel</option><option value="resort">Resort</option><option value="guesthouse">Guesthouse</option><option value="houseboat">Houseboat</option>
        </select></label>
        <label>City<input name="city" maxLength="100" defaultValue={editing?.city} required /></label>
        <label>Description<textarea name="description" rows="3" maxLength="3000" defaultValue={editing?.description} required /></label>
        <label>Nightly price (INR)<input name="price" type="number" min="0.01" max="9999999.99" step="0.01" defaultValue={editing?.price} required /></label>
        <label>Guest capacity<input name="capacity" type="number" min="1" max="32767" defaultValue={editing?.capacity || 2} required /></label>
        <label>Hotel rating<input name="rating" type="number" min="0" max="5" step="0.1" defaultValue={editing?.rating || 0} required /></label>
        <label>Cover photo (optional)<input name="image" type="file" accept="image/jpeg,image/png,image/webp" /></label>
        <fieldset className="host-gallery-fieldset">
          <legend>Gallery photos</legend>
          <p>Upload up to 8 photos in total, including the cover. JPEG, PNG, and WebP files can be up to 5 MB each.</p>
          <label>Add room photos<input name="photo_uploads" type="file" multiple accept="image/jpeg,image/png,image/webp" /></label>
          {!!editing?.photos?.length && <div className="host-photo-grid">
            {editing.photos.map((photo, index) => <label key={photo.id}>
              <img src={photo.image} alt={'Gallery photo ' + (index + 1)} />
              <span><input type="checkbox" name="remove_photos" value={photo.id} /> Remove photo {index + 1}</span>
            </label>)}
          </div>}
        </fieldset>
        <label>Photo URL<input name="image_url" type="url" maxLength="500" defaultValue={editing?.image_url} /></label>
        <label className="checkbox"><input type="checkbox" name="active" defaultChecked={editing?.active ?? true} /> Show in search results</label>
        <Notice>{problem}</Notice>
        <div className="inline-form"><button className="button" disabled={busy}>{busy ? 'Saving...' : editing ? 'Save changes' : 'Add stay'}</button>
        {editing && <button type="button" className="button secondary" disabled={busy} onClick={onCancel}>Cancel edit</button>}</div>
      </form>
  )
}

export function AddStay() {
  const navigate = useNavigate()

  return <section className="section">
    <HostLinks />
    <div className="narrow">
      <h1>Add a stay</h1>
      <StayForm onSaved={stay => navigate('/host/rooms', { replace: true, state: { stay } })} />
    </div>
  </section>
}

export default function ManageRooms() {
  const { data, loading, error, reload } = useApi('/api/host/rooms/')
  const [editing, setEditing] = useState(null)
  const [problem, setProblem] = useState('')
  const [busy, setBusy] = useState(false)
  const location = useLocation()
  const navigate = useNavigate()
  const added = location.state?.stay

  async function archive(room) {
    setProblem('')
    if (added) navigate('.', { replace: true, state: null })
    setBusy(true)
    try {
      await api.delete('/api/rooms/' + room.id + '/')
      if (editing?.id === room.id) setEditing(null)
      reload()
    } catch (error) { setProblem(errorText(error)) }
    finally { setBusy(false) }
  }

  return <section className="section">
    <HostLinks />
    <div className="section-heading"><h1>Manage rooms</h1><Link className="button" to="/host/rooms/new">Add a stay</Link></div>
    <Notice>{error || problem}</Notice>
    {added && <p role="status">
      {added.title} was {added.active ? 'published' : 'saved as unlisted'}.
      {added.active && <> <Link className="text-link" to={'/rooms/' + added.id}>View listing</Link></>}
    </p>}
    <div className={editing ? 'details-layout' : undefined}>
      <div className="stack">
        {loading ? <Loader /> : !error && (data?.length ? data.map(room => <article className="panel" key={room.id}>
          <div className="line"><h2>{room.title}</h2><span className="status">{room.active ? 'Listed' : 'Unlisted'}</span></div>
          <p>{room.hotel} ? {room.city} ? {money(room.price)} / night</p>
          <div className="inline-form">
            <button className="button secondary small" disabled={busy} onClick={() => setEditing(room)}>Edit</button>
            {room.active && <button className="button secondary small" disabled={busy} onClick={() => archive(room)}>Archive</button>}
          </div>
        </article>) : <p>You have no stays yet.</p>)}
      </div>
      {editing && <StayForm key={editing.id} editing={editing} onCancel={() => setEditing(null)} onSaved={() => {
        setEditing(null)
        reload()
      }} />}
    </div>
  </section>
}
