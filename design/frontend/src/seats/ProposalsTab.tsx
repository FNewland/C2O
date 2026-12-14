/**
 * Proposals (WP6, winter 2027): a person in a role writes a proposed change to a parameter, a
 * requirement or one of the mission choices, with the reason, evidence and the roles asked to
 * comment. The affected roles comment; the owning role (or Systems, or the instructor) accepts,
 * rejects or counter-proposes, always with a reason. Accepted proposals change the design and,
 * like every review, go into the decision log.
 */
import { carriesSpacecraftResources } from '../workbench/budgetLevels'
import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { useUIStore } from '../stores/uiStore'
import { StatusBadge, Tag } from '../components/ui/StatusBadge'
import { Button } from '../components/ui'
import { fmtDate } from '../i18n'
import { api, pick, post, seatLabel, useSeatStore, LEVEL_LABELS, type Level, type Proposal } from './api'
import { useMissionChoices } from '../workbench/missionChoices'

const enc = encodeURIComponent
// English text is the i18n key: element fields a parameter proposal may change
const FIELDS: Record<string, string> = {
  mass_kg: 'Mass (kg)', power_avg_w: 'Average power (W)', power_peak_w: 'Peak power (W)', volume_cm3: 'Volume (cm³)',
  cost_recurring_keur: 'Recurring cost (k€)', trl: 'TRL',
}
// English text is the i18n key
const STATUS: Record<string, string> = { pending: 'Open', accepted: 'Accepted', rejected: 'Rejected', withdrawn: 'Withdrawn', countered: 'Counter-proposed' }

interface Row { id: string; name?: string; code?: string; text?: string; children?: Row[] }

function fmt(d: Record<string, unknown>): string {
  return Object.entries(d || {}).filter(([k]) => !k.startsWith('_')).map(([k, v]) => `${k} = ${typeof v === 'object' ? JSON.stringify(v) : String(v)}`).join(', ') || '—'
}

export function ProposalsTab() {
  const { t } = useTranslation()
  const studyId = useUIStore(s => s.studyId)
  const team = useSeatStore(s => s.team)
  const [status, setStatus] = useState('pending')
  const [atLevel, setAtLevel] = useState(true)
  const [writing, setWriting] = useState(false)
  const level = team?.level?.current
  const base = `/api/studies/${enc(studyId!)}/team/proposals`
  const qs = new URLSearchParams({ status, source: 'proposal' })
  const q = useQuery<{ proposals: Proposal[] }>({ queryKey: ['seat-proposals', studyId, status],
    queryFn: () => api(`${base}?${qs}`), enabled: !!studyId, refetchInterval: 10_000 })
  // At the level in work, plus my own proposals and those waiting for my review at any level
  const shown = (q.data?.proposals ?? []).filter(p => !atLevel || !level || !p.level || p.level === level
    || p.by_person === team?.me?.id || p.can_review)
  const canWrite = !!team?.me?.instructor || (team?.me?.held ?? []).some(s => s !== 'observer') || !team?.enabled
  return (
    <div className="stack gap-3">
      <div className="flex gap-2 ai-e wrap">
        <label className="c2o-field"><span className="c2o-field__label">{t('Show')}</span>
          <select className="c2o-select c2o-select--sm" value={status} onChange={e => setStatus(e.target.value)}>
            <option value="pending">{t('Open proposals')}</option>
            <option value="all">{t('All proposals')}</option>
          </select></label>
        {level && (
          <label className="c2o-check t-12">
            <input type="checkbox" checked={atLevel} onChange={e => setAtLevel(e.target.checked)} />
            {t('Only at the level in work ({{level}}), mine and those for me to review', { level: t(LEVEL_LABELS[level as Level]) })}
          </label>
        )}
        <span className="grow" />
        {canWrite && <button type="button" className="c2o-btn c2o-btn--sm c2o-btn--primary" aria-expanded={writing}
          data-testid="write-proposal" onClick={() => setWriting(!writing)}>{t('Write a proposal')}</button>}
      </div>
      {writing && <ProposalForm onDone={() => setWriting(false)} />}
      {shown.length === 0
        ? <p className="t-12 c-3 m-0">{t('No proposals here yet.')}</p>
        : <ul className="list-reset stack gap-2">{shown.map(p => <ProposalItem key={p.id} p={p} />)}</ul>}
    </div>
  )
}

function ProposalForm({ onDone }: { onDone: () => void }) {
  const { t, i18n } = useTranslation()
  const studyId = useUIStore(s => s.studyId)
  const team = useSeatStore(s => s.team)
  const toast = useSeatStore(s => s.toast)
  const qc = useQueryClient()
  const choices = useMissionChoices()
  const [type, setType] = useState<'parameter' | 'requirement' | 'choice'>('parameter')
  const [elementId, setElementId] = useState('')
  const [field, setField] = useState('mass_kg')
  const [value, setValue] = useState('')
  const [reqId, setReqId] = useState('')
  const [reqText, setReqText] = useState('')
  const [choiceKey, setChoiceKey] = useState('orbit_type')
  const [title, setTitle] = useState('')
  const [rationale, setRationale] = useState('')
  const [evLabel, setEvLabel] = useState('')
  const [evUrl, setEvUrl] = useState('')
  const [affected, setAffected] = useState<string[]>([])
  const [busy, setBusy] = useState(false)
  const els = useQuery<Row[]>({ queryKey: ['elements', studyId], queryFn: () => api(`/api/studies/${enc(studyId!)}/elements`), enabled: type === 'parameter' })
  const reqs = useQuery<Row[]>({ queryKey: ['proposal-reqs', studyId], enabled: type === 'requirement',
    queryFn: async () => {
      const tree = await api<Row | Row[]>(`/api/requirements/tree?study_id=${enc(studyId!)}`).catch(() => [] as Row[])
      const out: Row[] = []
      const walk = (n: Row | Row[]) => { for (const x of (Array.isArray(n) ? n : [n])) { if (x?.id) out.push(x); if (x?.children) walk(x.children) } }
      walk(tree)
      return out
    } })
  const lang: 'en' | 'fr' = i18n.language.startsWith('fr') ? 'fr' : 'en'
  const choice = choices?.choices.find(c => c.key === choiceKey)
  const target = type === 'parameter' ? { element_id: elementId, field, value: Number(String(value).replace(',', '.')) }
    : type === 'requirement' ? (reqId ? { requirement_id: reqId, changes: { text: reqText } } : { requirement: { text: reqText, level: team?.level?.current || 'mission' } })
      : { key: choiceKey, value }
  const ready = title.trim().length >= 3 && rationale.trim().length >= 3 && (
    type === 'parameter' ? !!elementId && value !== '' && Number.isFinite(Number(String(value).replace(',', '.')))
      : type === 'requirement' ? reqText.trim().length > 0 : !!value)
  // what still stops the send, in the order of the form
  const missingReason = type === 'parameter' && !elementId ? t('Choose a block first')
    : type === 'parameter' && !(value !== '' && Number.isFinite(Number(String(value).replace(',', '.')))) ? t('Enter the proposed value as a number')
      : type === 'requirement' && !reqText.trim() ? t('Write the proposed text')
        : type === 'choice' && !value ? t('Choose the proposed option')
          : title.trim().length < 3 ? t('Give the proposal a title (3 characters or more)')
            : rationale.trim().length < 3 ? t('Say why (3 characters or more)') : undefined
  const send = async () => {
    setBusy(true)
    try {
      await post(`/api/studies/${enc(studyId!)}/team/proposals`, {
        target_type: type, target, title: title.trim(), rationale: rationale.trim(), affected_roles: affected,
        evidence: evLabel || evUrl ? [{ label: evLabel, value: '', url: evUrl }] : [],
      })
      toast(t('Proposal sent to the owning role'), 'ok')
      await qc.invalidateQueries({ queryKey: ['seat-proposals'] })
      onDone()
    } catch (e) { toast((e as Error).message, 'alarm') } finally { setBusy(false) }
  }
  return (
    <form className="c2o-card stack gap-2" aria-labelledby="prop-form-h" onSubmit={e => { e.preventDefault(); if (ready) void send() }}>
      <h3 id="prop-form-h" className="c2o-logbook__h">{t('Write a proposal')}</h3>
      <fieldset className="c2o-wfield">
        <legend className="c2o-wfield__label">{t('What it changes')}</legend>
        <div className="flex gap-2 wrap">
          {(['parameter', 'requirement', 'choice'] as const).map(k => (
            <label key={k} className="c2o-check t-12"><input type="radio" name="ptype" checked={type === k} onChange={() => { setType(k); setValue('') }} />
              {k === 'parameter' ? t('A value of a block') : k === 'requirement' ? t('A requirement') : t('A mission choice')}</label>
          ))}
        </div>
      </fieldset>
      {type === 'parameter' && (
        <div className="flex gap-2 wrap ai-e">
          <label className="c2o-field"><span className="c2o-field__label">{t('Block', { context: 'element' })}</span>
            <select className="c2o-select" value={elementId} onChange={e => setElementId(e.target.value)} data-testid="proposal-element">
              <option value="">{t('Choose…')}</option>
              {(els.data ?? []).filter(e => (e as Row & { element_type?: string }).element_type !== 'mode')
                // mass, power and volume are spacecraft resources: space segment and below only
                .filter(e => carriesSpacecraftResources(e as never, (els.data ?? []) as never))
                .map(e => <option key={e.id} value={e.id}>{e.name}</option>)}
            </select>
            <span className="t-12 c-3">{t('Mass, power and volume belong to the space segment and the levels below it.')}</span></label>
          <label className="c2o-field"><span className="c2o-field__label">{t('Value')}</span>
            <select className="c2o-select" value={field} onChange={e => setField(e.target.value)}>
              {Object.entries(FIELDS).map(([k, l]) => <option key={k} value={k}>{t(l)}</option>)}
            </select></label>
          <label className="c2o-field"><span className="c2o-field__label">{t('Proposed value')}</span>
            <input className="c2o-input c2o-w-num" inputMode="decimal" value={value} onChange={e => setValue(e.target.value)} data-testid="proposal-value" /></label>
        </div>
      )}
      {type === 'requirement' && (
        <div className="stack gap-1">
          <label className="c2o-field"><span className="c2o-field__label">{t('Requirement')}</span>
            <select className="c2o-select" value={reqId} onChange={e => { setReqId(e.target.value); setReqText((reqs.data ?? []).find(r => r.id === e.target.value)?.text ?? '') }}>
              <option value="">{t('A new requirement')}</option>
              {(reqs.data ?? []).map(r => <option key={r.id} value={r.id}>{r.code} {String(r.text).slice(0, 60)}</option>)}
            </select></label>
          <label className="c2o-field"><span className="c2o-field__label">{t('Proposed text')}</span>
            <textarea className="c2o-textarea" rows={2} value={reqText} onChange={e => setReqText(e.target.value)} /></label>
        </div>
      )}
      {type === 'choice' && choices && (
        <div className="flex gap-2 wrap ai-e">
          <label className="c2o-field"><span className="c2o-field__label">{t('Choice')}</span>
            <select className="c2o-select" value={choiceKey} onChange={e => { setChoiceKey(e.target.value); setValue('') }}>
              {choices.choices.map(c => <option key={c.key} value={c.key}>{c.label[lang]}</option>)}
            </select></label>
          <label className="c2o-field"><span className="c2o-field__label">{t('Proposed option')}</span>
            <select className="c2o-select" value={value} onChange={e => setValue(e.target.value)}>
              <option value="">{t('Choose…')}</option>
              {(choice?.options ?? []).map(o => <option key={o.value} value={o.value}>{o.label[lang]}</option>)}
            </select></label>
        </div>
      )}
      <label className="c2o-field"><span className="c2o-field__label">{t('Title')}</span>
        <input className="c2o-input" value={title} onChange={e => setTitle(e.target.value)} data-testid="proposal-title" /></label>
      <label className="c2o-field"><span className="c2o-field__label">{t('Why (rationale)')}</span>
        <textarea className="c2o-textarea" rows={3} value={rationale} onChange={e => setRationale(e.target.value)} data-testid="proposal-rationale" /></label>
      <div className="flex gap-2 wrap">
        <label className="c2o-field grow"><span className="c2o-field__label">{t('Evidence')}</span>
          <input className="c2o-input" value={evLabel} onChange={e => setEvLabel(e.target.value)} placeholder={t('e.g. link budget, 6 W in transmit')} /></label>
        <label className="c2o-field grow"><span className="c2o-field__label">{t('Link (https, optional)')}</span>
          <input className="c2o-input" type="url" value={evUrl} onChange={e => setEvUrl(e.target.value)} /></label>
      </div>
      <fieldset className="c2o-wfield">
        <legend className="c2o-wfield__label">{t('Roles asked to comment')}</legend>
        <div className="flex gap-2 wrap">
          {(team?.roles ?? []).filter(r => r.kind !== 'observer').map(r => (
            <label key={r.key} className="c2o-check t-12">
              <input type="checkbox" checked={affected.includes(r.key)} onChange={e => setAffected(a => e.target.checked ? [...a, r.key] : a.filter(x => x !== r.key))} />
              {pick(r.label, i18n.language)}</label>
          ))}
        </div>
      </fieldset>
      <div className="flex gap-2">
        {/* UI audit: the button was disabled with nothing to say what was missing */}
        <Button type="submit" variant="primary" size="sm" busy={busy} data-testid="proposal-send"
          disabledReason={ready ? undefined : missingReason}>{t('Send the proposal')}</Button>
        <button type="button" className="c2o-btn c2o-btn--sm c2o-btn--quiet" onClick={onDone}>{t('Cancel')}</button>
      </div>
    </form>
  )
}

function ProposalItem({ p }: { p: Proposal }) {
  const { t, i18n } = useTranslation()
  const studyId = useUIStore(s => s.studyId)
  const team = useSeatStore(s => s.team)
  const toast = useSeatStore(s => s.toast)
  const qc = useQueryClient()
  const [comment, setComment] = useState('')
  const [reason, setReason] = useState('')
  const [counter, setCounter] = useState('')
  const base = `/api/studies/${enc(studyId!)}/team/proposals/${p.id}`
  const run = async (fn: () => Promise<unknown>, ok: string) => {
    try { await fn(); toast(ok, 'ok'); setReason(''); setComment(''); setCounter('') } catch (e) { toast((e as Error).message, 'alarm') }
    await qc.invalidateQueries({ queryKey: ['seat-proposals'] })
  }
  const st: 'ok' | 'info' | 'neutral' = p.status === 'accepted' ? 'ok' : p.status === 'pending' ? 'info' : 'neutral'
  const mine = p.by_person === team?.me?.id
  const counterValue = p.target_type === 'requirement' ? { changes: { text: counter } } : { value: p.target_type === 'parameter' ? Number(counter.replace(',', '.')) : counter }
  return (
    <li className="c2o-card stack gap-1" data-testid={`proposal-${p.id}`}>
      <div className="flex gap-2 ai-c wrap">
        <span className="w-600 grow">{p.title || p.element_name}</span>
        <StatusBadge status={st}>{t(STATUS[p.status] ?? p.status)}</StatusBadge>
        {p.level && <Tag>{t(LEVEL_LABELS[p.level as Level] ?? p.level)}</Tag>}
      </div>
      <div className="t-12 c-2">
        {t('{{name}} ({{role}}) to {{owner}}', { name: p.by_name, role: seatLabel(p.by_seat, i18n.language) || '—', owner: seatLabel(p.owner_seat, i18n.language) })}
        {' · '}{fmtDate(p.created_at, { dateStyle: 'short', timeStyle: 'short' })}
      </div>
      <div className="t-13"><span className="c-3">{p.element_name}</span>{' '}<span className="mono">{fmt(p.old)}</span>{' → '}<span className="mono w-600">{fmt(p.new)}</span></div>
      <p className="t-13 m-0">{p.rationale}</p>
      {p.evidence.length > 0 && <ul className="t-12 m-0">{p.evidence.map((e, i) => <li key={i}>{e.url ? <a href={e.url} target="_blank" rel="noopener noreferrer">{e.label || e.url}</a> : e.label}</li>)}</ul>}
      {p.comments.length > 0 && (
        <ul className="list-reset stack gap-1 c2o-propcomments" aria-label={t('Comments')}>
          {p.comments.map(c => <li key={c.id} className="t-12"><span className="w-600">{c.name}</span>{c.seat && ` (${seatLabel(c.seat, i18n.language)})`}: {c.text}</li>)}
        </ul>
      )}
      {p.status !== 'pending' && p.comment && <p className="t-12 m-0"><span className="w-600">{t('Reason given')}</span>{' '}{p.comment} ({p.reviewed_name})</p>}
      {p.status === 'pending' && p.can_comment && (
        <div className="flex gap-1 ai-e">
          <label className="c2o-field grow"><span className="sr-only">{t('Comment')}</span>
            <input className="c2o-input" value={comment} onChange={e => setComment(e.target.value)} placeholder={t('Add a comment')} /></label>
          <button type="button" className="c2o-btn c2o-btn--sm" disabled={!comment.trim()} onClick={() => run(() => post(`${base}/comments`, { text: comment.trim() }), t('Comment added'))}>{t('Comment')}</button>
        </div>
      )}
      {p.status === 'pending' && p.can_review && (
        <div className="stack gap-1">
          <label className="c2o-field"><span className="c2o-field__label">{t('Your reason (required)')}</span>
            <input className="c2o-input" value={reason} onChange={e => setReason(e.target.value)} data-testid={`reason-${p.id}`} /></label>
          <div className="flex gap-1 wrap ai-e">
            <button type="button" className="c2o-btn c2o-btn--sm c2o-btn--primary" disabled={reason.trim().length < 3}
              onClick={() => run(() => post(`${base}/decide`, { decision: 'accept', reason: reason.trim() }), t('Accepted and applied'))}>{t('Accept')}</button>
            <button type="button" className="c2o-btn c2o-btn--sm" disabled={reason.trim().length < 3}
              onClick={() => run(() => post(`${base}/decide`, { decision: 'reject', reason: reason.trim() }), t('Rejected'))}>{t('Reject')}</button>
            {p.target_type && (
              <>
                <label className="c2o-field"><span className="c2o-field__label">{t('Your value')}</span>
                  <input className="c2o-input c2o-w-num" value={counter} onChange={e => setCounter(e.target.value)} /></label>
                <button type="button" className="c2o-btn c2o-btn--sm" disabled={reason.trim().length < 3 || !counter.trim()}
                  onClick={() => run(() => post(`${base}/decide`, { decision: 'counter', reason: reason.trim(), counter: counterValue }), t('Counter-proposal sent'))}>{t('Counter-propose')}</button>
              </>
            )}
          </div>
        </div>
      )}
      {p.status === 'pending' && mine && (
        <div><button type="button" className="c2o-btn c2o-btn--sm c2o-btn--quiet" onClick={() => run(() => post(`${base}/withdraw`, {}), t('Withdrawn'))}>{t('Withdraw')}</button></div>
      )}
    </li>
  )
}
