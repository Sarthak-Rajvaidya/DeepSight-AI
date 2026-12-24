import { useApi } from '../hooks/useApi'
import { api } from '../lib/api'

export default function Samples({ filter = () => true, onFile, disabled }) {
  const { data } = useApi('/samples')
  const load = async (name) => {
    const { data: blob } = await api.get(`/samples/${name}`, { responseType: 'blob' })
    onFile(new File([blob], name, { type: blob.type }))
  }
  return (
    <div className="mt-3 flex flex-wrap items-center gap-2 text-sm">
      <span className="muted">Demo mode (real inference on bundled images):</span>
      {data?.filter(filter).map((name) => (
        <button key={name} type="button" className="btn text-xs" disabled={disabled} onClick={() => load(name)}>
          {name.replace(/\.(jpg|png)$/, '').replaceAll('_', ' ')}
        </button>
      ))}
    </div>
  )
}
