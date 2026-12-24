import { StrictMode, Suspense, lazy } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import { AppProvider } from './lib/AppContext'
import About from './pages/About'
import Dashboard from './pages/Dashboard'
import Environment from './pages/Environment'
import LiveDetection from './pages/LiveDetection'
import OcrReader from './pages/OcrReader'
import SettingsPage from './pages/Settings'
import TrafficAssistant from './pages/TrafficAssistant'
import './index.css'

const History = lazy(() => import('./pages/History'))

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <AppProvider>
      <BrowserRouter>
        <Routes>
          <Route element={<Layout />}>
            <Route index element={<Dashboard />} />
            <Route path="live" element={<LiveDetection />} />
            <Route path="environment" element={<Environment />} />
            <Route path="ocr" element={<OcrReader />} />
            <Route path="traffic" element={<TrafficAssistant />} />
            <Route path="history" element={<Suspense fallback={<p>Loading…</p>}><History /></Suspense>} />
            <Route path="settings" element={<SettingsPage />} />
            <Route path="about" element={<About />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </AppProvider>
  </StrictMode>,
)
