import { Eraser, Volume2 } from 'lucide-react'
import { useEffect, useState } from 'react'
import Overlay from '../components/Overlay'
import Samples from '../components/Samples'
import { Card, Empty, FileButton, Notice, PageTitle, percent } from '../components/ui'
import { errorMessage, newSessionId, postImage } from '../lib/api'
import { useApp } from '../lib/AppContext'
import { speak, stopSpeaking } from '../lib/speech'

export default function OcrReader() {
  const { settings } = useApp()
  const [session] = useState(newSessionId)
  const [image, setImage] = useState(null)
  const [size, setSize] = useState(null)
  const [result, setResult] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => () => image && URL.revokeObjectURL(image), [image])

  const read = async (file) => {
    stopSpeaking()
    setImage(URL.createObjectURL(file))
    setSize(null)
    setResult(null)
    setError(null)
    setBusy(true)
    try {
      const data = await postImage('/ocr/read', file, { session_id: session })
      setResult(data)
      speak(data.announcement, settings, 'low') // null when this text was just announced
    } catch (cause) {
      setError(errorMessage(cause))
    } finally {
      setBusy(false)
    }
  }
  const clear = () => { stopSpeaking(); setImage(null); setSize(null); setResult(null); setError(null) }

  return (
    <>
      <PageTitle title="OCR reader">Reads printed text from signboards, shop fronts and documents. English.</PageTitle>
      <Notice>{error}</Notice>
      <div className="mb-3 flex flex-wrap gap-2">
        <FileButton onFile={read} disabled={busy} />
        <button type="button" className="btn" onClick={clear} disabled={!image}><Eraser size={16} />Clear</button>
      </div>
      <div className="grid gap-4 lg:grid-cols-2">
        <Card title="Image">
          {image ? <div className="relative mx-auto w-fit max-w-full">
            <img src={image} alt="Uploaded for text reading" className="block max-h-[60vh] max-w-full rounded-lg"
              onLoad={(e) => setSize({ width: e.target.naturalWidth, height: e.target.naturalHeight })} />
            {result && <Overlay size={size} boxes={result.regions.filter((r) => r.accepted).map((r) => ({ box: r.box, category: 'text' }))} />}
          </div> : <Empty>Upload an image or pick a demo sign.</Empty>}
          <Samples onFile={read} disabled={busy} filter={(n) => n.includes('sign') || n.endsWith('.jpg')} />
        </Card>
        <Card title="Extracted text">
          <div aria-live="polite">
            {busy && <Empty>Reading…</Empty>}
            {result && (result.text
              ? <p className="text-2xl leading-relaxed font-semibold break-words">{result.text}</p>
              : <Empty>No readable text found.</Empty>)}
          </div>
          {result && <p className="muted mt-4 text-sm">Mean OCR confidence {percent(result.mean_confidence)} · {Math.round(result.processing_ms)} ms · {result.persisted ? 'saved to history' : 'not saved'}</p>}
          <button type="button" className="btn-primary mt-4" disabled={!result?.text}
            onClick={() => { stopSpeaking(); speak(result.text, { ...settings, voice_enabled: true }, 'low') }}>
            <Volume2 size={16} />Read aloud
          </button>
        </Card>
      </div>
    </>
  )
}
