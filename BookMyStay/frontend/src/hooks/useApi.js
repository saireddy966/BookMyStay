import { useCallback, useEffect, useState } from 'react'
import api, { errorText } from '../services/api'

export default function useApi(url, refreshInterval = 0) {
  const [result, setResult] = useState(null)
  const [revision, setRevision] = useState(0)
  const reload = useCallback(() => setRevision(value => value + 1), [])

  useEffect(() => {
    const controller = new AbortController()
    let inFlight = false
    async function read(background = false) {
      if (inFlight) return
      inFlight = true
      try {
        const { data } = await api.get(url, { signal: controller.signal })
        if (!controller.signal.aborted) setResult({ url, revision, data, error: '' })
      } catch (problem) {
        if (!controller.signal.aborted && !background) {
          setResult({ url, revision, data: null, error: errorText(problem) })
        }
      } finally {
        inFlight = false
      }
    }
    read()
    function refreshVisible() {
      if (!document.hidden) read(true)
    }
    const timer = refreshInterval ? window.setInterval(refreshVisible, refreshInterval) : null
    if (refreshInterval) document.addEventListener('visibilitychange', refreshVisible)
    return () => {
      controller.abort()
      window.clearInterval(timer)
      document.removeEventListener('visibilitychange', refreshVisible)
    }
  }, [url, revision, refreshInterval])

  if (result?.url !== url || result?.revision !== revision) {
    return { data: null, loading: true, error: '', reload }
  }
  return { data: result.data, loading: false, error: result.error, reload }
}
