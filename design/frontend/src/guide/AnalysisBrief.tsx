/**
 * What an analysis is for, what it reads and writes, and whether it may run (WP7, winter 2027).
 *
 *   purpose   one sentence
 *   inputs    each with the role that owns it, where it is edited, its value and its state:
 *             not there · there, nobody confirmed it · changed since it was confirmed ·
 *             defined by <name> (<role>) · default accepted by <name>
 *             The owner says "This is ours", or accepts the default the tool offers; accepting a
 *             default writes a decision entry in the person's logbook ("default accepted") and
 *             an open assumption in the study's register.
 *   outputs, the decision it informs, the book section
 *   options   "Compare a second option" makes one and opens the side-by-side comparison;
 *             "Use in a trade" carries the options with their results into a trade study.
 *
 * Run is offered when every required input is defined; until then no result is shown.
 */
import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { Button, Note, StatusBadge, type Status } from '../components/ui'
import { askConfirm, askText } from '../components/ui/Dialog'
import { useUIStore } from '../stores/uiStore'
import { useOptionStore } from '../stores/optionStore'
import { seatDef, seatLabel, useSeatStore } from '../seats/api'
import { useLogbookMutations } from '../logbook/api'
import { useGuideActions } from './api'
import { useGuide } from './useFacts'
import { ANALYSES, valueText, type AnalysisId, type GateLine, type InputState } from './gating'
import { pickText } from './content'
import { openTarget } from './open'
import { splitRoles } from './tasks'

// English text is the i18n key
const STATE_LABEL: Record<InputState, string> = {
  missing: 'not defined', unconfirmed: 'nobody has confirmed it', changed: 'changed since it was confirmed',
  defined: 'defined', default_accepted: 'default accepted',
}
const STATE_STATUS: Record<InputState, Status> = { missing: 'nodata', unconfirmed: 'caution', changed: 'caution', defined: 'ok', default_accepted: 'info' }

function when(iso: string | null | undefined, lang: string): string {
  if (!iso) return ''
  try { return new Date(iso).toLocaleDateString(lang.startsWith('fr') ? 'fr-FR' : 'en-CA', { day: 'numeric', month: 'short' }) } catch { return '' }
}

export function useAnalysisGate(id: AnalysisId) {
  const g = useGuide()
  return { gate: g.gates[id], ready: g.ready }
}

/** "3 of 5 inputs defined" for a row of the analyses list. */
export function GateSummary({ id }: { id: AnalysisId }) {
  const { t } = useTranslation()
  const { gate, ready } = useAnalysisGate(id)
  if (!ready) return null
  const req = gate.lines.filter(l => l.required)
  const ok = req.filter(l => l.state === 'defined' || l.state === 'default_accepted').length
  return (
    <StatusBadge status={gate.canRun ? 'ok' : 'nodata'}>
      {t('inputs defined: {{n}} of {{of}}', { n: ok, of: req.length })}
    </StatusBadge>
  )
}

export function AnalysisBrief({ id, onCompare }: { id: AnalysisId; onCompare?: () => void }) {
  const { t, i18n } = useTranslation()
  const lang = i18n.language
  const spec = ANALYSES[id]
  const g = useGuide()
  const gate = g.gates[id]
  return (
    <div className="c2o-brief" data-testid={`brief-${id}`}>
      <div className="c2o-brief__grid">
        <div>
          <h4>{t('What it is for')}</h4>
          <p>{pickText(spec.purpose, lang)}</p>
        </div>
        <div>
          <h4>{t('What it produces')}</h4>
          <ul>{spec.outputs.map((o, i) => <li key={i}>{pickText(o, lang)}</li>)}</ul>
        </div>
      </div>
      <div>
        <h4>{t('What it reads')}</h4>
        <ul className="c2o-inputs">
          {gate.lines.map(l => <InputLine key={l.key} line={l} analysis={id} />)}
        </ul>
      </div>
      <div className="c2o-brief__grid">
        <div>
          <h4>{t('The decision it informs')}</h4>
          <p>{pickText(spec.informs, lang)} <span className="t-12 c-3 mono">{spec.decisions.join(' · ')}</span></p>
        </div>
        <div>
          <h4>{t('Read more')}</h4>
          <p className="t-12 c-2">{t('Book: Concurrent Spacecraft Design {{sections}}', { sections: spec.book })}</p>
        </div>
      </div>
      <div className="c2o-brief__gate" role="status">
        {gate.canRun
          ? <StatusBadge status="ok">{t('Every required input is defined: the analysis can run.')}</StatusBadge>
          : <StatusBadge status="nodata">{t('{{n}} required inputs are not defined yet. The analysis waits for them and shows no result.', { n: gate.blocking.length, defaultValue_one: '{{n}} required input is not defined yet. The analysis waits for it and shows no result.', count: gate.blocking.length })}</StatusBadge>}
      </div>
      <OptionsBar id={id} canRun={gate.canRun} onCompare={onCompare} />
    </div>
  )
}

function InputLine({ line, analysis }: { line: GateLine; analysis: AnalysisId }) {
  const { t, i18n } = useTranslation()
  const lang = i18n.language
  const { ackInput, clearInput } = useGuideActions()
  const { add } = useLogbookMutations()
  const toast = useSeatStore(s => s.toast)
  const team = useSeatStore(s => s.team)
  const studyId = useUIStore(s => s.studyId)
  const [busy, setBusy] = useState(false)
  const def = line.def
  const label = pickText(def.label, lang)
  const active = team?.enabled ? team.me?.active ?? null : null
  const mine = splitRoles([active])
  const solo = !!team && !team.enabled
  const iOwn = solo || !!team?.me?.instructor || def.owners.some(o => mine.includes(o)) || mine.some(r => ['team_leader', 'systems_engineer'].includes(r))
  const owners = def.owners.map(o => seatLabel(o, lang)).join(', ')
  const value = valueText(line.key, line.value)
  const ack = line.ack
  const done = line.state === 'defined' || line.state === 'default_accepted'

  const confirm = async () => {
    setBusy(true)
    try { await ackInput(line.key, 'defined', line.value, label) } catch (e) { toast((e as Error).message, 'alarm') } finally { setBusy(false) }
  }
  const acceptDefault = async () => {
    const what = value || pickText(def.fallback, lang)
    const ok = await askConfirm(
      t('Accept “{{value}}” as the default for {{input}}? It is recorded in your logbook as a decision marked “default accepted” and listed as an open assumption of the study, to be replaced by a value of your own.', { value: what, input: label }),
      { title: t('Accept the default'), confirmLabel: t('Accept and log') })
    if (!ok) return
    setBusy(true)
    try {
      await ackInput(line.key, 'default_accepted', line.value, label)
      await add({ kind: 'decision', context: { ...(studyId ? { study_id: studyId } : {}), decision: 'default accepted', tab: 'analyses' },
        text: t('Default accepted: {{input}} = {{value}}. Used by {{analysis}}. To be replaced by a value the team has reasoned.', { input: label, value: what, analysis: analysis.replace(/_/g, ' ') }) })
      // the study's assumption register (the Customer role cannot write there: the logbook entry stands alone)
      if (!active || seatDef(active)?.kind !== 'customer') {
        await fetch(`/api/studies/${encodeURIComponent(studyId ?? '')}/assumptions`, {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ statement: `Default accepted: ${def.label.en} = ${what}`, source: 'default accepted', basis: 'default',
            owner_seat: def.owners[0], due_gate: 'pdr', affects: [{ kind: 'field', ref: line.key, label: def.label.en }],
            replace_with: 'A value the owning role has reasoned and confirmed' }),
        }).catch(() => { /* the logbook entry is the record */ })
      }
      toast(t('Default accepted and logged.'), 'ok')
    } catch (e) { toast((e as Error).message, 'alarm') } finally { setBusy(false) }
  }

  return (
    <li data-input={line.key} data-state={line.state}>
      <div>
        <div className="c2o-inputs__name">{label}{!line.required && <span className="t-12 c-3 w-400"> · {t('optional')}</span>}</div>
        <div className="c2o-inputs__meta">
          <StatusBadge status={STATE_STATUS[line.state]}>{t(STATE_LABEL[line.state])}</StatusBadge>
          {value && <span className="mono">{value}</span>}
          {!value && line.state === 'default_accepted' && def.fallback && <span>{pickText(def.fallback, lang)}</span>}
          <span>{t('Owner: {{roles}}', { roles: owners })}</span>
          {done && ack?.by && <span>{t('{{name}} ({{role}}), {{date}}', { name: ack.by, role: seatLabel(ack.role || '', lang) || t('no role'), date: when(ack.at, lang) })}</span>}
          {line.state === 'changed' && ack?.by && <span>{t('was confirmed by {{name}} as {{value}}', { name: ack.by, value: valueText(line.key, ack.value) || '—' })}</span>}
        </div>
      </div>
      <div className="c2o-inputs__acts">
        <Button size="sm" variant="quiet" onClick={() => void openTarget({ level: def.where.level, panel: def.where.panel, section: def.where.section })}
          title={pickText(def.where.label, lang)}>{line.state === 'missing' ? t('Define it') : t('Edit')}</Button>
        {!done && iOwn && (line.state === 'unconfirmed' || line.state === 'changed') && (
          <Button size="sm" variant="primary" busy={busy} onClick={() => void confirm()} data-testid={`confirm-${line.key}`}>{t('This is ours')}</Button>
        )}
        {!done && iOwn && line.canOfferDefault && (
          <Button size="sm" busy={busy} onClick={() => void acceptDefault()} data-testid={`default-${line.key}`}>{t('Accept the default')}</Button>
        )}
        {!done && !iOwn && <span className="t-12 c-3">{t('Ask {{roles}}', { roles: owners })}</span>}
        {done && iOwn && <Button size="sm" variant="quiet" onClick={() => void clearInput(line.key).catch(e => toast((e as Error).message, 'alarm'))}>{t('Undo')}</Button>}
      </div>
    </li>
  )
}

// ─── a second option, compared, into a trade ─────────────────────────────────

function OptionsBar({ id, canRun, onCompare }: { id: AnalysisId; canRun: boolean; onCompare?: () => void }) {
  const { t } = useTranslation()
  const studyId = useUIStore(s => s.studyId)
  const qc = useQueryClient()
  const toast = useSeatStore(s => s.toast)
  const setActive = useOptionStore(s => s.setActiveOption)
  const activeId = useOptionStore(s => (studyId ? s.activeByStudy[studyId] ?? null : null))
  const [busy, setBusy] = useState(false)
  const { data: options = [] } = useQuery<any[]>({
    queryKey: ['options', studyId], queryFn: () => fetch(`/api/studies/${studyId}/options`).then(r => (r.ok ? r.json() : [])), enabled: !!studyId,
  })
  const live = options.filter(o => !o.deleted_at)
  const others = live.filter(o => !o.is_baseline)
  const base = live.find(o => o.is_baseline)
  const active = live.find(o => o.id === activeId) ?? base

  const make = async () => {
    if (!studyId || !base) return
    const n = others.length + 2
    const name = await askText(t('Name the option. Then change one value in it and run the analysis again.'), t('Option {{n}}', { n }), { title: t('Compare another option') })
    if (!name?.trim()) return
    setBusy(true)
    try {
      const res = await fetch(`/api/options/${encodeURIComponent((active ?? base).id)}/branch`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name: name.trim() }) })
      if (!res.ok) throw new Error(String(res.status))
      const opt = await res.json()
      setActive(studyId, opt.id)
      for (const k of ['options', 'analyses', 'conflicts', 'element-parameters', 'study-parameters']) void qc.invalidateQueries({ queryKey: [k] })
      toast(t('You are now working in “{{name}}”. Change one value, run again, then compare.', { name: name.trim() }), 'info')
      onCompare?.()
    } catch (e) { toast(t('The option could not be made ({{msg}}).', { msg: (e as Error).message }), 'alarm') } finally { setBusy(false) }
  }

  const toTrade = async () => {
    if (!studyId) return
    setBusy(true)
    try {
      const rows = await Promise.all(live.map(async (o, i) => {
        const q = o.is_baseline ? '' : `?option_id=${encodeURIComponent(o.id)}`
        const runs: any[] = await fetch(`/api/studies/${studyId}/analyses${q}`).then(r => (r.ok ? r.json() : []))
        const run = runs.filter(r => r.analysis === id && r.status === 'ok').sort((a, b) => String(b.finished_at).localeCompare(String(a.finished_at)))[0]
        const metrics: Record<string, number> = {}
        for (const [k, v] of Object.entries(run?.summary ?? {})) if (typeof v === 'number' && Number.isFinite(v) && Object.keys(metrics).length < 8 && !/_at_s$|samples|duration|orbits$/.test(k)) metrics[k] = Math.round(v * 1000) / 1000
        return { id: String.fromCharCode(65 + i), label: o.is_baseline ? t('Baseline') : String(o.name), metrics, ran: !!run }
      }))
      if (rows.some(r => !r.ran)) { toast(t('Run the analysis in every option first: {{names}} has no result.', { names: rows.filter(r => !r.ran).map(r => r.label).join(', ') }), 'caution'); return }
      const res = await fetch(`/api/studies/${studyId}/trades/from-tool`, { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ tool: 'other', title: t('{{analysis}}: options compared', { analysis: t(ANALYSIS_NAME[id]) }), level: 'subsystem',
          seat: splitRoles([useSeatStore.getState().team?.me?.active])[0] ?? '', options: rows.map(({ ran: _ran, ...r }) => r) }) })
      if (!res.ok) throw new Error(String(res.status))
      const it = await res.json()
      void qc.invalidateQueries({ queryKey: ['trades', studyId] })
      toast(t('Trade {{id}} made from the options. Write the criteria and weights, then decide.', { id: it.id }), 'ok')
      void openTarget({ level: useUIStore.getState().currentLevel, panel: 'decide', section: 'trades' })
    } catch (e) { toast(t('The trade could not be made ({{msg}}).', { msg: (e as Error).message }), 'alarm') } finally { setBusy(false) }
  }

  return (
    <div className="c2o-brief__compare">
      <span className="w-600">{t('Options')}</span>
      <label className="row gap-1 ai-c">
        <span className="t-12 c-2">{t('Working in')}</span>
        <select className="c2o-select c2o-select--sm" aria-label={t('Option you are working in')} value={active?.id ?? ''}
          onChange={e => { const o = live.find(x => x.id === e.target.value); if (studyId) setActive(studyId, !o || o.is_baseline ? null : o.id); void qc.invalidateQueries({ queryKey: ['analyses'] }) }}>
          {live.map(o => <option key={o.id} value={o.id}>{o.is_baseline ? t('Baseline') : o.name}</option>)}
        </select>
      </label>
      <Button size="sm" busy={busy} onClick={() => void make()} data-testid={`second-option-${id}`}
        disabledReason={!canRun ? t('Define the inputs and run the analysis once before making another option') : undefined}>
        {others.length === 0 ? t('Compare a second option') : t('Compare another option')}
      </Button>
      {others.length > 0 && <Button size="sm" onClick={onCompare}>{t('Side by side')}</Button>}
      {others.length > 0 && <Button size="sm" busy={busy} onClick={() => void toTrade()} data-testid={`to-trade-${id}`}>{t('Use in a trade')}</Button>}
    </div>
  )
}

// English text is the i18n key
const ANALYSIS_NAME: Record<AnalysisId, string> = {
  design_loop: 'Design loop', mission_simulation: 'Mission simulation', ground_segment: 'Ground segment',
  physics: 'Physics (mass / AOCS / thermal)', vv: 'V&V', fmeca: 'FMECA',
}

/** Shown in place of results while the gate is closed. */
export function ResultsWithheld({ id }: { id: AnalysisId }) {
  const { t, i18n } = useTranslation()
  const { gate } = useAnalysisGate(id)
  return (
    <Note tone="info" role="status">
      {t('No result is shown yet. These inputs have to be defined by the team first:')}{' '}
      {gate.blocking.map(l => `${pickText(l.def.label, i18n.language)} (${l.def.owners.map(o => seatLabel(o, i18n.language)).join(', ')})`).join('; ')}.
    </Note>
  )
}
