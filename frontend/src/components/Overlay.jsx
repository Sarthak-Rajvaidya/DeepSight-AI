const COLOURS = {
  vehicle: '#fb7185', pedestrian: '#22d3ee', bicycle: '#c084fc', obstacle: '#fbbf24',
  traffic_light: '#34d399', traffic_sign: '#f97316', other: '#94a3b8', text: '#22d3ee',
}

/** Boxes are drawn in the coordinate system of the analysed image, so they scale with it. */
export default function Overlay({ size, boxes }) {
  if (!size) return null
  const unit = Math.max(size.width, size.height) / 640
  return (
    <svg data-testid="overlay" className="pointer-events-none absolute inset-0 h-full w-full" viewBox={`0 0 ${size.width} ${size.height}`} aria-hidden="true">
      {boxes.map(({ box: [x1, y1, x2, y2], label, category }, index) => {
        const colour = COLOURS[category] ?? COLOURS.other
        const font = 13 * unit
        const labelY = y1 > font * 1.6 ? y1 - font * 1.45 : y1
        return (
          <g key={index}>
            <rect x={x1} y={y1} width={x2 - x1} height={y2 - y1} fill="none" stroke={colour} strokeWidth={2.5 * unit} />
            {label && <>
              <rect x={x1} y={labelY} width={label.length * font * 0.58 + font * 0.6} height={font * 1.45} fill={colour} />
              <text x={x1 + font * 0.3} y={labelY + font * 1.05} fontSize={font} fontWeight="700" fill="#060b18">{label}</text>
            </>}
          </g>
        )
      })}
    </svg>
  )
}

export const detectionBoxes = (result) => (result?.detections ?? []).map((d) => ({
  box: d.box, category: d.category, label: `${d.class_name} ${Math.round(d.confidence * 100)}%`,
}))
