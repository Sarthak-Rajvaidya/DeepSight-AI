import { createContext, useContext, useEffect, useState } from 'react'
import { api } from './api'

export const DEFAULT_SETTINGS = {
  voice_enabled: true, voice_volume: 1, speech_rate: 1, voice_name: '', language: 'en',
  confidence_threshold: 0.4, alert_frequency: 'normal', speak_distance: false, mirror_positions: false,
  camera_facing: 'environment', frame_interval_ms: 700, large_text: false, high_contrast: false,
  reduce_motion: false, save_history: true,
}

const AppContext = createContext(null)
export const useApp = () => useContext(AppContext)

export function AppProvider({ children }) {
  const [settings, setSettings] = useState(DEFAULT_SETTINGS)
  const [health, setHealth] = useState(undefined) // undefined: checking, null: offline
  const [lastResult, setLastResult] = useState(null)
  const [cameraActive, setCameraActive] = useState(false)

  useEffect(() => {
    let alive = true
    let loaded = false
    const poll = async () => {
      try {
        const { data } = await api.get('/health', { timeout: 5000 })
        if (!alive) return
        setHealth(data)
        if (!loaded) {
          const response = await api.get('/settings')
          loaded = true
          if (alive) setSettings(response.data.settings)
        }
      } catch {
        if (alive) setHealth(null)
      }
    }
    poll()
    const timer = setInterval(poll, 8000)
    return () => { alive = false; clearInterval(timer) }
  }, [])

  useEffect(() => {
    const root = document.documentElement.classList
    root.toggle('large-text', settings.large_text)
    root.toggle('high-contrast', settings.high_contrast)
    root.toggle('reduce-motion', settings.reduce_motion)
  }, [settings])

  const remember = (result, source) => setLastResult({ ...result, source, at: new Date() })

  return (
    <AppContext.Provider value={{ settings, setSettings, health, lastResult, remember, cameraActive, setCameraActive }}>
      {children}
    </AppContext.Provider>
  )
}
