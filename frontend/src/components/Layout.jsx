import { Activity, BarChart3, Camera, Eye, Info, LayoutDashboard, Menu, ScanText, Settings, TrafficCone } from 'lucide-react'
import { useEffect, useState } from 'react'
import { NavLink, Outlet, useLocation } from 'react-router-dom'
import { useApp } from '../lib/AppContext'
import { stopSpeaking } from '../lib/speech'
import { Badge } from './ui'

export const PAGES = [
  ['/', 'Dashboard', LayoutDashboard], ['/live', 'Live Detection', Camera],
  ['/environment', 'Environment', Activity], ['/ocr', 'OCR Reader', ScanText],
  ['/traffic', 'Traffic Assistant', TrafficCone], ['/history', 'History & Analytics', BarChart3],
  ['/settings', 'Settings', Settings], ['/about', 'About', Info],
]

export default function Layout() {
  const { health } = useApp()
  const [open, setOpen] = useState(false)
  const { pathname } = useLocation()
  useEffect(() => { setOpen(false); stopSpeaking() }, [pathname])

  return (
    <div className="min-h-screen lg:flex">
      <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:z-20 focus:bg-cyan-400 focus:p-3 focus:text-navy-950">Skip to content</a>
      <aside className="border-b border-navy-700 bg-navy-900 lg:sticky lg:top-0 lg:h-screen lg:w-60 lg:shrink-0 lg:border-r lg:border-b-0">
        <div className="flex items-center gap-3 p-4">
          <span className="rounded-xl bg-cyan-400 p-2 text-navy-950"><Eye size={20} /></span>
          <span className="text-lg font-bold">DeepSight <span className="text-cyan-300">AI</span></span>
          <button type="button" className="btn ml-auto lg:hidden" aria-label="Menu" aria-expanded={open} onClick={() => setOpen(!open)}><Menu size={18} /></button>
        </div>
        <nav aria-label="Main" className={`${open ? 'block' : 'hidden'} px-3 pb-4 lg:block`}>
          {PAGES.map(([to, label, Icon]) => (
            <NavLink key={to} to={to} end={to === '/'} className={({ isActive }) =>
              `mb-1 flex min-h-11 items-center gap-3 rounded-xl px-3 text-sm font-medium transition ${isActive ? 'bg-cyan-400/15 text-cyan-300' : 'muted hover:bg-navy-800'}`}>
              <Icon size={18} />{label}
            </NavLink>
          ))}
          <div className="mt-4 px-3" aria-live="polite">
            {health === undefined && <Badge>Checking backend…</Badge>}
            {health === null && <Badge tone="bad">Backend offline</Badge>}
            {health && <Badge tone={health.status === 'ok' ? 'good' : 'warn'}>{health.status === 'ok' ? 'System ready' : 'System degraded'}</Badge>}
          </div>
        </nav>
      </aside>
      <div className="min-w-0 flex-1">
        <p className="border-b border-amber-500/30 bg-amber-500/10 px-4 py-2 text-center text-xs text-amber-200">
          <strong>Research prototype.</strong> It can miss hazards and be wrong. It does not replace a white cane, guide dog or trained mobility assistance, and never tells you it is safe to cross.
        </p>
        <main id="main" className="mx-auto max-w-6xl p-4 md:p-8"><Outlet /></main>
      </div>
    </div>
  )
}
