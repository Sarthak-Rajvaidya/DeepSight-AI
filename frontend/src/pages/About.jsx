import { ArrowRight } from 'lucide-react'
import { Badge, Card, PageTitle, featureTone } from '../components/ui'
import { useApi } from '../hooks/useApi'

const PIPELINE = ['Camera', 'Pre-processing', 'YOLO detection', 'Tracking', 'Obstacle and traffic analysis', 'Distance estimate', 'Prioritisation', 'Voice and interface', 'PostgreSQL']
const STACK = [['Frontend', 'React, Vite, Tailwind CSS, Axios, React Router, Recharts, Lucide'], ['Backend', 'Python 3.12, FastAPI, Pydantic, SQLAlchemy, Alembic'], ['AI', 'Ultralytics YOLO11n, ByteTrack, EasyOCR, PyTorch, OpenCV'], ['Data', 'PostgreSQL']]
const ROADMAP = [['Current prototype', 'Detection, OCR, voice, history, basic traffic and obstacle analysis'], ['Next', 'Collect and label data; train obstacle, pothole and sign models; calibrate the camera'], ['Then', 'Measure accuracy and latency; add depth sensing; Hindi and Marathi'], ['Later', 'Wearable and mobile integration, navigation, user studies with informed consent']]

export default function About() {
  const features = useApi('/features')
  return (
    <>
      <PageTitle title="About the project">DeepSight AI is a major engineering project exploring how computer vision and audio can support visually impaired people.</PageTitle>
      <div className="grid gap-4 lg:grid-cols-2">
        <Card title="Technology stack"><dl className="space-y-2 text-sm">{STACK.map(([k, v]) => <div key={k}><dt className="font-semibold">{k}</dt><dd className="muted">{v}</dd></div>)}</dl></Card>
        <Card title="Roadmap"><ol className="space-y-2 text-sm">{ROADMAP.map(([k, v]) => <li key={k}><span className="font-semibold">{k}</span><span className="muted block">{v}</span></li>)}</ol></Card>
        <Card title="AI architecture" className="lg:col-span-2">
          <ol className="flex flex-wrap items-center gap-2 text-sm">{PIPELINE.map((step, i) => <li key={step} className="flex items-center gap-2"><span className="rounded-lg border border-navy-700 bg-navy-800 px-3 py-2">{step}</span>{i < PIPELINE.length - 1 && <ArrowRight size={14} className="text-cyan-400" />}</li>)}</ol>
          <p className="muted mt-3 text-sm">OCR runs on request, outside the frame loop.</p>
        </Card>
        <Card title="Features" className="lg:col-span-2"><ul className="space-y-2 text-sm">{features.data?.map((f) => <li key={f.name} className="flex flex-wrap items-center justify-between gap-2"><span>{f.name}{f.note && <span className="muted"> — {f.note}</span>}</span><Badge tone={featureTone[f.status]}>{f.status}</Badge></li>)}</ul></Card>
        <Card title="Team" className="lg:col-span-2"><ul className="grid gap-2 text-sm sm:grid-cols-4">{['[Student name]', '[Student name]', '[Project guide]', '[Department, institute]'].map((p, i) => <li key={i} className="muted rounded-xl border border-dashed border-navy-700 p-3">{p}</li>)}</ul></Card>
      </div>
    </>
  )
}
