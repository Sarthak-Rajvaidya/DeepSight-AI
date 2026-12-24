import { Save, Volume2 } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Badge, Card, Notice, PageTitle } from '../components/ui'
import { api, errorMessage } from '../lib/api'
import { useApp } from '../lib/AppContext'
import { speak, speechAvailable } from '../lib/speech'

export default function SettingsPage() {
  const { settings, setSettings } = useApp()
  const [draft, setDraft] = useState(settings)
  const [voices, setVoices] = useState([])
  const [status, setStatus] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => setDraft(settings), [settings])
  useEffect(() => {
    if (!speechAvailable()) return undefined
    const load = () => setVoices(window.speechSynthesis.getVoices().filter((v) => v.lang.startsWith('en')))
    load()
    window.speechSynthesis.addEventListener('voiceschanged', load)
    return () => window.speechSynthesis.removeEventListener('voiceschanged', load)
  }, [])

  const set = (key, value) => { setStatus(null); setDraft((d) => ({ ...d, [key]: value })) }
  const save = async (event) => {
    event.preventDefault()
    setError(null)
    try {
      const { data } = await api.put('/settings', draft)
      setSettings(data.settings)
      setStatus(data.persisted ? 'Saved' : 'Applied, but the database is unavailable so it will not survive a restart')
    } catch (cause) { setError(errorMessage(cause)) }
  }

  const toggle = (key, label, help) => (
    <label className="flex min-h-11 items-center justify-between gap-4">
      <span>{label}{help && <span className="muted block text-xs">{help}</span>}</span>
      <input type="checkbox" role="switch" className="h-5 w-5 accent-cyan-400" checked={draft[key]} onChange={(e) => set(key, e.target.checked)} />
    </label>
  )
  const range = (key, label, min, max, step, format) => (
    <label className="block"><span className="flex justify-between"><span>{label}</span><span className="muted">{format(draft[key])}</span></span>
      <input type="range" className="w-full accent-cyan-400" min={min} max={max} step={step} value={draft[key]} onChange={(e) => set(key, Number(e.target.value))} />
    </label>
  )
  const select = (key, label, options) => (
    <label className="flex min-h-11 items-center justify-between gap-4"><span>{label}</span>
      <select className="field max-w-60" value={draft[key]} onChange={(e) => set(key, e.target.value)}>
        {options.map(([v, t, disabled]) => <option key={v} value={v} disabled={disabled}>{t}</option>)}
      </select>
    </label>
  )

  return (
    <form onSubmit={save}>
      <PageTitle title="Settings" actions={<div className="flex items-center gap-3" aria-live="polite">{status && <Badge tone="info">{status}</Badge>}<button type="submit" className="btn-primary"><Save size={16} />Save settings</button></div>}>
        Voice, detection, camera and accessibility preferences.
      </PageTitle>
      <Notice>{error}</Notice>
      <div className="grid gap-4 text-sm lg:grid-cols-2">
        <Card title="Voice"><div className="space-y-3">
          {toggle('voice_enabled', 'Voice announcements')}
          {range('voice_volume', 'Volume', 0, 1, 0.05, (v) => `${Math.round(v * 100)}%`)}
          {range('speech_rate', 'Speed', 0.5, 2, 0.1, (v) => `${v.toFixed(1)}×`)}
          {select('voice_name', 'Voice', [['', 'Browser default'], ...voices.map((v) => [v.name, v.name])])}
          {select('language', 'Announcement language', [['en', 'English'], ['hi', 'Hindi (planned)', true], ['mr', 'Marathi (planned)', true]])}
          <button type="button" className="btn" onClick={() => speak('This is a DeepSight voice test.', { ...draft, voice_enabled: true }, 'critical')}><Volume2 size={16} />Test voice</button>
        </div></Card>
        <Card title="Detection and alerts"><div className="space-y-3">
          {range('confidence_threshold', 'Confidence threshold', 0.1, 0.95, 0.05, (v) => `${Math.round(v * 100)}%`)}
          {select('alert_frequency', 'Repeat alerts', [['low', 'Rarely (14 s)'], ['normal', 'Normal (8 s)'], ['high', 'Often (4 s)']])}
          {toggle('speak_distance', 'Speak distance estimates', 'Off by default: estimates are rough, especially without calibration.')}
          {toggle('save_history', 'Save history', 'Labels and recognised text only, never images.')}
        </div></Card>
        <Card title="Camera"><div className="space-y-3">
          {select('camera_facing', 'Preferred camera', [['environment', 'Rear / outward'], ['user', 'Front / webcam']])}
          {toggle('mirror_positions', 'Swap left and right', 'Turn on if the camera faces you instead of the scene.')}
          {range('frame_interval_ms', 'Time between frames', 200, 5000, 100, (v) => `${v} ms`)}
        </div></Card>
        <Card title="Accessibility"><div className="space-y-3">
          {toggle('large_text', 'Larger text')}
          {toggle('high_contrast', 'High contrast')}
          {toggle('reduce_motion', 'Reduce motion')}
        </div></Card>
      </div>
    </form>
  )
}
