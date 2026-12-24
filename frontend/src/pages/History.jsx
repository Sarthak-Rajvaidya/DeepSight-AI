import { Trash2 } from 'lucide-react'
import { useState } from 'react'
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { Card, Empty, Notice, PageTitle, percent } from '../components/ui'
import { useApi } from '../hooks/useApi'
import { api, errorMessage } from '../lib/api'

const TABS = {
  detections: ['Detections', [['Object', (r) => r.detected_class], ['Position', (r) => r.relative_position], ['Confidence', (r) => percent(r.confidence)], ['Distance', (r) => r.estimated_distance == null ? 'unavailable' : `≈${r.estimated_distance} m (${r.distance_status})`], ['Source', (r) => r.source]]],
  hazards: ['Hazards', [['Severity', (r) => r.severity], ['Type', (r) => r.hazard_type], ['Description', (r) => r.description], ['Confidence', (r) => percent(r.confidence)]]],
  ocr: ['OCR', [['Text', (r) => r.extracted_text], ['Confidence', (r) => percent(r.mean_confidence)], ['Language', (r) => r.language]]],
}
const tooltip = { contentStyle: { background: '#0a1224', border: '1px solid #1c2b4d', borderRadius: 12 } }

export default function History() {
  const history = useApi('/history?limit=100')
  const summary = useApi('/analytics/summary')
  const [tab, setTab] = useState('detections')
  const [error, setError] = useState(null)
  const rows = history.data?.[tab] ?? []

  const clear = async () => {
    if (!window.confirm('Permanently delete all detection, hazard and OCR history?')) return
    try { await api.delete('/history'); history.reload(); summary.reload() } catch (cause) { setError(errorMessage(cause)) }
  }

  return (
    <>
      <PageTitle title="History and analytics" actions={<button type="button" className="btn" onClick={clear}><Trash2 size={16} />Delete history</button>}>
        Built only from records this system has stored. Images are never saved.
      </PageTitle>
      <Notice>{history.error || summary.error || error}</Notice>
      <div className="grid gap-4 lg:grid-cols-2">
        <Card title="Activity, last 7 days (UTC)">
          {summary.data && <div className="h-64"><ResponsiveContainer><BarChart data={summary.data.daily}>
            <CartesianGrid stroke="#1c2b4d" vertical={false} /><XAxis dataKey="date" tickFormatter={(d) => d.slice(5)} stroke="#94a3b8" fontSize={12} />
            <YAxis allowDecimals={false} stroke="#94a3b8" fontSize={12} /><Tooltip {...tooltip} /><Legend />
            <Bar dataKey="detections" fill="#22d3ee" /><Bar dataKey="hazards" fill="#fb7185" /><Bar dataKey="ocr" name="OCR" fill="#a78bfa" />
          </BarChart></ResponsiveContainer></div>}
        </Card>
        <Card title="Detection frequency by class">
          {summary.data?.by_class.length ? <div className="h-64"><ResponsiveContainer><BarChart data={summary.data.by_class} layout="vertical">
            <CartesianGrid stroke="#1c2b4d" horizontal={false} /><XAxis type="number" allowDecimals={false} stroke="#94a3b8" fontSize={12} />
            <YAxis type="category" dataKey="name" width={90} stroke="#94a3b8" fontSize={12} /><Tooltip {...tooltip} />
            <Bar dataKey="count" fill="#22d3ee" />
          </BarChart></ResponsiveContainer></div> : <Empty>No detections stored yet.</Empty>}
        </Card>
      </div>
      <Card className="mt-4">
        <div className="mb-3 flex flex-wrap gap-2" role="tablist">
          {Object.entries(TABS).map(([key, [label]]) => (
            <button key={key} type="button" role="tab" aria-selected={tab === key} className={tab === key ? 'btn-primary' : 'btn'} onClick={() => setTab(key)}>
              {label} ({history.data?.[`${key}_total`] ?? 0})
            </button>
          ))}
        </div>
        {rows.length ? <div className="overflow-x-auto"><table className="w-full text-left text-sm">
          <thead className="muted"><tr><th className="py-2 pr-4">Time</th>{TABS[tab][1].map(([h]) => <th key={h} className="pr-4">{h}</th>)}</tr></thead>
          <tbody>{rows.map((r) => <tr key={r.id} className="border-t border-navy-700 align-top"><td className="py-2 pr-4 whitespace-nowrap">{new Date(r.timestamp).toLocaleString()}</td>{TABS[tab][1].map(([h, get]) => <td key={h} className="pr-4">{get(r)}</td>)}</tr>)}</tbody>
        </table></div> : <Empty>Nothing stored yet.</Empty>}
      </Card>
    </>
  )
}
