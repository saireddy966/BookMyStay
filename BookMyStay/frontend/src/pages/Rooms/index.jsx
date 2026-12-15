import { useEffect, useRef, useState } from 'react'
import { FiAnchor, FiChevronLeft, FiChevronRight, FiCompass, FiGrid, FiHome, FiSearch, FiSliders, FiSun, FiX } from 'react-icons/fi'
import { useSearchParams } from 'react-router-dom'
import SearchBar from '../../components/SearchBar'
import FilterPanel, { stayTypes } from '../../components/FilterPanel'
import RoomCard from '../../components/RoomCard'
import Loader, { Notice } from '../../components/Loader'
import useApi from '../../hooks/useApi'
import { money } from '../../utils/format'

const propertyIcons = { hotel: FiGrid, resort: FiSun, guesthouse: FiHome, houseboat: FiAnchor }
const propertyOptions = [['', 'All stays', FiCompass], ...Object.entries(stayTypes).map(([value, label]) =>
  [value, label, propertyIcons[value]])]
const filterLabels = {
  stay_type: value => stayTypes[value] || value,
  city: value => value,
  min_price: value => 'From ' + money(value),
  max_price: value => 'Up to ' + money(value),
  min_rating: value => value + '+ rating',
}
const filterKeys = Object.keys(filterLabels)
const pageSize = 5

export default function Rooms() {
  const [params, setParams] = useSearchParams()
  const [filtersOpen, setFiltersOpen] = useState(false)
  const heading = useRef(null)
  const filterToggle = useRef(null)
  const pendingPageFocus = useRef(false)
  const { data, loading, error, reload } = useApi('/api/rooms/?' + params.toString())
  const search = params.get('search') || ''
  const rooms = data?.results || []
  const page = Number(params.get('page') || 1)
  const pageCount = Math.ceil((data?.count || 0) / pageSize)
  const firstResult = (page - 1) * pageSize + 1
  const visiblePages = [...new Set([1, page - 1, page, page + 1, pageCount])]
    .filter(number => number >= 1 && number <= pageCount).sort((a, b) => a - b)
  const activeFilters = filterKeys.filter(key => params.get(key))

  useEffect(() => {
    if (pendingPageFocus.current && !loading) {
      pendingPageFocus.current = false
      heading.current?.focus({ preventScroll: true })
      heading.current?.scrollIntoView({ block: 'start' })
    }
  }, [loading])

  function apply(fields) {
    const next = new URLSearchParams(params)
    for (const [key, value] of Object.entries(fields)) {
      if (value) next.set(key, value)
      else next.delete(key)
    }
    if (next.toString() !== params.toString()) {
      if (!Object.hasOwn(fields, 'page')) next.delete('page')
      setParams(next)
    }
  }

  function changePage(number) {
    if (number === page) return
    pendingPageFocus.current = true
    apply({ page: number === 1 ? '' : number })
  }

  function closeFilters() {
    setFiltersOpen(false)
    requestAnimationFrame(() => filterToggle.current?.focus())
  }

  function resetFilters() {
    apply(Object.fromEntries(filterKeys.map(key => [key, ''])))
    if (filtersOpen) closeFilters()
  }

  return <section className="section browse">
    <div className="browse-header">
      <h1>Explore stays</h1>
      <SearchBar key={search} initial={search} onSearch={value => apply(value === search ? { search: value } : { search: value, city: '' })} />
    </div>

    <div className="browse-controls">
      <div className="property-picker" aria-label="Browse by property type">
        {propertyOptions.map(([value, label, Icon]) =>
          <button type="button" key={value} aria-pressed={(params.get('stay_type') || '') === value}
            onClick={() => apply({ stay_type: value })}><Icon aria-hidden="true" /> {label}</button>
        )}
      </div>
      <button ref={filterToggle} type="button" className="button secondary filter-toggle" aria-haspopup="dialog"
        onClick={() => setFiltersOpen(true)}>
        <FiSliders aria-hidden="true" /> Filters {activeFilters.length > 0 && <span>{activeFilters.length}</span>}
      </button>
      {filtersOpen && <FilterPanel params={params} apply={fields => { apply(fields); closeFilters() }}
        clear={resetFilters} close={closeFilters} count={activeFilters.length} />}
    </div>

    <div className="browse-results">
      <div className="results-toolbar">
        <div aria-live="polite">
          <h2 ref={heading} tabIndex={-1}>{search ? 'Results for ' + search : 'Available stays'}</h2>
          {!loading && !error && <span>{data?.count || 0} {data?.count === 1 ? 'stay' : 'stays'} found</span>}
        </div>
        <label className="browse-sort">Sort by <select value={params.get('ordering') || ''} onChange={event => apply({ ordering: event.target.value })}>
          <option value="">Recommended</option><option value="price">Price low to high</option><option value="-price">Price high to low</option><option value="-rating">Highest rated</option>
        </select></label>
      </div>
      {activeFilters.length > 0 && <div className="active-filters" aria-label="Applied filters">
        {activeFilters.map(key => {
          const label = filterLabels[key](params.get(key))
          return <button key={key} type="button" onClick={() => apply({ [key]: '' })} aria-label={'Remove filter: ' + label}>{label} <FiX aria-hidden="true" /></button>
        })}
        <button type="button" className="text-button" onClick={resetFilters}>Reset filters</button>
      </div>}
      {loading ? <Loader /> : error ? <div className="panel results-empty"><Notice>{error}</Notice>
        <div className="empty-actions">
          <button className="button secondary" onClick={reload}>Try again</button>
          {activeFilters.length > 0 && <button className="button secondary" onClick={resetFilters}>Reset filters</button>}
        </div>
      </div> : rooms.length
        ? <>
            <div className="room-grid results-grid">{rooms.map(room => <RoomCard key={room.id} room={room} />)}</div>
            {pageCount > 1 && <nav className="pagination" aria-label="Stay results pages">
              <p>Showing {firstResult} to {firstResult + rooms.length - 1} of {data.count} stays</p>
              <div className="page-controls">
                <button type="button" className="page-arrow" aria-label="Previous page" disabled={!data.previous} onClick={() => changePage(page - 1)}><FiChevronLeft /><span>Previous</span></button>
                {visiblePages.map((number, index) => <span className="page-step" key={number}>
                  {index > 0 && number - visiblePages[index - 1] > 1 && <span aria-hidden="true">...</span>}
                  <button type="button" aria-label={'Page ' + number} aria-current={page === number ? 'page' : undefined}
                    onClick={() => changePage(number)}>{number}</button>
                </span>)}
                <button type="button" className="page-arrow" aria-label="Next page" disabled={!data.next} onClick={() => changePage(page + 1)}><span>Next</span><FiChevronRight /></button>
              </div>
            </nav>}
          </>
        : <div className="panel results-empty">
          <FiSearch aria-hidden="true" />
          <h3>No stays found</h3>
          <p>Try a different destination or adjust your filters.</p>
          <button className="button secondary" onClick={() => setParams({})}>Show all stays</button>
        </div>}
    </div>
  </section>
}
