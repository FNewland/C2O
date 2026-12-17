/**
 * EquipmentBrowser — Browse and select components from the Knowledge Base.
 *
 * Shown at Level 3 (Equipment) in the BlocksPanel.
 * Fetches from GET /api/engineering/equipment/{domain}/search
 * Selecting a component creates a component element under the current focus.
 */
import { useState, useEffect } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { useUIStore } from '../stores/uiStore'
import { fs } from '../theme/tokens'
import { subsystemStyle } from '../theme/tokens'
import { RecordDecision } from '../logbook'

const API = '/api'

// English text is the i18n key
const DOMAIN_LABELS: Record<string, string> = {
  payload: 'Payload', power: 'Power (EPS)', aocs: 'AOCS', ttc: 'Comms (TTC)', thermal: 'Thermal',
  structure: 'Structure', propulsion: 'Propulsion', obc: 'OBC / C&DH', ground: 'Ground',
}

// English text is the i18n key: KB categories (component file stems) shown on each catalogue line
const CATEGORY_LABELS: Record<string, string> = {
  batteries: 'Batteries', solar_cells: 'Solar cells', solar_panels: 'Solar panels', eps_boards: 'EPS boards',
  reaction_wheels: 'Reaction wheels', star_trackers: 'Star trackers', sun_sensors: 'Sun sensors',
  magnetorquers: 'Magnetorquers', adcs_integrated: 'Integrated ADCS units',
  transponders: 'Transceivers', antennas: 'Antennas', gps_receivers: 'GNSS receivers', thrusters: 'Thrusters',
  cubesat_structures: 'Structures', deployers: 'Deployers', mechanical_hardware: 'Mechanical hardware',
  deorbit_devices: 'De-orbit devices (drag sails)', obcs: 'On-board computers', thermal_hardware: 'Thermal hardware',
  harnesses: 'Harnesses', payload_imagers: 'Imagers and cameras', payload_optics: 'Lenses and filters',
  payload_controllers: 'Payload controllers', ground_antennas: 'Ground antennas and positioners',
  ground_rf: 'Ground RF', ground_baseband: 'Baseband and modems', ground_software: 'Ground software',
  ground_timing: 'Time and frequency',
}
const categoryLabel = (t: (k: string) => string, cat: string) =>
  CATEGORY_LABELS[cat] ? t(CATEGORY_LABELS[cat]) : cat.replace(/_/g, ' ')

// How a catalogue part sits against the parts the study already holds (GET /studies/{id}/equipment/{domain}/fit).
type FitReason = { check: string; status: string; en: string; fr: string }
type Fit = { status: 'fits' | 'caution' | 'unknown' | 'conflict' | 'current'; mode: string; replaces?: { id: string; name: string } | null; reasons: FitReason[]; clears: FitReason[] }
// English text is the i18n key
const FIT_LABEL: Record<Fit['status'], string> = {
  fits: 'Fits', caution: 'Fits with a caution', unknown: 'Cannot tell', conflict: 'Conflict', current: 'In the design',
}
const FIT_STYLE: Record<Fit['status'], { bg: string; fg: string }> = {
  fits: { bg: 'rgba(16,185,129,0.15)', fg: 'var(--success)' },
  caution: { bg: 'rgba(245,158,11,0.15)', fg: 'var(--warning)' },
  unknown: { bg: 'var(--bg-card)', fg: 'var(--text-secondary)' },
  conflict: { bg: 'rgba(239,68,68,0.15)', fg: 'var(--danger)' },
  current: { bg: 'var(--bg-card)', fg: 'var(--text-primary)' },
}

const DOMAINS = [
  { id: 'payload', label: DOMAIN_LABELS.payload, color: subsystemStyle('payload').color },
  { id: 'power', label: DOMAIN_LABELS.power, color: subsystemStyle('power').color },
  { id: 'aocs', label: DOMAIN_LABELS.aocs, color: subsystemStyle('aocs').color },
  { id: 'ttc', label: DOMAIN_LABELS.ttc, color: subsystemStyle('ttc').color },
  { id: 'thermal', label: DOMAIN_LABELS.thermal, color: subsystemStyle('thermal').color },
  { id: 'structure', label: DOMAIN_LABELS.structure, color: subsystemStyle('structure').color },
  { id: 'propulsion', label: DOMAIN_LABELS.propulsion, color: subsystemStyle('propulsion').color },
  { id: 'obc', label: DOMAIN_LABELS.obc, color: subsystemStyle('obc').color },
  { id: 'ground', label: DOMAIN_LABELS.ground, color: subsystemStyle('ground').color },
]

export function EquipmentBrowser({ onClose }: { onClose?: () => void }) {
  const { t, i18n } = useTranslation()
  const lang: 'en' | 'fr' = (i18n.language || 'en').startsWith('fr') ? 'fr' : 'en'
  const [openFit, setOpenFit] = useState<string | null>(null)
  const studyId = useUIStore(s => s.studyId)
  const focusElementId = useUIStore(s => s.focusElementId)
  const [domain, setDomain] = useState('power')
  const [search, setSearch] = useState('')
  const qc = useQueryClient()

  // Auto-select domain from the focused parent element's subsystem_domain
  const allElements: any[] = qc.getQueryData(['elements', studyId]) || []
  const focusElement = allElements.find((e: any) => e.id === focusElementId)
  useEffect(() => {
    if (focusElement?.subsystem_domain) {
      const match = DOMAINS.find(d => d.id === focusElement.subsystem_domain)
      if (match) setDomain(match.id)
    }
  }, [focusElementId, focusElement?.subsystem_domain])

  const { data, isLoading } = useQuery({
    queryKey: ['kb-equipment', domain, studyId],
    queryFn: async () => {
      const url = studyId
        ? `${API}/engineering/equipment/${domain}/search?study_id=${studyId}`
        : `${API}/engineering/equipment/${domain}/search`
      const res = await fetch(url)
      if (!res.ok) return { domain, categories: {} }
      return res.json()
    },
  })

  // Each part tried against the parts already chosen. Read-only; absent for ground equipment and without a study.
  const { data: fitData } = useQuery({
    queryKey: ['kb-equipment-fit', domain, studyId],
    enabled: !!studyId && !domain.startsWith('ground'),
    queryFn: async () => {
      const res = await fetch(`${API}/studies/${studyId}/equipment/${domain}/fit`)
      if (!res.ok) return null
      return res.json()
    },
  })
  const fits: Record<string, Fit> = fitData?.items || {}

  const selectMutation = useMutation({
    mutationFn: async (component: any) => {
      if (!studyId || !focusElementId) return
      const res = await fetch(`${API}/elements/?study_id=${studyId}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: component.name || component.id || 'Component',
          element_type: 'component',
          parent_id: focusElementId,
          segment: 'space',
          subsystem_domain: domain,
          mass_kg: component.mass_kg ?? null,
          power_avg_w: component.power_w ?? component.power_avg_w ?? null,
          cost_recurring_keur: component.cost_keur ?? null,
          trl: component.trl ?? null,
          manufacturer: component.manufacturer ?? null,
          kb_component_id: component.id ?? null,
          quantity: 1,
        }),
      })
      if (!res.ok) throw new Error(await res.text())
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['elements', studyId] })
      qc.invalidateQueries({ queryKey: ['kb-equipment-fit'] })
    },
  })

  // Flatten categories into a list for display
  const allComponents: Array<{ category: string; component: any; fit_score: number; notes: string[] }> = []
  if (data?.categories) {
    for (const [cat, items] of Object.entries(data.categories)) {
      for (const item of items as any[]) {
        allComponents.push({ category: cat, ...item })
      }
    }
  }

  // Filter by search
  const filtered = search
    ? allComponents.filter(c => {
        const name = (c.component?.name || c.component?.id || '').toLowerCase()
        const mfr = (c.component?.manufacturer || '').toLowerCase()
        return name.includes(search.toLowerCase()) || mfr.includes(search.toLowerCase())
      })
    : allComponents

  const domainInfo = DOMAINS.find(d => d.id === domain)!

  return (
    <div className="py-2 px-4 t-12">
      <div className="flex ai-c gap-2 mb-2 wrap">
        <span className="w-600 t-12">{t('Equipment Catalog')}</span>
        <span className="grow" />
        <input
          value={search}
          onChange={e => setSearch(e.target.value)}
          placeholder={t('Search...')}
          style={{
            padding: '0.2rem 0.4rem', fontSize: fs.label, borderRadius: '3px', width: 140,
            background: 'var(--bg-primary)', border: '1px solid var(--border)', color: 'var(--text-primary)',
          }}
        />
        {onClose && (
          <button onClick={onClose} className="bg-none bd-0 c-2 cursor-p">×</button>
        )}
      </div>

      {/* Domain tabs */}
      <div className="flex gap-1 mb-2 wrap">
        {DOMAINS.map(d => (
          <button
            key={d.id}
            onClick={() => setDomain(d.id)}
            style={{
              padding: '0.2rem 0.5rem', fontSize: fs.label, borderRadius: '3px',
              background: domain === d.id ? d.color : 'var(--bg-card)',
              color: domain === d.id ? 'white' : 'var(--text-secondary)',
              border: 'none', cursor: 'pointer',
            }}
          >
            {t(d.label)}
          </button>
        ))}
      </div>

      {isLoading && <div className="c-2 py-2 px-0">{t('Loading components...')}</div>}

      {fitData && (
        <div className="c-2 mb-2">
          {t('Each part is tried against the parts already in the design (stack, header pins, data bus, supply). A part with a conflict can still be added and the conflict resolved later.')}
          {fitData.reason ? ` ${fitData.reason[lang]}` : ''}
        </div>
      )}

      {!focusElementId && (
        <div className="c-caution p-1 bg-caution rounded mb-2">
          {t('Drill into a subsystem first to add equipment to it.')}
        </div>
      )}

      {/* Component list */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.2rem', maxHeight: 300, overflow: 'auto' }}>
        {filtered.length === 0 && !isLoading && (
          <div className="c-2 py-2 px-0">{t('No components found.')}</div>
        )}
        {filtered.map((item, i) => {
          const c = item.component || {}
          const fit: Fit | undefined = c.id ? fits[c.id] : undefined
          const rowKey = `${item.category}-${c.id || c.name || i}`
          return (
            <div key={rowKey} className="py-1 px-2 rounded bg-2 bd">
            <div className="flex ai-c gap-2">
              {/* Category */}
              <span style={{
                fontSize: fs.label, padding: '0.05rem 0.2rem', borderRadius: '2px',
                background: `color-mix(in srgb, ${domainInfo.color} 13%, transparent)`, color: domainInfo.color,
                fontWeight: 600, flexShrink: 0, textTransform: 'uppercase',
              }}>
                {categoryLabel(t, item.category)}
              </span>

              {/* Name + manufacturer */}
              <div className="grow min0">
                <div className="w-500 t-12">{c.name || c.id}</div>
                {c.manufacturer && <div className="t-12 c-2">{c.manufacturer}</div>}
              </div>

              {/* Specs */}
              <div className="flex gap-2 t-12 c-2 shrink-0">
                {c.mass_kg != null && <span>{c.mass_kg} kg</span>}
                {(c.power_w || c.power_avg_w) != null && <span>{c.power_w || c.power_avg_w} W</span>}
                {c.cost_keur != null && <span>{c.cost_keur} kEUR</span>}
                {c.trl != null && <span>TRL{c.trl}</span>}
              </div>

              {/* Against the design now */}
              {fit && (
                <button
                  type="button"
                  onClick={() => setOpenFit(openFit === rowKey ? null : rowKey)}
                  aria-expanded={openFit === rowKey}
                  disabled={!fit.reasons.length && !fit.clears.length}
                  title={fit.reasons.map(r => r[lang]).join('\n') || undefined}
                  style={{
                    fontSize: fs.label, padding: '0.05rem 0.3rem', borderRadius: '2px', flexShrink: 0, fontWeight: 600,
                    background: FIT_STYLE[fit.status].bg, color: FIT_STYLE[fit.status].fg,
                    border: `1px solid ${FIT_STYLE[fit.status].fg}`, cursor: fit.reasons.length || fit.clears.length ? 'pointer' : 'default',
                  }}
                >
                  {t(FIT_LABEL[fit.status])}{fit.reasons.length ? ` (${fit.reasons.length})` : ''}
                </button>
              )}

              {/* Fit score */}
              {item.fit_score > 0 && (
                <span style={{
                  fontSize: fs.label, padding: '0.05rem 0.2rem', borderRadius: '2px', flexShrink: 0,
                  background: item.fit_score > 0.7 ? 'rgba(16,185,129,0.15)' : item.fit_score > 0.4 ? 'rgba(245,158,11,0.15)' : 'rgba(239,68,68,0.15)',
                  color: item.fit_score > 0.7 ? 'var(--success)' : item.fit_score > 0.4 ? 'var(--warning)' : 'var(--danger)',
                  fontWeight: 600,
                }}>
                  {(item.fit_score * 100).toFixed(0)}%
                </span>
              )}

              {/* Select button */}
              <button
                onClick={() => selectMutation.mutate(c)}
                disabled={!focusElementId || selectMutation.isPending}
                style={{
                  padding: '0.15rem 0.4rem', fontSize: fs.label, fontWeight: 600, borderRadius: '3px',
                  background: focusElementId ? 'var(--success)' : 'var(--border)',
                  color: 'white', border: 'none', cursor: focusElementId ? 'pointer' : 'not-allowed',
                  flexShrink: 0,
                }}
              >
                {fit?.status === 'conflict' ? t('+ Add anyway') : t('+ Add')}
              </button>
              <RecordDecision decision="D-3.4-EQUIPMENT" capture="equipment:add" label={t('Record')}
                context={{ element: focusElement?.name ?? null }}
                prefill={() => {
                  // The alternatives the browser showed in the same category, best fit first.
                  const peers = filtered.filter(x => x.category === item.category)
                    .sort((a, b) => (b.fit_score || 0) - (a.fit_score || 0)).slice(0, 8)
                  if (!peers.includes(item)) peers.push(item)
                  const vals = (x: any) => ({
                    ...(x.mass_kg != null ? { kg: x.mass_kg } : {}),
                    ...((x.power_w ?? x.power_avg_w) != null ? { W: x.power_w ?? x.power_avg_w } : {}),
                    ...(x.cost_keur != null ? { kEUR: x.cost_keur } : {}),
                    ...(x.trl != null ? { TRL: x.trl } : {}),
                  })
                  return {
                    subject: `${t(DOMAIN_LABELS[domain] ?? domain)}: ${categoryLabel(t, item.category)}`,
                    options: peers.map(p => ({
                      name: String(p.component?.name || p.component?.id),
                      summary: p.component?.manufacturer || undefined,
                      values: vals(p.component || {}),
                      ...(p.fit_score > 0 ? { score: p.fit_score } : {}),
                      chosen: p === item || undefined,
                    })),
                    criteria: [
                      { name: t('Mass'), direction: 'lower' as const }, { name: t('Power'), direction: 'lower' as const },
                      { name: t('Cost'), direction: 'lower' as const }, { name: 'TRL', direction: 'higher' as const },
                    ],
                    choice: String(c.name || c.id) + (c.manufacturer ? ` (${c.manufacturer})` : ''),
                    evidence: [
                      ...(c.mass_kg != null ? [{ label: t('Mass'), value: c.mass_kg, unit: 'kg' }] : []),
                      ...((c.power_w ?? c.power_avg_w) != null ? [{ label: t('Power'), value: c.power_w ?? c.power_avg_w, unit: 'W' }] : []),
                      ...(c.cost_keur != null ? [{ label: t('Cost'), value: c.cost_keur, unit: 'kEUR' }] : []),
                      ...(c.trl != null ? [{ label: 'TRL', value: c.trl }] : []),
                      ...(item.notes?.length ? [{ label: t('Fit notes'), value: item.notes.join('; ').slice(0, 200) }] : []),
                    ],
                  }
                }} />
            </div>
            {fit && openFit === rowKey && (
              <div className="t-12 mt-1" style={{ borderTop: '1px solid var(--border)', paddingTop: '0.25rem' }}>
                <div className="c-2">
                  {fit.mode === 'replace' && fit.replaces
                    ? t('Tried in place of {{name}}.', { name: fit.replaces.name })
                    : t('Tried as one more part.')}
                </div>
                <ul style={{ margin: '0.15rem 0 0', paddingLeft: '1.1rem' }}>
                  {fit.reasons.map((r, k) => (
                    <li key={`r${k}`}>
                      <span style={{ color: FIT_STYLE[(r.status as Fit['status'])]?.fg, fontWeight: 600 }}>{t(FIT_LABEL[(r.status as Fit['status'])] ?? r.status)}</span>
                      {': '}{r[lang]}
                    </li>
                  ))}
                  {fit.clears.map((r, k) => (
                    <li key={`c${k}`} className="c-2">{t('Would clear')}{': '}{r[lang]}</li>
                  ))}
                </ul>
              </div>
            )}
            </div>
          )
        })}
      </div>

      {/* Custom equipment form */}
      <CustomEquipmentForm
        studyId={studyId}
        focusElementId={focusElementId}
        domain={domain}
        onCreated={() => qc.invalidateQueries({ queryKey: ['elements', studyId] })}
      />
    </div>
  )
}

function CustomEquipmentForm({ studyId, focusElementId, domain, onCreated }: {
  studyId: string | null; focusElementId: string | null; domain: string; onCreated: () => void
}) {
  const { t } = useTranslation()
  const [expanded, setExpanded] = useState(false)
  const [name, setName] = useState('')
  const [mass, setMass] = useState('')
  const [power, setPower] = useState('')
  const [cost, setCost] = useState('')
  const [trl, setTrl] = useState('5')
  const [mfr, setMfr] = useState('')
  const [qty, setQty] = useState('1')

  const create = async () => {
    if (!studyId || !focusElementId || !name) return
    await fetch(`${API}/elements/?study_id=${studyId}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name,
        element_type: 'component',
        parent_id: focusElementId,
        segment: 'space',
        subsystem_domain: domain,
        mass_kg: mass ? parseFloat(mass) : null,
        power_avg_w: power ? parseFloat(power) : null,
        cost_recurring_keur: cost ? parseFloat(cost) : null,
        trl: trl ? parseInt(trl) : null,
        manufacturer: mfr || null,
        quantity: parseInt(qty) || 1,
      }),
    })
    setName(''); setMass(''); setPower(''); setCost(''); setMfr('')
    setExpanded(false)
    onCreated()
  }

  if (!expanded) {
    return (
      <button onClick={() => setExpanded(true)} className="mt-2 py-1 px-2 t-12 w-600 rounded bg-2 bd c-2 cursor-p w-full ta-l">
        {t('+ Define Custom Equipment')}
      </button>
    )
  }

  const inp: React.CSSProperties = {
    padding: '0.2rem 0.3rem', fontSize: fs.label, borderRadius: '3px',
    background: 'var(--bg-primary)', border: '1px solid var(--border)', color: 'var(--text-primary)',
  }

  return (
    <div style={{
      marginTop: '0.4rem', padding: '0.4rem', borderRadius: '4px',
      background: 'var(--bg-card)', border: '1px solid var(--accent)',
    }}>
      <div className="t-12 w-600 c-accent mb-1">
        {t('Custom Equipment')}
      </div>
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.3rem', marginBottom: '0.3rem' }}>
        <input value={name} onChange={e => setName(e.target.value)} placeholder={t('Name *')} style={{ ...inp, gridColumn: '1 / -1' }} autoFocus />
        <input value={mass} onChange={e => setMass(e.target.value)} placeholder={t('Mass (kg)')} type="number" step="0.01" style={inp} />
        <input value={power} onChange={e => setPower(e.target.value)} placeholder={t('Power (W)')} type="number" step="0.1" style={inp} />
        <input value={cost} onChange={e => setCost(e.target.value)} placeholder={t('Cost (kEUR)')} type="number" step="1" style={inp} />
        <input value={trl} onChange={e => setTrl(e.target.value)} placeholder={t('TRL (1-9)')} type="number" min="1" max="9" style={inp} />
        <input value={mfr} onChange={e => setMfr(e.target.value)} placeholder={t('Manufacturer')} style={inp} />
        <input value={qty} onChange={e => setQty(e.target.value)} placeholder={t('Qty')} type="number" min="1" style={inp} />
      </div>
      <div className="flex gap-1">
        <button onClick={create} disabled={!name || !focusElementId} style={{
          padding: '0.25rem 0.5rem', fontSize: fs.label, fontWeight: 600, borderRadius: '3px',
          background: 'var(--success)', color: 'white', border: 'none', cursor: 'pointer',
        }}>{t('Add')}</button>
        <button onClick={() => setExpanded(false)} className="py-1 px-2 t-12 rounded bg-1 c-2 bd-0 cursor-p">{t('Cancel')}</button>
      </div>
    </div>
  )
}
