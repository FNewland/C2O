/**
 * TimingBudget — Orbit timeline showing mode durations and transitions.
 *
 * Shows one orbit as a circular/linear timeline with mode segments,
 * transition times, and total time accounting.
 */
import { useMemo, useState } from 'react'
import { useDesignStore } from '../stores/designStore'
import { useApplyToDesign } from '../hooks/useApplyToDesign'
import { fs } from '../theme/tokens'

interface ModeSegment {
  name: string; duration_min: number; power_w: number; color: string; description: string
}

export function TimingBudget() {
  const reqs = useDesignStore(s => s.requirements)
  const orbitPeriod = useMemo(() => {
    const alt = reqs.orbit.altitude_km || 500
    const a = (6378.137 + alt) * 1000   // the server's one Earth radius (physics/constants.py)
    return 2 * Math.PI * Math.sqrt(a ** 3 / 3.986004418e14) / 60
  }, [reqs.orbit.altitude_km])

  const eclipseFrac = 0.35
  const sunlightMin = orbitPeriod * (1 - eclipseFrac)
  const eclipseMin = orbitPeriod * eclipseFrac

  const dutyCyclePct = reqs.payloads?.[0]?.duty_cycle_percent || 25
  const imagingMin = sunlightMin * dutyCyclePct / 100

  const segments = useMemo<ModeSegment[]>(() => {
    const contactMin = 8 // Typical ground pass
    const slewMin = 2   // Attitude manoeuvre
    const idleMin = Math.max(0, sunlightMin - imagingMin - contactMin - slewMin * 2)

    return [
      { name: 'Idle / Housekeeping', duration_min: idleMin, power_w: 2, color: 'var(--text-3)', description: 'OBC, ADCS standby, beacon' },
      { name: 'Slew to Target', duration_min: slewMin, power_w: 5, color: 'var(--interactive)', description: 'Attitude manoeuvre pre-imaging' },
      { name: 'Imaging / Science', duration_min: imagingMin, power_w: 6, color: 'var(--cat-2)', description: 'Payload active, data recording' },
      { name: 'Slew to GS', duration_min: slewMin, power_w: 5, color: 'var(--interactive)', description: 'Attitude manoeuvre pre-downlink' },
      { name: 'Downlink', duration_min: contactMin, power_w: 8, color: 'var(--status-ok)', description: 'TX active, data download' },
      { name: 'Eclipse', duration_min: eclipseMin, power_w: 3, color: 'var(--surface-2)', description: 'Battery-powered, heaters' },
    ]
  }, [sunlightMin, eclipseMin, imagingMin])

  const totalMin = segments.reduce((s, seg) => s + seg.duration_min, 0)
  const [applied, setApplied] = useState(false)

  const apply = useApplyToDesign({
    events: segments.map(seg => ({
      kind: 'parameter_override' as const,
      target_id: `timing.${seg.name.toLowerCase().replace(/[\s\/]+/g, '_')}_min`,
      new_value: seg.duration_min,
    })),
    correlation_id: 'timing-budget',
    rationale: 'Apply orbit timing budget mode durations',
  })

  return (
    <div className="card">
      <h3 style={{ fontSize: fs.value, marginBottom: '0.3rem' }}>Orbit Timing Budget</h3>
      <p style={{ fontSize: fs.label, color: 'var(--text-2)', marginBottom: '0.5rem' }}>
        One orbit ({orbitPeriod.toFixed(1)} min) broken into operational modes with transitions.
      </p>

      {/* Timeline bar */}
      <div style={{ display: 'flex', height: 28, borderRadius: '4px', overflow: 'hidden', marginBottom: '0.5rem' }}>
        {segments.map((seg, i) => {
          const pct = (seg.duration_min / totalMin) * 100
          return (
            <div key={i} title={`${seg.name}: ${seg.duration_min.toFixed(1)} min (${pct.toFixed(0)}%)`}
              style={{
                width: `${pct}%`, background: seg.color, display: 'flex', alignItems: 'center',
                justifyContent: 'center', minWidth: pct > 5 ? 0 : 2, borderRight: '1px solid var(--surface-0)',
              }}>
              {pct > 10 && <span style={{ fontSize: fs.label, color: 'white', fontWeight: 600, whiteSpace: 'nowrap' }}>{seg.name.split(' ')[0]}</span>}
            </div>
          )
        })}
      </div>

      {/* Mode table */}
      <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: fs.label }}>
        <thead>
          <tr style={{ background: 'var(--bg-primary, var(--surface-0))' }}>
            <th style={th}>Mode</th>
            <th style={thR}>Duration</th>
            <th style={thR}>% Orbit</th>
            <th style={thR}>Power</th>
            <th style={thR}>Energy</th>
            <th style={th}>Description</th>
          </tr>
        </thead>
        <tbody>
          {segments.map((seg, i) => (
            <tr key={i} style={{ borderBottom: '1px solid color-mix(in srgb, var(--text) 5%, transparent)' }}>
              <td style={td}>
                <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.3rem' }}>
                  <span style={{ width: 8, height: 8, borderRadius: '50%', background: seg.color, border: seg.color === 'var(--surface-2)' ? '1px solid var(--line)' : 'none' }} />
                  {seg.name}
                </span>
              </td>
              <td style={tdR}>{seg.duration_min.toFixed(1)} min</td>
              <td style={tdR}>{((seg.duration_min / totalMin) * 100).toFixed(0)}%</td>
              <td style={tdR}>{seg.power_w} W</td>
              <td style={tdR}>{(seg.power_w * seg.duration_min / 60).toFixed(2)} Wh</td>
              <td style={{ ...td, fontSize: fs.label, color: 'var(--text-3)' }}>{seg.description}</td>
            </tr>
          ))}
          <tr style={{ borderTop: '2px solid var(--line)', fontWeight: 700 }}>
            <td style={td}>Total</td>
            <td style={tdR}>{totalMin.toFixed(1)} min</td>
            <td style={tdR}>100%</td>
            <td style={tdR}></td>
            <td style={tdR}>{segments.reduce((s, seg) => s + seg.power_w * seg.duration_min / 60, 0).toFixed(2)} Wh</td>
            <td style={td}></td>
          </tr>
        </tbody>
      </table>

      <button className="btn" onClick={async () => { await apply(); setApplied(true); setTimeout(() => setApplied(false), 2000) }}
        style={{ marginTop: '0.5rem', width: '100%', background: applied ? 'var(--status-ok)' : 'var(--interactive)', fontSize: fs.label }}>
        {applied ? 'Applied — reconverging...' : 'Apply to Design'}
      </button>
    </div>
  )
}

const th: React.CSSProperties = { padding: '0.3rem 0.5rem', textAlign: 'left', fontSize: fs.label, color: 'var(--text-2)', textTransform: 'uppercase' }
const thR: React.CSSProperties = { ...th, textAlign: 'right' }
const td: React.CSSProperties = { padding: '0.25rem 0.5rem' }
const tdR: React.CSSProperties = { ...td, textAlign: 'right', fontFamily: 'monospace' }
