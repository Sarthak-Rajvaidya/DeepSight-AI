import { Camera, CameraOff, Play, Square, Volume2, VolumeX } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import Overlay, { detectionBoxes } from '../components/Overlay'
import Samples from '../components/Samples'
import { Badge, Card, Empty, FileButton, Notice, PageTitle, distanceText, percent, severityTone } from '../components/ui'
import { useCamera } from '../hooks/useCamera'
import { useFrameLoop } from '../hooks/useFrameLoop'
import { errorMessage, postImage } from '../lib/api'
import { useApp } from '../lib/AppContext'
import { announce, speak, speechAvailable, stopSpeaking } from '../lib/speech'

const FAILSAFE = 'Detection is not working. Please stop and assess your surroundings.'

export default function LiveDetection() {
  const { settings, setSettings, remember } = useApp()
  const [result, setResult] = useState(null)
  const [image, setImage] = useState(null)
  const [busy, setBusy] = useState(false)
  const [uploadError, setUploadError] = useState(null)
  const [spoken, setSpoken] = useState(null)
  const [transport, setTransport] = useState('rest')
  const settingsRef = useRef(settings)
  settingsRef.current = settings

  const show = (data, source) => {
    setResult(data)
    remember(data, source)
    const text = announce(data.alerts, settingsRef.current)
    if (text) setSpoken(text)
  }
  const failSafe = () => {
    setResult(null) // never leave stale boxes on screen
    setSpoken(FAILSAFE)
    speak(FAILSAFE, settingsRef.current, 'critical')
  }
  const loopRef = useRef(null)
  const camera = useCamera(() => { loopRef.current?.stop(); failSafe() })
  const loop = useFrameLoop({
    capture: camera.capture, transport, interval: settings.frame_interval_ms,
    onResult: (data) => show(data, 'camera'), onFailure: failSafe,
  })
  loopRef.current = loop

  useEffect(() => () => image && URL.revokeObjectURL(image), [image])

  const stopAll = () => { loop.stop(); camera.stop(); setResult(null); stopSpeaking() }
  const openCamera = async () => { setImage(null); setResult(null); setUploadError(null); await camera.start() }
  const analyseFile = async (file) => {
    stopAll()
    setImage(URL.createObjectURL(file))
    setBusy(true)
    setUploadError(null)
    try {
      show(await postImage('/detection/image', file), 'image')
    } catch (error) {
      setUploadError(errorMessage(error))
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <PageTitle title="Live detection" actions={
        <button type="button" className="btn" aria-pressed={settings.voice_enabled}
          onClick={() => { stopSpeaking(); setSettings({ ...settings, voice_enabled: !settings.voice_enabled }) }}>
          {settings.voice_enabled ? <Volume2 size={16} /> : <VolumeX size={16} />}Voice {settings.voice_enabled ? 'on' : 'off'}
        </button>}>
        Point a forward-facing camera at the scene, or analyse an image.
      </PageTitle>
      <Notice>{camera.error}</Notice>
      <Notice>{loop.error && `Detection failed: ${loop.error}`}</Notice>
      <Notice>{uploadError}</Notice>

      <div className="mb-3 flex flex-wrap gap-2">
        {camera.active
          ? <button type="button" className="btn" onClick={stopAll}><CameraOff size={16} />Close camera</button>
          : <button type="button" className="btn" onClick={openCamera}><Camera size={16} />Open camera</button>}
        {loop.running
          ? <button type="button" className="btn-primary" onClick={() => { loop.stop(); setResult(null); stopSpeaking() }}><Square size={16} />Stop detection</button>
          : <button type="button" className="btn-primary" disabled={!camera.active} onClick={loop.start}><Play size={16} />Start detection</button>}
        <FileButton onFile={analyseFile} disabled={busy} />
        <label className="flex items-center gap-2 text-sm"><span className="muted">Transport</span>
          <select className="field" value={transport} disabled={loop.running} onChange={(e) => setTransport(e.target.value)}>
            <option value="rest">REST</option><option value="websocket">WebSocket</option>
          </select>
        </label>
      </div>

      <div className="grid grid-cols-[minmax(0,1fr)] gap-4 xl:grid-cols-[minmax(0,1fr)_22rem]">
        <Card>
          <div className="relative mx-auto w-fit max-w-full overflow-hidden rounded-xl bg-navy-950">
            <video ref={camera.videoRef} muted playsInline aria-label="Live camera preview" className={camera.active ? 'block max-h-[70vh] max-w-full' : 'hidden'} />
            {!camera.active && image && <img src={image} alt="Image being analysed" className="block max-h-[70vh] max-w-full" />}
            {!camera.active && !image && <div className="muted flex h-72 w-[min(40rem,75vw)] items-center justify-center px-6 text-center text-sm">Open the camera, upload an image or pick a demo image.</div>}
            {(camera.active || image) && <Overlay size={result?.image} boxes={detectionBoxes(result)} />}
          </div>
          <Samples onFile={analyseFile} disabled={busy} />
        </Card>

        <div className="space-y-4">
          <Card title="Voice announcement">
            <Badge tone={!speechAvailable() ? 'bad' : settings.voice_enabled ? 'good' : 'off'}>
              {!speechAvailable() ? 'Speech not supported' : settings.voice_enabled ? 'Enabled' : 'Muted'}
            </Badge>
            <p className="mt-3 text-sm" aria-live="polite">{spoken ?? <span className="muted">Nothing announced yet.</span>}</p>
          </Card>
          <Card title="Alerts">
            {result?.alerts.length ? <ul className="space-y-2 text-sm">{result.alerts.map((a) => (
              <li key={a.key} className="flex gap-2"><Badge tone={severityTone[a.severity]}>{a.severity}</Badge><span>{a.message}</span></li>
            ))}</ul> : <Empty>{result ? 'No alerts. This does not mean the path is clear.' : 'Waiting for a result.'}</Empty>}
          </Card>
          <Card title="Detections">
            {busy && <Empty>Analysing…</Empty>}
            {!busy && (result?.detections.length ? <ul className="max-h-[28rem] space-y-3 overflow-y-auto text-sm">{result.detections.map((d, i) => (
              <li key={i} className="border-b border-navy-700 pb-2 last:border-0">
                <div className="flex justify-between font-semibold"><span>{d.class_name}{d.track_id != null && ` #${d.track_id}`}</span><span>{percent(d.confidence)}</span></div>
                <p className="muted">{d.position}{d.in_path && ', in path'} · distance {distanceText(d.distance)}</p>
              </li>
            ))}</ul> : <Empty>{result ? 'No supported objects found.' : 'Waiting for a result.'}</Empty>)}
            {result && <p className="muted mt-2 text-xs">{result.processing_ms} ms · {result.persisted ? 'history saved' : 'not saved'}</p>}
          </Card>
        </div>
      </div>
    </>
  )
}
