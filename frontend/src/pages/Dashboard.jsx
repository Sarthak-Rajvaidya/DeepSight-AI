import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Badge, Card, Empty, Notice, PageTitle, featureTone } from '../components/ui'
import { useApi } from '../hooks/useApi'
import { useApp } from '../lib/AppContext'

export default function Dashboard() {
  const { health, cameraActive } = useApp()
  const models = useApi('/models/status')
  const summary = useApi('/analytics/summary')
  const history = useApi('/history?limit=6')
  const features = useApi('/features')
  const [cameras, setCameras] = useState(null)

  useEffect(() => {
    navigator.mediaDevices?.enumerateDevices()
      .then((d) => setCameras(d.filter((x) => x.kind === 'videoinput').length))
      .catch(() => setCameras(0))
  }, [])

  const state = (ok, yes, no) => <Badge tone={ok ? 'good' : 'bad'}>{ok ? yes : no}</Badge>
  const recent = [
    ...(history.data?.detections ?? []).map((r) => ({ at: r.timestamp, text: `Detected ${r.detected_class} (${r.relative_position})` })),
    ...(history.data?.ocr ?? []).map((r) => ({ at: r.timestamp, text: `Read text: ${r.extracted_text.slice(0, 40)}` })),
  ].sort((a, b) => b.at.localeCompare(a.at)).slice(0, 8)

  return (
    <>
      <PageTitle title="Dashboard" actions={<Link to="/live" className="btn-primary">Start live detection</Link>}>
        A vision assistant prototype that detects objects, reads text and announces what it sees.
      </PageTitle>
      <Notice>{health === null ? 'Backend is offline. Start it to use detection and OCR.' : summary.error}</Notice>
      <div className="grid gap-4 sm:grid-cols-3">
        {[['Logged detections', summary.data?.total_detections], ['Hazard alerts', summary.data?.hazard_alerts], ['OCR operations', summary.data?.ocr_operations]].map(([label, value]) => (
          <Card key={label}><p className="muted text-sm">{label}</p><p className="mt-1 text-3xl font-bold">{value ?? '—'}</p></Card>
        ))}
      </div>
      <div className="mt-4 grid gap-4 lg:grid-cols-2">
        <Card title="System status">
          <dl className="space-y-3 text-sm [&>div]:flex [&>div]:items-center [&>div]:justify-between [&>div]:gap-3">
            <div><dt>Backend API</dt><dd>{state(health, 'Online', 'Offline')}</dd></div>
            <div><dt>Detection model {models.data && <span className="muted">({models.data.detection[0]?.name}, {models.data.detection[0]?.device})</span>}</dt><dd>{state(health?.detection_ready, 'Loaded', 'Not loaded')}</dd></div>
            <div><dt>OCR model</dt><dd>{state(health?.ocr_ready, 'Loaded', 'Not loaded')}</dd></div>
            <div><dt>PostgreSQL</dt><dd>{state(health?.database.ready, 'Connected', 'Unavailable')}</dd></div>
            <div><dt>Camera</dt><dd><Badge tone={cameraActive || cameras ? 'good' : 'warn'}>{cameraActive ? 'Streaming' : cameras ? 'Detected, not in use' : 'None detected'}</Badge></dd></div>
          </dl>
        </Card>
        <Card title="Recent activity">
          {recent.length ? <ul className="space-y-2 text-sm">{recent.map((item, i) => (
            <li key={i} className="flex justify-between gap-3"><span className="truncate">{item.text}</span><time className="muted shrink-0">{new Date(item.at).toLocaleTimeString()}</time></li>
          ))}</ul> : <Empty>No activity recorded yet.</Empty>}
        </Card>
      </div>
      <Card title="Feature availability" className="mt-4">
        <ul className="grid gap-x-8 gap-y-2 text-sm md:grid-cols-2">
          {features.data?.map((f) => <li key={f.name} className="flex items-center justify-between gap-3"><span>{f.name}</span><Badge tone={featureTone[f.status]}>{f.status}</Badge></li>)}
        </ul>
      </Card>
    </>
  )
}
