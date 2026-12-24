import { Camera, Square } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import Overlay, { detectionBoxes } from '../components/Overlay'
import Samples from '../components/Samples'
import { Badge, Card, Empty, FileButton, Notice, PageTitle, percent } from '../components/ui'
import { useCamera } from '../hooks/useCamera'
import { useFrameLoop } from '../hooks/useFrameLoop'
import { errorMessage, postImage } from '../lib/api'
import { useApp } from '../lib/AppContext'
import { announce, speak, stopSpeaking } from '../lib/speech'

const STATE_TONE = { red: 'bad', yellow: 'warn', green: 'good', unknown: 'off' }

export default function TrafficAssistant() {
  const { settings, remember } = useApp()
  const [result, setResult] = useState(null)
  const [image, setImage] = useState(null)
  const [error, setError] = useState(null)
  const settingsRef = useRef(settings)
  settingsRef.current = settings

  const show = (data, source) => { setResult(data); remember(data, source); announce(data.alerts, settingsRef.current) }
  const fail = () => { setResult(null); speak('Traffic analysis is not working. Please stop and assess your surroundings.', settingsRef.current, 'critical') }
  const loopRef = useRef(null)
  const camera = useCamera(() => { loopRef.current?.stop(); fail() })
  const loop = useFrameLoop({ capture: camera.capture, path: '/traffic/analyze', interval: settings.frame_interval_ms, onResult: (d) => show(d, 'camera'), onFailure: fail })
  loopRef.current = loop
  const [wantLoop, setWantLoop] = useState(false)

  useEffect(() => () => image && URL.revokeObjectURL(image), [image])
  useEffect(() => { if (wantLoop && camera.active) { setWantLoop(false); loop.start() } }, [wantLoop, camera.active, loop])

  const stop = () => { loop.stop(); camera.stop(); setResult(null); stopSpeaking() }
  const startCamera = async () => { setImage(null); setResult(null); setError(null); if (await camera.start()) setWantLoop(true) }
  const analyse = async (file) => {
    stop()
    setImage(URL.createObjectURL(file))
    setError(null)
    try { show(await postImage('/traffic/analyze', file), 'image') } catch (cause) { setError(errorMessage(cause)) }
  }

  return (
    <>
      <PageTitle title="Traffic assistant">Traffic light colour and sign detection.</PageTitle>
      <p className="mb-4 rounded-xl border border-amber-500/50 bg-amber-500/10 p-3 text-sm text-amber-200">
        <strong>Do not use this to decide when to cross.</strong> The reading is a colour estimate. It may belong to a vehicle signal and says nothing about approaching traffic.
      </p>
      <Notice>{camera.error}</Notice><Notice>{loop.error}</Notice><Notice>{error}</Notice>
      <div className="mb-3 flex flex-wrap gap-2">
        {camera.active
          ? <button type="button" className="btn-primary" onClick={stop}><Square size={16} />Stop</button>
          : <button type="button" className="btn-primary" onClick={startCamera}><Camera size={16} />Analyse from camera</button>}
        <FileButton onFile={analyse} />
      </div>
      <div className="grid gap-4 lg:grid-cols-2">
        <Card>
          <div className="relative mx-auto w-fit max-w-full">
            <video ref={camera.videoRef} muted playsInline aria-label="Live camera preview" className={camera.active ? 'block max-h-[60vh] max-w-full' : 'hidden'} />
            {!camera.active && image && <img src={image} alt="Traffic scene" className="block max-h-[60vh] max-w-full rounded-lg" />}
            {(camera.active || image) && <Overlay size={result?.image} boxes={detectionBoxes(result)} />}
          </div>
          {!camera.active && !image && <Empty>Start the camera, upload an image or pick a demo light.</Empty>}
          <Samples onFile={analyse} filter={(n) => n.includes('light') || n.endsWith('.jpg')} />
        </Card>
        <div className="space-y-4">
          <Card title="Traffic lights">
            <div aria-live="polite">
              {result?.traffic_lights.length ? result.traffic_lights.map((l, i) => (
                <div key={i} className="mb-3 flex flex-wrap items-center gap-3 text-sm">
                  <Badge tone={STATE_TONE[l.state]}>{l.state.toUpperCase()}</Badge>
                  <span>detector confidence {percent(l.confidence)}, {l.position}</span>
                  <span className="muted">{l.verification.status === 'single_image'
                    ? 'single image: not verified over time'
                    : `${l.verification.status} (${Math.min(l.verification.consecutive_frames, l.verification.required_frames)}/${l.verification.required_frames} frames)`}</span>
                </div>
              )) : <Empty>{result ? 'No traffic light detected.' : 'Waiting for a result.'}</Empty>}
            </div>
          </Card>
          <Card title="Traffic signs detected">
            {result?.signs?.length ? <ul className="text-sm">{result.signs.map((s, i) => <li key={i}>{s.class_name}, {s.position}, {percent(s.confidence)}</li>)}</ul> : <Empty>{result ? 'No supported sign detected.' : 'Waiting for a result.'}</Empty>}
          </Card>
          {result?.sign_support && <Card title="Sign support in loaded models">
            <ul className="grid grid-cols-2 gap-2 text-sm">{result.sign_support.map((s) => <li key={s.sign} className="flex items-center justify-between gap-2"><span>{s.sign}</span><Badge tone={s.supported ? 'good' : 'off'}>{s.supported ? 'yes' : 'no'}</Badge></li>)}</ul>
          </Card>}
        </div>
      </div>
    </>
  )
}
