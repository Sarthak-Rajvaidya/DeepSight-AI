import { useCallback, useEffect, useState } from 'react'
import { api, errorMessage } from '../lib/api'

export function useApi(path) {
  const [state, setState] = useState({ data: null, error: null, loading: true })
  const reload = useCallback(async () => {
    try {
      const { data } = await api.get(path)
      setState({ data, error: null, loading: false })
    } catch (error) {
      setState({ data: null, error: errorMessage(error), loading: false })
    }
  }, [path])
  useEffect(() => { reload() }, [reload])
  return { ...state, reload }
}
