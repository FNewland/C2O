/**
 * Parameter register (December 2026): the study's one list of the values several disciplines
 * and tools share. One page: the master list with its filters, a plot that overlays the history
 * of the parameters ticked in the list, and the detail of the selected parameter (who may change
 * it, the request form, its requests, its history and its value log).
 *
 * The rule is the server's (services/parameter_register.py): anyone on the team raises a
 * request, the owning seat agrees, the systems engineer decides, the instructor can override.
 * This page only shows the buttons the server says this person may use.
 */
import { useMemo, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { useUIStore } from '../stores/uiStore'
import { DataTable, type Column } from '../components/ui/DataTable'
import { StatusBadge, Tag } from '../components/ui/StatusBadge'
import { NoData, Note, Panel } from '../components/ui/Panel'
import { askText } from '../components/ui/Dialog'
import { fmtDate } from '../i18n'
import { pick, seatLabel, useSeatStore } from '../seats/api'
import { SeatBanners } from '../seats/SeatLayer'
import { LanguageToggle } from '../i18n/LanguageToggle'
import {
  agreeRequest, decideRequest, downloadMissionValues, fmtValue, raiseRequest, sampleNow, setValue,
  useRegister, useRegisterDetail, useRegisterHistory, useRegisterRequests, withdrawRequest,
  type RegHistory, type RegParam, type RegRequest, type RegValue,
} from './api'
import { RegisterChart, type ChartMarker, type ChartSeries } from './RegisterChart'
import { seriesColor, seriesDash } from './series'
import './register.css'

const when = (iso: string | null | undefined) => iso ? fmtDate(iso, { dateStyle: 'medium', timeStyle: 'short' }) : ''

// English text is the i18n key
const CAUSE: Record<string, string> = {
  initial: 'first value', recompute: 'computed from the design', direct: 'set directly', request: 'request approved',
  override: 'instructor override', backfill: 'from a saved baseline', seed: 'example history',
}
// English text is the i18n key
const SOURCE: Record<string, string> = {
  key_number: 'computed', rollup: 'computed', context: 'computed', mass_properties: 'computed', envelope: 'computed',
  mission: 'mission definition', typed: 'typed here',
}
// English text is the i18n key
const STATE_TEXT: Record<RegRequest['state'] | 'decision', string> = {
  raised: 'Waiting for the owning seat', decision: 'Waiting for the decision',
  agreed: 'Owning seat agreed, waiting for the decision', objected: 'Owning seat objected',
  approved: 'Approved', rejected: 'Rejected', withdrawn: 'Withdrawn',
}
const STATE_STATUS: Record<RegRequest['state'], 'info' | 'ok' | 'caution' | 'alarm' | 'neutral'> = {
  raised: 'info', agreed: 'info', objected: 'caution', approved: 'ok', rejected: 'alarm', withdrawn: 'neutral',
}

function ValueText({ value, unit }: { value: RegValue; unit: string }) {
  const { t } = useTranslation()
  const s = fmtValue(value)
  if (s === null) return <NoData label={t('unknown', { context: 'value' })} />
  return <span className="reg-value">{s}{unit ? <span className="reg-unit"> {unit}</span> : null}</span>
}

function StatusCell({ p }: { p: RegParam }) {
  const { t } = useTranslation()
  if (!p.known) return <StatusBadge status="nodata">{t('No value yet')}</StatusBadge>
  if (p.status === 'baselined') {
    return <StatusBadge status="ok" title={p.baseline ? t('Baseline {{gate}}', { gate: p.baseline.gate.toUpperCase() }) : undefined}>{t('Baselined')}</StatusBadge>
  }
  return <StatusBadge status="info">{t('Working')}</StatusBadge>
}

/** Chart series and markers from a history answer (numeric parameters only). */
function chartData(h: RegHistory | undefined, lang: string, t: (k: string, o?: Record<string, unknown>) => string):
  { byUnit: Map<string, ChartSeries[]>; markers: ChartMarker[] } {
  const byUnit = new Map<string, ChartSeries[]>()
  for (const s of h?.series ?? []) {
    if (!s.numeric) continue
    const points = s.points.map(p => {
      const v = typeof p.value === 'number' ? p.value : null
      const who = p.by ? ` · ${p.by}` : ''
      return { t: Date.parse(p.ts), v, title: `${when(p.ts)}: ${fmtValue(v) ?? t('unknown', { context: 'value' })} ${s.unit}${who} · ${t(CAUSE[p.cause] ?? p.cause)}` }
    }).filter(p => Number.isFinite(p.t))
    if (!points.length) continue
    const list = byUnit.get(s.unit) ?? []
    list.push({ key: s.key, label: pick(s.name, lang), points })
    byUnit.set(s.unit, list)
  }
  const markers = (h?.markers ?? []).filter(m => m.ts).map(m => ({ t: Date.parse(m.ts as string), label: m.label, kind: m.kind }))
  return { byUnit, markers }
}

// ─── the page ────────────────────────────────────────────────────────────────

export function RegisterPage() {
  const { t, i18n } = useTranslation()
  const lang = i18n.language
  const studyId = useUIStore(s => s.studyId)
  const setRegister = useSeatStore(s => s.setRegister)
  const toast = useSeatStore(s => s.toast)
  const qc = useQueryClient()
  const q = useRegister(studyId)
  const [discipline, setDiscipline] = useState('all')
  const [owner, setOwner] = useState('all')
  const [status, setStatus] = useState('all')
  const [search, setSearch] = useState('')
  const [openOnly, setOpenOnly] = useState(false)
  const [selected, setSelected] = useState<string | null>(null)
  const [plotted, setPlotted] = useState<string[]>([])
  const [busy, setBusy] = useState(false)

  const params = useMemo(() => q.data?.parameters ?? [], [q.data])
  const shown = useMemo(() => {
    const needle = search.trim().toLowerCase()
    return params.filter(p =>
      (discipline === 'all' || p.discipline === discipline)
      && (owner === 'all' || p.owner_seat === owner)
      && (status === 'all' || (status === 'unknown' ? !p.known : p.known && p.status === status))
      && (!openOnly || p.open_requests > 0)
      && (!needle || p.key.toLowerCase().includes(needle) || pick(p.name, lang).toLowerCase().includes(needle)))
  }, [params, discipline, owner, status, search, openOnly, lang])
  const current = params.find(p => p.key === selected) ?? null

  const refresh = async () => {
    await Promise.all([
      qc.invalidateQueries({ queryKey: ['register'] }), qc.invalidateQueries({ queryKey: ['register-detail'] }),
      qc.invalidateQueries({ queryKey: ['register-history'] }), qc.invalidateQueries({ queryKey: ['register-requests'] }),
    ])
  }
  const run = async (fn: () => Promise<unknown>, ok?: string) => {
    setBusy(true)
    try { await fn(); if (ok) toast(ok, 'ok') } catch (e) { toast((e as Error).message, 'alarm') }
    setBusy(false)
    await refresh()
  }
  const togglePlot = (key: string) => setPlotted(list => list.includes(key) ? list.filter(k => k !== key) : [...list, key].slice(-6))

  const columns: Column<RegParam>[] = [
    { key: 'plot', header: <span title={t('Tick to add the parameter to the plot')}>{t('Plot')}</span>, center: true, width: 44,
      render: p => p.kind === 'text' ? null : (
        <input type="checkbox" checked={plotted.includes(p.key)} onChange={() => togglePlot(p.key)} onClick={e => e.stopPropagation()}
          aria-label={t('Plot {{name}}', { name: pick(p.name, lang) })} />
      ) },
    { key: 'name', header: t('Parameter'), sort: p => pick(p.name, lang),
      render: p => (
        <button type="button" className="reg-name" onClick={() => setSelected(p.key)} aria-pressed={selected === p.key}>
          <span>{pick(p.name, lang)}</span><span className="reg-key">{p.key}</span>
        </button>
      ) },
    { key: 'value', header: t('Value'), num: true, sort: p => typeof p.value === 'number' ? p.value : null,
      render: p => <ValueText value={p.value} unit={p.unit} /> },
    { key: 'status', header: t('Status'), sort: p => p.known ? p.status : 'zz', render: p => <StatusCell p={p} /> },
    { key: 'owner', header: t('Owning seat'), sort: p => pick(p.owner_label, lang),
      render: p => (
        <span className="reg-two">
          <span>{pick(p.owner_label, lang)}</span>
          <Tag title={pick(p.source_label, lang)}>{t(SOURCE[p.source] ?? p.source)}</Tag>
        </span>
      ) },
    { key: 'changed', header: t('Last change'), sort: p => p.last_change?.at ?? '',
      render: p => (
        <span className="reg-two">
          {p.last_change
            ? <span className="t-12 reg-nowrap" title={p.last_change.by ? t('Changed by {{name}}', { name: p.last_change.by }) : undefined}>{fmtDate(p.last_change.at)}</span>
            : <span className="c-3">—</span>}
          {p.open_requests > 0 && (
            <Tag accent>{t('{{count}} open requests', { count: p.open_requests, defaultValue_one: '{{count}} open request' })}</Tag>
          )}
        </span>
      ) },
    { key: 'tools', header: t('Read by'), width: 190, render: p => p.tools.length
      ? <span className="reg-tools">{p.tools.map(x => <Tag key={x} mono>{x}</Tag>)}</span> : <span className="c-3">—</span> },
  ]

  return (
    <div className="reg-page" role="region" aria-labelledby="reg-title">
      <header className="reg-head">
        <h1 id="reg-title" className="reg-title">{t('Parameter register')}</h1>
        <span className="grow" />
        <button type="button" className="c2o-btn c2o-btn--sm" disabled={busy || !studyId}
          onClick={() => run(async () => { await sampleNow(studyId!, true) }, t('Values recorded'))}
          title={t('Compute every value now, the data budget included, and record what changed')}>{t('Record the values now')}</button>
        <button type="button" className="c2o-btn c2o-btn--sm" disabled={!studyId || q.data?.me.member === false}
          onClick={() => run(() => downloadMissionValues(studyId!, 'json'))}
          title={t('The file the engineering tools site reads: load it there under Mission values')}>{t('Export mission values')}</button>
        <LanguageToggle />
        <button type="button" className="c2o-btn c2o-btn--sm c2o-btn--quiet" onClick={() => setRegister(false)}>{t('Close')}</button>
      </header>
      <SeatBanners />

      <div className="reg-body">
        <p className="reg-lead">
          {t('Each value here is set once. SpaceCDF computes most of them from the design; the others are changed by a request.')}{' '}
          {q.data ? pick(q.data.rule, lang) : ''}
        </p>
        {q.isError && <Note tone="alarm" role="alert">{(q.error as Error).message}</Note>}
        {q.data && (
          <p className="t-12 c-3">
            {t('{{known}} of {{total}} values known · {{computed}} computed by SpaceCDF · {{typed}} kept by the register', {
              known: q.data.counts.known, total: q.data.counts.total, computed: q.data.counts.computed, typed: q.data.counts.typed })}
            {' · '}
            {t('{{count}} open requests', { count: q.data.counts.open_requests, defaultValue_one: '{{count}} open request' })}
          </p>
        )}

        <div className="reg-filters" role="group" aria-label={t('Filter the list')}>
          <label className="c2o-field"><span className="c2o-field__label">{t('Discipline')}</span>
            <select className="c2o-select c2o-select--sm" value={discipline} onChange={e => setDiscipline(e.target.value)}>
              <option value="all">{t('All disciplines')}</option>
              {(q.data?.disciplines ?? []).map(d => <option key={d.id} value={d.id}>{pick(d.label, lang)}</option>)}
            </select></label>
          <label className="c2o-field"><span className="c2o-field__label">{t('Owning seat')}</span>
            <select className="c2o-select c2o-select--sm" value={owner} onChange={e => setOwner(e.target.value)}>
              <option value="all">{t('All seats')}</option>
              {(q.data?.seats ?? []).map(s => <option key={s.id} value={s.id}>{pick(s.label, lang)}</option>)}
            </select></label>
          <label className="c2o-field"><span className="c2o-field__label">{t('Status')}</span>
            <select className="c2o-select c2o-select--sm" value={status} onChange={e => setStatus(e.target.value)}>
              <option value="all">{t('Any status')}</option>
              <option value="working">{t('Working')}</option>
              <option value="baselined">{t('Baselined')}</option>
              <option value="unknown">{t('No value yet')}</option>
            </select></label>
          <label className="c2o-field"><span className="c2o-field__label">{t('Find')}</span>
            <input className="c2o-input c2o-input--sm" value={search} onChange={e => setSearch(e.target.value)}
              placeholder={t('name or key')} /></label>
          <label className="c2o-check t-12">
            <input type="checkbox" checked={openOnly} onChange={e => setOpenOnly(e.target.checked)} />
            {t('With open requests only')}
          </label>
        </div>

        <div className="reg-grid">
          <div className="reg-main">
            <DataTable<RegParam> dense columns={columns} rows={shown} rowKey={p => p.key} caption={t('Parameter register')}
              empty={q.isLoading ? t('Loading…') : t('No parameter matches the filters.')}
              isSelected={p => p.key === selected} onRowClick={p => setSelected(p.key)} />
            <OverlayPlot studyId={studyId} keys={plotted} params={params} onRemove={togglePlot} />
            <AllRequests studyId={studyId} onOpen={setSelected} run={run} />
          </div>
          <aside className="reg-side" aria-label={t('Selected parameter')}>
            {current
              ? <Detail key={current.key} studyId={studyId!} p={current} run={run} busy={busy} />
              : <Note>{t('Choose a parameter in the list to see who may change it, its requests and its history.')}</Note>}
          </aside>
        </div>
      </div>
    </div>
  )
}

// ─── the overlay plot ────────────────────────────────────────────────────────

function OverlayPlot({ studyId, keys, params, onRemove }: {
  studyId: string | null; keys: string[]; params: RegParam[]; onRemove: (key: string) => void
}) {
  const { t, i18n } = useTranslation()
  const lang = i18n.language
  const h = useRegisterHistory(studyId, keys)
  const now = h.dataUpdatedAt            // the value of each line holds until the moment the history was read
  const { byUnit, markers } = chartData(h.data, lang, t)
  const name = (key: string) => pick(params.find(p => p.key === key)?.name ?? null, lang) || key
  return (
    <Panel title={t('History of the ticked parameters')} level={2} className="reg-panel">
      {keys.length === 0 && (
        <Note>{t('Tick Plot beside one or more parameters to draw them against time, for example the mass and its limit, or the power generated and consumed.')}</Note>
      )}
      {keys.length > 0 && (
        <div className="reg-chips">
          {keys.map((k, i) => (
            <span key={k} className="reg-chip">
              <svg width="26" height="8" aria-hidden="true"><line x1="0" x2="26" y1="4" y2="4" stroke={seriesColor(i)} strokeWidth="2" strokeDasharray={seriesDash(i)} /></svg>
              {name(k)}
              <button type="button" className="c2o-btn c2o-btn--icon" aria-label={t('Remove {{name}} from the plot', { name: name(k) })} onClick={() => onRemove(k)}>×</button>
            </span>
          ))}
        </div>
      )}
      {keys.length > 0 && h.data && byUnit.size === 0 && <Note>{t('No recorded value to plot yet for these parameters.')}</Note>}
      {[...byUnit.entries()].map(([unit, series]) => {
        // colours follow the order of the chips, whichever chart a series lands in
        const ordered = keys.map(k => series.find(s => s.key === k) ?? { key: k, label: '', points: [] })
        return (
          <figure key={unit || 'none'} className="reg-figure">
            <RegisterChart series={ordered} markers={markers} unit={unit} now={now}
              label={t('History of {{names}} against time', { names: series.map(s => s.label).join(', ') })} />
            {byUnit.size > 1 && <figcaption className="t-12 c-3">{unit ? t('Values in {{unit}}', { unit }) : t('Values without unit')}</figcaption>}
          </figure>
        )
      })}
      {keys.length > 0 && byUnit.size > 0 && (
        <p className="t-12 c-3">{t('A value holds until the next one. Dashed vertical lines are review gates and baselines.')}</p>
      )}
    </Panel>
  )
}

// ─── requests ────────────────────────────────────────────────────────────────

type Run = (fn: () => Promise<unknown>, ok?: string) => Promise<void>

function RequestItem({ studyId, r, run, onOpen }: { studyId: string; r: RegRequest; run: Run; onOpen?: (key: string) => void }) {
  const { t, i18n } = useTranslation()
  const lang = i18n.language
  const stateText = STATE_TEXT[r.state === 'raised' && r.awaiting === 'decision' ? 'decision' : r.state]
  const reason = async (title: string, message: string) => askText(message, '', { title })
  return (
    <li className="reg-request">
      <div className="flex gap-2 ai-c wrap">
        {onOpen
          ? <button type="button" className="reg-link" onClick={() => onOpen(r.key)}>{pick(r.name, lang)}</button>
          : <strong>{pick(r.name, lang)}</strong>}
        <span className="reg-value"><ValueText value={r.was} unit={r.unit} /> → <ValueText value={r.proposed} unit={r.unit} /></span>
        <StatusBadge status={STATE_STATUS[r.state]}>{t(stateText, { context: 'request' })}</StatusBadge>
      </div>
      <p className="reg-request__reason">{r.reason}</p>
      <p className="t-12 c-3">
        {t('Raised by {{name}} ({{seat}}) on {{date}}', { name: r.raised_by || '—', seat: seatLabel(r.raised_seat, lang) || '—', date: when(r.raised_at) })}
      </p>
      {r.agreement && (
        <p className="t-12">
          {r.agreement.decision === 'agree'
            ? t('{{seat}} agreed ({{name}}, {{date}})', { seat: seatLabel(r.agreement.seat, lang), name: r.agreement.by, date: when(r.agreement.at) })
            : t('{{seat}} objected ({{name}}, {{date}})', { seat: seatLabel(r.agreement.seat, lang), name: r.agreement.by, date: when(r.agreement.at) })}
          {r.agreement.note ? `: ${r.agreement.note}` : ''}
        </p>
      )}
      {r.decision && (
        <p className="t-12">
          {r.state === 'approved'
            ? t('Approved by {{name}} ({{seat}}) on {{date}}', { name: r.decision.by, seat: seatLabel(r.decision.seat, lang), date: when(r.decision.at) })
            : t('Rejected by {{name}} ({{seat}}) on {{date}}', { name: r.decision.by, seat: seatLabel(r.decision.seat, lang), date: when(r.decision.at) })}
          {r.decision.override ? ` · ${t('instructor override')}` : ''}{r.decision.reason ? `: ${r.decision.reason}` : ''}
        </p>
      )}
      <div className="flex gap-1 wrap">
        {r.can_agree && (
          <>
            <button type="button" className="c2o-btn c2o-btn--sm" onClick={() => run(() => agreeRequest(studyId, r.id, 'agree', ''), t('Agreement recorded'))}>{t('Agree as the owning seat')}</button>
            <button type="button" className="c2o-btn c2o-btn--sm" onClick={() => run(async () => {
              const note = await reason(t('Object to the request'), t('Why does the owning seat object?'))
              if (note) await agreeRequest(studyId, r.id, 'object', note)
            })}>{t('Object')}</button>
          </>
        )}
        {r.can_decide && (
          <>
            <button type="button" className="c2o-btn c2o-btn--sm c2o-btn--primary" disabled={!r.can_approve}
              title={r.can_approve ? undefined : t('The owning seat must agree before the request can be approved')}
              onClick={() => run(async () => {
                const why = await reason(t('Approve the request'), t('Reason for the decision (kept in the log):'))
                if (why) await decideRequest(studyId, r.id, 'approve', why)
              }, t('Request approved: the value is set'))}>{t('Approve')}</button>
            <button type="button" className="c2o-btn c2o-btn--sm" onClick={() => run(async () => {
              const why = await reason(t('Reject the request'), t('Reason for the decision (kept in the log):'))
              if (why) await decideRequest(studyId, r.id, 'reject', why)
            })}>{t('Reject')}</button>
          </>
        )}
        {r.can_withdraw && (
          <button type="button" className="c2o-btn c2o-btn--sm c2o-btn--quiet" onClick={() => run(() => withdrawRequest(studyId, r.id))}>{t('Withdraw')}</button>
        )}
      </div>
    </li>
  )
}

function AllRequests({ studyId, onOpen, run }: { studyId: string | null; onOpen: (key: string) => void; run: Run }) {
  const { t } = useTranslation()
  const [status, setStatus] = useState('pending')
  const q = useRegisterRequests(studyId, status)
  const list = q.data?.requests ?? []
  return (
    <Panel title={t('Log of requests for change')} level={2} className="reg-panel"
      actions={
        <select className="c2o-select c2o-select--sm" value={status} onChange={e => setStatus(e.target.value)} aria-label={t('Which requests to show')}>
          <option value="pending">{t('Open requests')}</option>
          <option value="all">{t('All requests')}</option>
          <option value="accepted">{t('Approved', { context: 'request' })}</option>
          <option value="rejected">{t('Rejected', { context: 'request' })}</option>
          <option value="withdrawn">{t('Withdrawn', { context: 'request' })}</option>
        </select>
      }>
      {list.length === 0
        ? <p className="c-3">{status === 'pending' ? t('No open request.') : t('No request to show.')}</p>
        : <ul className="reg-requests">{list.map(r => <RequestItem key={r.id} studyId={studyId!} r={r} run={run} onOpen={onOpen} />)}</ul>}
    </Panel>
  )
}

// ─── one parameter ───────────────────────────────────────────────────────────

function ChangeForm({ studyId, p, run, busy }: { studyId: string; p: RegParam; run: Run; busy: boolean }) {
  const { t } = useTranslation()
  const [value, setVal] = useState('')
  const [why, setWhy] = useState('')
  const [direct, setDirect] = useState(false)
  if (!p.changeable) {
    return <Note>{t('SpaceCDF computes this value from the design. To change it, change what it is computed from: the equipment list, the modes or the mission definition.')}</Note>
  }
  if (!p.can_request && !p.can_set) {
    const text: Record<string, string> = {
      no_seat: t('Join a role in this study to raise a request.'), observer_read_only: t('Observers have read-only access.'),
      study_frozen: t('The instructor froze this study.'), anonymous: t('Sign in or enter a name first.'),
    }
    return <Note tone="caution">{text[p.cannot_request_reason] ?? t('You cannot raise a request in this study.')}</Note>
  }
  const reasonNeeded = !direct || p.seats_enabled
  const ready = value.trim() !== '' && (!reasonNeeded || why.trim().length >= 3)
  const submit = () => run(async () => {
    if (direct) await setValue(studyId, p.key, value.trim(), why.trim())
    else await raiseRequest(studyId, p.key, value.trim(), why.trim())
    setVal(''); setWhy('')
  }, direct ? t('Value set') : t('Request raised'))
  return (
    <form className="reg-form" onSubmit={e => { e.preventDefault(); if (ready && !busy) void submit() }}>
      <label className="c2o-field"><span className="c2o-field__label">
        {p.unit ? t('Proposed value ({{unit}})', { unit: p.unit }) : t('Proposed value')}</span>
        <input className="c2o-input c2o-input--num" value={value} onChange={e => setVal(e.target.value)}
          inputMode={p.kind === 'text' ? 'text' : 'decimal'} data-testid="reg-value" />
        {(p.min != null || p.max != null) && <span className="c2o-field__help">{t('Accepted range: {{min}} to {{max}}', { min: p.min ?? '−∞', max: p.max ?? '∞' })}</span>}
      </label>
      <label className="c2o-field"><span className="c2o-field__label">{direct ? t('Reason') : t('Why should the value change?')}</span>
        <textarea className="c2o-textarea" rows={3} value={why} onChange={e => setWhy(e.target.value)} data-testid="reg-reason" />
      </label>
      {p.can_set && (
        <label className="c2o-check t-12">
          <input type="checkbox" checked={direct} onChange={e => setDirect(e.target.checked)} />
          {p.seats_enabled ? t('Set the value now as the instructor, without a request (logged as an override)')
            : t('Set the value now, without a request (this study has no seats)')}
        </label>
      )}
      <div>
        <button type="submit" className="c2o-btn c2o-btn--sm c2o-btn--primary" disabled={!ready || busy}>
          {direct ? t('Set the value') : t('Raise the request')}
        </button>
      </div>
    </form>
  )
}

function Detail({ studyId, p, run, busy }: { studyId: string; p: RegParam; run: Run; busy: boolean }) {
  const { t, i18n } = useTranslation()
  const lang = i18n.language
  const q = useRegisterDetail(studyId, p.key)
  const d = q.data
  const now = q.dataUpdatedAt            // the line holds until the moment the history was read
  const { byUnit, markers } = chartData(d?.history, lang, t)
  const series = byUnit.get(p.unit) ?? []
  const open = (d?.requests ?? []).filter(r => ['raised', 'agreed', 'objected'].includes(r.state))
  const closed = (d?.requests ?? []).filter(r => !['raised', 'agreed', 'objected'].includes(r.state))
  return (
    <div className="stack gap-3">
      <div>
        <h2 className="reg-detail__title">{pick(p.name, lang)}</h2>
        <div className="reg-key">{p.key}</div>
        <div className="reg-detail__value"><ValueText value={p.value} unit={p.unit} /> <StatusCell p={p} /></div>
        {!p.fresh && <p className="t-12 c-3">{t('Last recorded value. Press Record the values now to compute it again.')}</p>}
        {p.baseline && p.status === 'working' && p.known && (
          <p className="t-12 c-3">{t('Changed since the {{gate}} baseline, where it was {{value}}.', {
            gate: p.baseline.gate.toUpperCase(), value: `${fmtValue(p.baseline.value) ?? t('unknown', { context: 'value' })} ${p.unit}`.trim() })}</p>
        )}
      </div>

      <dl className="reg-facts">
        <dt>{t('Where the value comes from')}</dt><dd>{pick(p.source_label, lang)}</dd>
        <dt>{t('Owning seat')}</dt><dd>{pick(p.owner_label, lang)}</dd>
        <dt>{t('Who may change it')}</dt>
        <dd>{p.changeable
          ? (p.seats_enabled
            ? t('Anyone on the team raises a request. {{owner}} agrees, {{decider}} decides. The instructor can override.', {
              owner: pick(p.owner_label, lang), decider: pick(p.deciding_label, lang) })
            : t('This study has no seats: anyone may set the value. With seats, {{owner}} agrees and {{decider}} decides.', {
              owner: pick(p.owner_label, lang), decider: pick(p.deciding_label, lang) }))
          : t('Nobody directly: it follows the design.')}</dd>
        <dt>{t('Read by')}</dt>
        <dd>{p.tools.length ? p.tools.map(x => <Tag key={x} mono>{x}</Tag>) : t('No tool field is bound to it yet')}</dd>
      </dl>

      <Panel title={t('Request a change')} level={3}>
        <ChangeForm studyId={studyId} p={p} run={run} busy={busy} />
      </Panel>

      {open.length > 0 && (
        <Panel title={t('Open requests')} level={3}>
          <ul className="reg-requests">{open.map(r => <RequestItem key={r.id} studyId={studyId} r={r} run={run} />)}</ul>
        </Panel>
      )}

      <Panel title={t('History')} level={3}>
        {q.isError && <Note tone="alarm" role="alert">{(q.error as Error).message}</Note>}
        {series.length > 0 && (
          <RegisterChart series={series} markers={markers} unit={p.unit} now={now} width={460} height={200}
            label={t('History of {{names}} against time', { names: pick(p.name, lang) })} />
        )}
        <div className="c2o-table-wrap">
          <table className="c2o-table c2o-table--dense">
            <caption className="sr-only">{t('Every value of {{name}}', { name: pick(p.name, lang) })}</caption>
            <thead><tr>
              <th scope="col">{t('Date')}</th><th scope="col" className="num">{t('Value')}</th>
              <th scope="col">{t('Changed by')}</th><th scope="col">{t('How')}</th>
            </tr></thead>
            <tbody>
              {(d?.values ?? []).map((v, i) => (
                <tr key={`${v.ts}-${i}`}>
                  <td className="t-12">{when(v.ts)}</td>
                  <td className="num"><ValueText value={v.value} unit={v.unit} /></td>
                  <td className="t-12">{v.by || '—'}{v.seat ? ` (${seatLabel(v.seat, lang) || v.seat})` : ''}</td>
                  <td className="t-12">
                    {t(CAUSE[v.cause] ?? v.cause)}
                    {v.request_title ? `: ${v.request_title}` : ''}
                    {v.with_request && !v.request_id ? ` · ${t('with a request on another parameter')}` : ''}
                    {v.note && !v.request_title ? ` · ${v.note}` : ''}
                    {v.baseline ? ` · ${t('after {{gate}}', { gate: v.baseline.label })}` : ''}
                  </td>
                </tr>
              ))}
              {d && d.values.length === 0 && <tr><td colSpan={4} className="c2o-table__empty">{t('No value recorded yet.')}</td></tr>}
            </tbody>
          </table>
        </div>
        {d && d.baselines.length > 0 && (
          <p className="t-12 c-3">
            {t('Baselines:')}{' '}
            {d.baselines.map(b => `${b.gate.toUpperCase()} ${fmtDate(b.ts)} (${fmtValue(b.value) ?? t('unknown', { context: 'value' })} ${p.unit})`.trim()).join(' · ')}
          </p>
        )}
      </Panel>

      {closed.length > 0 && (
        <Panel title={t('Earlier requests')} level={3}>
          <ul className="reg-requests">{closed.map(r => <RequestItem key={r.id} studyId={studyId} r={r} run={run} />)}</ul>
        </Panel>
      )}
    </div>
  )
}
