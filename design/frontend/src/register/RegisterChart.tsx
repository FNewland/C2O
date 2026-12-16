/**
 * RegisterChart: the history of one or more registered parameters against time, as steps (a
 * value holds until the next one), with the gate and baseline markers. Pure SVG, like the charts
 * of src/charts. Series are told apart by colour, by dash pattern and by the name written at the
 * end of each line; a point carries its date, value and author as a tooltip. The same figures
 * are in the value table below the chart, so nothing is shown by the picture alone.
 */
import { useMemo } from 'react'
import { fs } from '../theme/tokens'
import { fmtDate } from '../i18n'
import { fmtValue } from './api'
import { seriesColor, seriesDash } from './series'

export interface ChartSeries {
  key: string
  label: string
  points: { t: number; v: number | null; title?: string }[]
}
export interface ChartMarker { t: number; label: string; kind: 'gate' | 'change' }

function ticks(min: number, max: number, count = 4): number[] {
  if (!(max > min)) return [min]
  const raw = (max - min) / count
  const mag = Math.pow(10, Math.floor(Math.log10(raw)))
  const norm = raw / mag
  const step = (norm >= 5 ? 5 : norm >= 2 ? 2 : 1) * mag
  const out: number[] = []
  for (let v = Math.ceil(min / step) * step; v <= max + 1e-9; v += step) out.push(Number(v.toFixed(10)))
  return out
}

export function RegisterChart({ series, markers, unit, now, label, width = 720, height = 240 }: {
  series: ChartSeries[]; markers: ChartMarker[]; unit: string; now: number; label: string; width?: number; height?: number
}) {
  const pad = { top: 22, right: 96, bottom: 26, left: 52 }
  const cw = width - pad.left - pad.right
  const ch = height - pad.top - pad.bottom
  const dom = useMemo(() => {
    let t0 = Infinity, t1 = now, y0 = Infinity, y1 = -Infinity
    for (const s of series) for (const p of s.points) {
      t0 = Math.min(t0, p.t); t1 = Math.max(t1, p.t)
      if (p.v !== null) { y0 = Math.min(y0, p.v); y1 = Math.max(y1, p.v) }
    }
    for (const m of markers) { t0 = Math.min(t0, m.t); t1 = Math.max(t1, m.t) }
    if (!Number.isFinite(t0)) t0 = now - 86_400_000
    if (t1 <= t0) t1 = t0 + 86_400_000
    if (!Number.isFinite(y0)) { y0 = 0; y1 = 1 }
    if (y1 === y0) { const d = Math.abs(y0) > 0 ? Math.abs(y0) * 0.1 : 1; y0 -= d; y1 += d }
    const padY = (y1 - y0) * 0.08
    return { t0, t1, y0: y0 - padY, y1: y1 + padY }
  }, [series, markers, now])
  const sx = (t: number) => pad.left + ((t - dom.t0) / (dom.t1 - dom.t0)) * cw
  const sy = (v: number) => pad.top + ch - ((v - dom.y0) / (dom.y1 - dom.y0)) * ch
  const yT = ticks(dom.y0, dom.y1)
  const xT = Array.from({ length: 5 }, (_, i) => dom.t0 + ((dom.t1 - dom.t0) * i) / 4)
  const day = (t: number) => fmtDate(t, { month: 'short', day: 'numeric' })

  const path = (s: ChartSeries) => {
    let d = ''
    let last: number | null = null
    s.points.forEach((p, i) => {
      const end = i + 1 < s.points.length ? s.points[i + 1].t : dom.t1     // the value holds until the next one
      if (p.v === null) { last = null; return }
      d += last === null ? `M${sx(p.t).toFixed(1)},${sy(p.v).toFixed(1)}` : `L${sx(p.t).toFixed(1)},${sy(p.v).toFixed(1)}`
      d += `L${sx(end).toFixed(1)},${sy(p.v).toFixed(1)}`
      last = p.v
    })
    return d
  }
  // names at the line ends, moved apart when two lines end close together
  const ends = series.map((s, i) => {
    const known = s.points.filter(p => p.v !== null)
    const lastP = s.points[s.points.length - 1]
    return { i, label: s.label, y: known.length && lastP && lastP.v !== null ? sy(lastP.v) : null as number | null }
  }).filter(e => e.y !== null).sort((a, b) => (a.y as number) - (b.y as number))
  for (let k = 1; k < ends.length; k++) {
    if ((ends[k].y as number) - (ends[k - 1].y as number) < 12) ends[k].y = (ends[k - 1].y as number) + 12
  }

  return (
    <svg className="reg-chart" role="img" aria-label={label} viewBox={`0 0 ${width} ${height}`} width="100%"
      style={{ display: 'block', maxWidth: width }}>
      {yT.map(v => (
        <g key={`y${v}`}>
          <line x1={pad.left} x2={pad.left + cw} y1={sy(v)} y2={sy(v)} stroke="var(--line)" strokeWidth={0.5} />
          <text x={pad.left - 5} y={sy(v) + 3} textAnchor="end" fill="var(--text-2)" fontSize={fs.label}
            fontFamily="var(--font-mono)">{fmtValue(v)}</text>
        </g>
      ))}
      {unit && <text x={pad.left - 5} y={pad.top - 8} textAnchor="end" fill="var(--text-2)" fontSize={fs.label}>{unit}</text>}
      {xT.map((t, i) => (
        <g key={`x${i}`}>
          <line x1={sx(t)} x2={sx(t)} y1={pad.top + ch} y2={pad.top + ch + 3} stroke="var(--text-3)" strokeWidth={0.6} />
          <text x={sx(t)} y={pad.top + ch + 14} textAnchor={i === 0 ? 'start' : i === 4 ? 'end' : 'middle'}
            fill="var(--text-2)" fontSize={fs.label}>{day(t)}</text>
        </g>
      ))}
      <line x1={pad.left} x2={pad.left} y1={pad.top} y2={pad.top + ch} stroke="var(--text-3)" strokeWidth={0.8} />
      <line x1={pad.left} x2={pad.left + cw} y1={pad.top + ch} y2={pad.top + ch} stroke="var(--text-3)" strokeWidth={0.8} />
      {markers.map((m, i) => (
        <g key={`m${i}`}>
          <line x1={sx(m.t)} x2={sx(m.t)} y1={pad.top} y2={pad.top + ch} stroke="var(--text-3)" strokeWidth={0.8}
            strokeDasharray={m.kind === 'gate' ? '3 3' : '1 3'} />
          <text x={sx(m.t)} y={pad.top - 8} textAnchor="middle" fill="var(--text-2)" fontSize={fs.label} fontWeight={600}>
            {m.label}<title>{`${m.label} · ${fmtDate(m.t)}`}</title>
          </text>
        </g>
      ))}
      {series.map((s, i) => (
        <g key={s.key}>
          <path d={path(s)} fill="none" stroke={seriesColor(i)} strokeWidth={1.8} strokeDasharray={seriesDash(i)}
            strokeLinejoin="round" />
          {s.points.map((p, k) => p.v === null ? null : (
            <circle key={k} cx={sx(p.t)} cy={sy(p.v)} r={3} fill="var(--surface-1)" stroke={seriesColor(i)} strokeWidth={1.6}>
              <title>{p.title ?? `${day(p.t)}: ${fmtValue(p.v)} ${unit}`}</title>
            </circle>
          ))}
        </g>
      ))}
      {ends.map(e => (
        <text key={e.i} x={pad.left + cw + 6} y={(e.y as number) + 3} fill={seriesColor(e.i)} fontSize={fs.label}>
          {e.label.length > 15 ? `${e.label.slice(0, 14)}…` : e.label}<title>{e.label}</title>
        </text>
      ))}
    </svg>
  )
}
