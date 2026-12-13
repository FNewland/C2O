/**
 * The decision log for the weekly submission (WP6, winter 2027): my decisions in this study for a
 * date range (this class week by default), or my role's or the team's shared decisions; the note on
 * AI use per decision; download as PDF for Brightspace (named ON27_W<week>_DL_<Family>_<Given>.pdf)
 * or as JSON / CSV. My own recorded decisions stay private to me: the role and team views show the
 * team records (mission choices, proposals and their reviews).
 */
import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { useUIStore } from '../stores/uiStore'
import { Tag } from '../components/ui/StatusBadge'
import { fmtDate } from '../i18n'
import { api, seatLabel, useSeatStore, LEVEL_LABELS, type DecisionEntry, type Level } from './api'

const enc = encodeURIComponent
// English text is the i18n key
const KIND: Record<DecisionEntry['kind'], string> = {
  record: 'Recorded decision', mission_choice: 'Mission choice', proposal: 'Proposal', review: 'Review of a proposal',
}
/** The Monday of this week (Toronto is close enough to the browser for a default range). */
function weekStart(): string {
  const d = new Date()
  const day = (d.getDay() + 6) % 7
  d.setDate(d.getDate() - day)
  return d.toISOString().slice(0, 10)
}
const today = () => new Date().toISOString().slice(0, 10)

export function DecisionLogTab() {
  const { t, i18n } = useTranslation()
  const studyId = useUIStore(s => s.studyId)
  const team = useSeatStore(s => s.team)
  const [scope, setScope] = useState<'me' | 'role' | 'team'>('me')
  const [from, setFrom] = useState(weekStart())
  const [to, setTo] = useState(today())
  const role = team?.me?.active_role || ''
  const qs = new URLSearchParams({ scope, from, to, ...(scope === 'role' && role ? { role } : {}) })
  const base = `/api/studies/${enc(studyId!)}/team/decisions`
  const q = useQuery<{ entries: DecisionEntry[]; week: number | null; mine: string }>({
    queryKey: ['decision-log', studyId, scope, from, to, role], queryFn: () => api(`${base}?${qs}`), enabled: !!studyId })
  const lang = i18n.language.startsWith('fr') ? 'fr' : 'en'
  const toast = useSeatStore(s => s.toast)
  // fetch (not a plain link): the request must carry this browser's identity headers on a laptop
  const download = async (format: string) => {
    try {
      const res = await fetch(`${base}/export?${qs}&format=${format}&lang=${lang}`)
      if (!res.ok) throw new Error(t('Download failed ({{status}})', { status: res.status }))
      const name = /filename="([^"]+)"/.exec(res.headers.get('content-disposition') || '')?.[1] || `decision-log.${format}`
      const url = URL.createObjectURL(await res.blob())
      const a = document.createElement('a')
      a.href = url; a.download = name; document.body.appendChild(a); a.click(); a.remove()
      window.setTimeout(() => URL.revokeObjectURL(url), 5000)
    } catch (e) { toast((e as Error).message, 'alarm') }
  }
  return (
    <div className="stack gap-3">
      <p className="t-12 c-2 m-0">{t('Your decisions in this study for the week you submit. Download the PDF and upload it to Brightspace by Thursday 23:59. The log is kept with the study; download it at the end of each class all the same.')}</p>
      <div className="flex gap-2 ai-e wrap">
        <label className="c2o-field"><span className="c2o-field__label">{t('Whose decisions')}</span>
          <select className="c2o-select c2o-select--sm" value={scope} onChange={e => setScope(e.target.value as 'me' | 'role' | 'team')} data-testid="dl-scope">
            <option value="me">{t('Mine')}</option>
            {role && <option value="role">{t('My role')}</option>}
            <option value="team">{t('The team')}</option>
          </select></label>
        <label className="c2o-field"><span className="c2o-field__label">{t('From', { context: 'date' })}</span>
          <input type="date" className="c2o-input" value={from} onChange={e => setFrom(e.target.value)} /></label>
        <label className="c2o-field"><span className="c2o-field__label">{t('To', { context: 'date' })}</span>
          <input type="date" className="c2o-input" value={to} onChange={e => setTo(e.target.value)} /></label>
      </div>
      <div className="flex gap-2 wrap ai-c">
        <button type="button" className="c2o-btn c2o-btn--sm c2o-btn--primary" onClick={() => download('pdf')} data-testid="dl-pdf">{t('Download PDF')}</button>
        <button type="button" className="c2o-btn c2o-btn--sm" onClick={() => download('json')}>{t('Download JSON')}</button>
        <button type="button" className="c2o-btn c2o-btn--sm" onClick={() => download('csv')}>{t('Download CSV')}</button>
        {q.data?.week ? <span className="t-12 c-3">{t('Course week {{n}}', { n: q.data.week })}</span> : null}
      </div>
      {(q.data?.entries ?? []).length === 0
        ? <p className="t-12 c-3 m-0">{t('No decisions in this period.')}</p>
        : <ol className="list-reset stack gap-2">{q.data!.entries.map(e => <Entry key={e.id} e={e} mine={e.person_id === q.data!.mine} />)}</ol>}
    </div>
  )
}

function Entry({ e, mine }: { e: DecisionEntry; mine: boolean }) {
  const { t, i18n } = useTranslation()
  const studyId = useUIStore(s => s.studyId)
  const toast = useSeatStore(s => s.toast)
  const qc = useQueryClient()
  const [ai, setAi] = useState(e.ai_use)
  const save = async () => {
    try {
      await api(`/api/studies/${enc(studyId!)}/team/decisions/${e.id}`, { method: 'PATCH', body: JSON.stringify({ ai_use: ai }) })
      toast(t('Saved'), 'ok')
      await qc.invalidateQueries({ queryKey: ['decision-log'] })
    } catch (err) { toast((err as Error).message, 'alarm') }
  }
  return (
    <li className="c2o-card stack gap-1">
      <div className="flex gap-2 ai-c wrap">
        <span className="w-600 grow">{e.subject || t(KIND[e.kind])}</span>
        <Tag>{t(KIND[e.kind])}</Tag>
        {e.level && <Tag>{t(LEVEL_LABELS[e.level as Level] ?? e.level)}</Tag>}
      </div>
      <div className="t-12 c-2">{e.person_name} · {seatLabel(e.seat_id, i18n.language) || '—'} · {fmtDate(e.ts, { dateStyle: 'short', timeStyle: 'short' })}</div>
      <div className="t-13"><span className="w-600">{t('Decided')}</span>{' '}{e.choice || '—'}</div>
      {e.alternatives.length > 0 && <div className="t-12">{t('Options considered')}{' '}{e.alternatives.map(a => a.name + (a.chosen ? ' ✓' : '')).join(' · ')}</div>}
      {e.rationale && <div className="t-12">{t('Rationale')}{' '}{e.rationale}</div>}
      {mine ? (
        <div className="flex gap-1 ai-e">
          <label className="c2o-field grow"><span className="c2o-field__label">{t('How you used AI for this decision (or "none")')}</span>
            <input className="c2o-input" value={ai} onChange={ev => setAi(ev.target.value)} /></label>
          <button type="button" className="c2o-btn c2o-btn--sm" disabled={ai === e.ai_use} onClick={save}>{t('Save')}</button>
        </div>
      ) : e.ai_use ? <div className="t-12 c-2">{t('AI use')}{' '}{e.ai_use}</div> : null}
    </li>
  )
}
