import { Link } from 'react-router-dom'
import { Card, Empty, PageTitle, distanceText, percent } from '../components/ui'
import { useApp } from '../lib/AppContext'

const GROUPS = [['vehicle', 'Vehicles'], ['pedestrian', 'Pedestrians'], ['bicycle', 'Bicycles'],
  ['obstacle', 'Obstacles'], ['traffic_light', 'Traffic lights'], ['traffic_sign', 'Traffic signs'], ['other', 'Other objects']]

export default function Environment() {
  const { lastResult } = useApp()
  if (!lastResult) return (
    <>
      <PageTitle title="Environment analysis">A grouped view of the most recent analysis.</PageTitle>
      <Card><Empty>Nothing analysed in this visit yet. <Link to="/live" className="text-cyan-300 underline">Run a detection</Link>.</Empty></Card>
    </>
  )
  return (
    <>
      <PageTitle title="Environment analysis">
        Snapshot from {lastResult.source} at {lastResult.at.toLocaleTimeString()}. It does not update after detection stops.
      </PageTitle>
      <div className="grid gap-4 md:grid-cols-2">
        {GROUPS.map(([category, title]) => {
          const items = lastResult.detections.filter((d) => d.category === category)
          return (
            <Card key={category} title={`${title} (${items.length})`}>
              {items.length ? (
                <div className="overflow-x-auto"><table className="w-full text-left text-sm">
                  <thead className="muted"><tr><th className="pr-3">Object</th><th className="pr-3">Position</th><th className="pr-3">Confidence</th><th>Distance and uncertainty</th></tr></thead>
                  <tbody>{items.map((d, i) => <tr key={i} className="border-t border-navy-700 align-top"><td className="py-1.5 pr-3">{d.class_name}</td><td className="pr-3">{d.position}</td><td className="pr-3">{percent(d.confidence)}</td><td title={d.distance.reason ?? d.distance.method}>{distanceText(d.distance)}</td></tr>)}</tbody>
                </table></div>
              ) : <p className="muted text-sm">None detected. They may still be present.</p>}
            </Card>
          )
        })}
      </div>
    </>
  )
}
