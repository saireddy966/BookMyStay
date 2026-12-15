import { useEffect, useId, useRef, useState } from 'react'
import { FiArrowUpLeft, FiHome, FiMapPin, FiSearch, FiX } from 'react-icons/fi'
import api from '../../services/api'

export default function SearchBar({ initial = '', onSearch }) {
  const [value, setValue] = useState(initial)
  const [open, setOpen] = useState(false)
  const [active, setActive] = useState(-1)
  const [result, setResult] = useState(null)
  const input = useRef(null)
  const listId = useId()
  const query = value.trim().replace(/\s+/g, ' ')
  const expanded = open && query.length >= 2
  const current = result?.query === query ? result : null
  const options = current?.options || []

  useEffect(() => {
    if (!expanded) return
    const controller = new AbortController()
    const timer = window.setTimeout(async () => {
      try {
        const { data } = await api.get('/api/rooms/suggestions/', {
          params: { q: query }, signal: controller.signal,
        })
        if (!controller.signal.aborted) setResult({ query, options: data })
      } catch {
        if (!controller.signal.aborted) setResult({ query, options: [], failed: true })
      }
    }, 220)
    return () => {
      window.clearTimeout(timer)
      controller.abort()
    }
  }, [expanded, query])

  useEffect(() => {
    if (expanded && active >= 0) {
      document.getElementById(listId + '-' + active)?.scrollIntoView({ block: 'nearest' })
    }
  }, [active, expanded, listId])

  function close() {
    setOpen(false)
    setActive(-1)
  }

  function search(text) {
    close()
    setValue(text)
    onSearch(text)
  }

  function handleKey(event) {
    if (event.key === 'Escape' && expanded) {
      event.preventDefault()
      close()
    } else if (['ArrowDown', 'ArrowUp'].includes(event.key) && query.length >= 2) {
      event.preventDefault()
      setOpen(true)
      if (!options.length) return
      const step = event.key === 'ArrowDown' ? 1 : -1
      setActive(index => index < 0 ? (step === 1 ? 0 : options.length - 1) : (index + step + options.length) % options.length)
    }
  }

  return <form className="search-bar" role="search" onSubmit={event => {
    event.preventDefault()
    search(expanded && options[active] ? options[active].label : query)
  }}>
    <div className="search-field">
      <FiMapPin className="search-pin" aria-hidden="true" />
      <label>Destination or property
        <input ref={input} name="search" role="combobox" aria-autocomplete="list" aria-expanded={expanded}
          aria-controls={expanded ? listId : undefined}
          aria-activedescendant={expanded && options[active] ? listId + '-' + active : undefined}
          autoComplete="off" maxLength="120" value={value} placeholder="Try Kochi or Munnar"
          onFocus={() => setOpen(true)} onBlur={close} onKeyDown={handleKey}
          onChange={event => { setValue(event.target.value); setActive(-1); setOpen(true) }} />
      </label>
      {value && <button type="button" className="clear-search" aria-label="Clear search" onClick={() => {
        setValue('')
        setActive(-1)
        input.current.focus()
      }}><FiX /></button>}
    </div>
    <button className="button" type="submit"><FiSearch aria-hidden="true" /> Search stays</button>
    {expanded && <div className="suggestions">
      <ul id={listId} role="listbox" aria-label="Matching destinations and properties">
        {options.map((option, index) => <li id={listId + '-' + index} key={JSON.stringify(option)}
          role="option" aria-selected={active === index} onPointerDown={event => event.preventDefault()}
          onClick={() => search(option.label)}>
          <span className="suggestion-icon">{option.kind === 'destination' ? <FiMapPin /> : <FiHome />}</span>
          <span><strong>{option.label}</strong><small>{option.kind === 'destination' ? 'Destination' : 'Property in ' + option.city}</small></span>
          <FiArrowUpLeft className="suggestion-arrow" aria-hidden="true" />
        </li>)}
      </ul>
      {!options.length && <div className="suggestion-message" role="status">
        {!current ? 'Finding matches...' : current.failed ? 'Suggestions are unavailable. You can still search.' : 'No matching suggestions. Search to check room titles.'}
      </div>}
    </div>}
  </form>
}
