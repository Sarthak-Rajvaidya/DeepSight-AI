import { AlertTriangle, Upload } from 'lucide-react'
import { useRef } from 'react'

export function PageTitle({ title, children, actions }) {
  return (
    <header className="mb-5 flex flex-wrap items-end justify-between gap-3">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">{title}</h1>
        <p className="muted mt-1 max-w-2xl text-sm">{children}</p>
      </div>
      {actions}
    </header>
  )
}

export const Card = ({ title, children, className = '' }) => (
  <section className={`card min-w-0 ${className}`}>
    {title && <h2 className="mb-3 text-xs font-bold tracking-widest text-cyan-300 uppercase">{title}</h2>}
    {children}
  </section>
)

const TONES = {
  good: 'border-emerald-500/50 bg-emerald-500/10 text-emerald-300',
  warn: 'border-amber-500/50 bg-amber-500/10 text-amber-300',
  bad: 'border-rose-500/50 bg-rose-500/10 text-rose-300',
  info: 'border-cyan-500/50 bg-cyan-500/10 text-cyan-300',
  off: 'border-slate-600 bg-slate-700/30 text-slate-300',
}
export const Badge = ({ tone = 'off', children }) => (
  <span className={`inline-block rounded-full border px-2.5 py-0.5 text-xs font-semibold whitespace-nowrap ${TONES[tone]}`}>{children}</span>
)
export const featureTone = { IMPLEMENTED: 'good', 'PARTIALLY IMPLEMENTED': 'warn', PLANNED: 'off' }
export const severityTone = { critical: 'bad', high: 'bad', medium: 'warn', low: 'info' }

export const Notice = ({ children }) => children ? (
  <p role="alert" className="mb-4 flex items-start gap-2 rounded-xl border border-rose-500/50 bg-rose-500/10 p-3 text-sm text-rose-200">
    <AlertTriangle size={18} className="mt-0.5 shrink-0" />{children}
  </p>
) : null

export const Empty = ({ children }) => <p className="muted py-6 text-center text-sm">{children}</p>

export function FileButton({ onFile, children = 'Upload image', disabled }) {
  const input = useRef(null)
  return (
    <>
      <button type="button" className="btn" disabled={disabled} onClick={() => input.current.click()}>
        <Upload size={16} />{children}
      </button>
      <input ref={input} type="file" accept="image/jpeg,image/png,image/webp,image/bmp" hidden
        onChange={(e) => { const file = e.target.files[0]; e.target.value = ''; if (file) onFile(file) }} />
    </>
  )
}

export const percent = (value) => (value == null ? '—' : `${Math.round(value * 100)}%`)
export const distanceText = (d) => d.status === 'unavailable'
  ? 'unavailable' : `≈${d.metres} m (${d.min_metres}–${d.max_metres}), ${d.status}, ${d.confidence} confidence`
