/**
 * Logbook › Now (WP7, winter 2027): what matters where the person is.
 *
 *   record now   the change just made, with a box for the alternatives and the reason; or the
 *                decisions of the task in work that have no record yet
 *   worksheet    the workbook part for this screen, if there is one
 *   recent       the last entries written at this level
 *   download     this week's log
 *
 * Everything else (all entries, the 67 catalogue decisions, every worksheet) is one tab away.
 */
import { useEffect, useId, useRef, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Button, Note, StatusBadge } from '../components/ui'
import { useUIStore } from '../stores/uiStore'
import { useDecisions, useLogbook, useLogbookMutations, useWorksheets, type Context, type Entry } from './api'
import { matchContext } from './context'
import { useLogbookUI } from './store'
import { fmtWhen, KIND_LABEL } from './format'
import { useGuideView } from '../guide/api'
import { useGuide } from '../guide/useFacts'
import { SCREEN_TEXT, pickText, taskText } from '../guide/content'

// English text is the i18n key: fields of a change, as a person would name them
const FIELD_LABEL: Record<string, string> = {
  mass_kg: 'mass', power_avg_w: 'average power', power_peak_w: 'peak power', description: 'description', name: 'name',
  'orbit.altitude_km': 'altitude', 'orbit.inclination_deg': 'inclination', 'orbit.orbit_type': 'orbit type', 'orbit.ltan': 'local time',
  in_scope: 'scope', quantity: 'quantity', design_lifetime_years: 'design life', target_mass_kg: 'mass limit',
}
const FRESH_MS = 15 * 60_000
// wizard step → the catalogue decisions it asks for
const WIZARD_DECISIONS: Record<string, string[]> = {
  'wizard:problem': ['D-1.4-PROBLEM'], 'wizard:stakeholders': ['D-1.4-STAKEHOLDERS', 'D-1.4-OBJECTIVES'],
  'wizard:alternatives': ['D-1.4-SPACE'], 'wizard:architecture': ['D-1.4-ARCHITECTURE'],
}

export function NowTab({ auto }: { auto: Context }) {
  const { t, i18n } = useTranslation()
  const lang = i18n.language
  const studyId = useUIStore(s => s.studyId)
  const level = useUIStore(s => s.currentLevel)
  const guide = useGuide()
  const lastChange = useGuideView(s => s.lastChange)
  const noteChange = useGuideView(s => s.noteChange)
  const closing = useGuideView(s => s.closing)
  const setTab = useLogbookUI(s => s.setTab)
  const recordDecision = useLogbookUI(s => s.recordDecision)
  const { data } = useLogbook()
  const cat = useDecisions(studyId, null, true)
  const sheets = useWorksheets(matchContext(auto), false, true)
  const task = guide.current
  const role = task ? /:(.+)$/.exec(task.def.id)?.[1] ?? (Array.isArray(task.def.roles) ? task.def.roles[0] : undefined) : undefined
  const tx = task ? taskText(task.def.content, role, lang) : null
  const step = typeof auto.step === 'string' ? auto.step : ''
  const wanted = studyId ? (closing?.decisions ?? task?.def.decisions ?? []) : WIZARD_DECISIONS[step] ?? []
  const decisions = (cat.data?.decisions ?? []).filter(d => wanted.includes(d.id))
  const openDecisions = decisions.filter(d => d.status === 'open')
  const fresh = lastChange && Date.now() - lastChange.at < FRESH_MS ? lastChange : null
  const entries = (data?.entries ?? []).filter(e => !studyId || (e.context?.study_id === studyId && (e.context?.level == null || Number(e.context.level) === level)))
  const ws = sheets.data?.worksheets ?? []
  const screen = !studyId && step ? SCREEN_TEXT[step] : null

  return (
    <div className="stack gap-3" data-testid="logbook-now">
      {tx && <p className="t-12 c-2 m-0">{t('Task in work: {{task}}', { task: tx.title })}</p>}
      {screen && (
        <div className="c2o-lb-nowhelp">
          <p className="m-0">{pickText(screen.what, lang)}</p>
          <p className="m-0 t-12 c-2">{pickText(screen.enter, lang)}</p>
          <p className="m-0 t-12 c-2">{pickText(screen.from, lang)} · {t('Book: Concurrent Spacecraft Design {{sections}}', { sections: screen.book })}</p>
        </div>
      )}

      <section aria-labelledby="lb-now-record">
        <h3 id="lb-now-record" className="c2o-logbook__h">{t('Record now')}</h3>
        {closing && <Note tone="caution" className="mb-2">{t('You are closing “{{task}}” with no decision recorded.', { task: closing.title })}</Note>}
        <QuickDecision auto={auto} change={fresh} taskId={task?.def.id} onSaved={() => noteChange(null)} />
        {openDecisions.length > 0 && (
          <ul className="list-reset c2o-lb-nowdec">
            {openDecisions.map(d => (
              <li key={d.id}>
                <span className="grow">{d.question}</span>
                <Button size="sm" onClick={() => recordDecision({ decision: d.id, fromStudy: !!studyId })} data-testid={`now-record-${d.id}`}>{t('Full record')}</Button>
              </li>
            ))}
          </ul>
        )}
        {decisions.length > 0 && openDecisions.length === 0 && <p className="t-12 c-2 m-0 mt-1"><StatusBadge status="ok">{t('The decisions of this task are recorded.')}</StatusBadge></p>}
      </section>

      {ws.length > 0 && (
        <section aria-labelledby="lb-now-ws">
          <h3 id="lb-now-ws" className="c2o-logbook__h">{t('Worksheet for this screen')}</h3>
          <ul className="list-reset c2o-lb-nowdec">
            {ws.slice(0, 2).map(w => {
              const answered = w.questions.filter(q => (w.answered[q.id] || []).length).length
              return (
                <li key={w.id}>
                  <span className="grow"><span className="mono">{w.id}</span> {w.title} <span className="t-12 c-3">{t('{{n}} of {{of}} answered', { n: answered, of: w.questions.length })}</span></span>
                  <Button size="sm" onClick={() => setTab('worksheets')}>{t('Open the worksheet')}</Button>
                </li>
              )
            })}
          </ul>
        </section>
      )}

      <section aria-labelledby="lb-now-recent">
        <h3 id="lb-now-recent" className="c2o-logbook__h">{studyId ? t('Your recent entries at this level') : t('Your recent entries')}<span className="c-3 w-400 mono">{entries.length}</span></h3>
        {entries.length === 0
          ? <p className="t-13 c-2 m-0">{t('Nothing recorded here yet.')}</p>
          : <ol className="list-reset c2o-lb-nowlist">{entries.slice(0, 3).map(e => <RecentRow key={e.id} entry={e} />)}</ol>}
        <div className="row gap-2 mt-2 wrap">
          <Button size="sm" variant="quiet" onClick={() => setTab('entries')}>{t('All entries')}</Button>
          <Button size="sm" variant="quiet" onClick={() => setTab('decisions')}>{t('All decisions')}</Button>
        </div>
      </section>
    </div>
  )
}

function RecentRow({ entry }: { entry: Entry }) {
  const { t } = useTranslation()
  return (
    <li>
      <span className="t-12 c-3">{t(KIND_LABEL[entry.kind])} · {fmtWhen(entry.ts)}</span>
      <span className="c2o-lb-nowlist__text">{entry.text.length > 180 ? `${entry.text.slice(0, 180)}…` : entry.text}</span>
    </li>
  )
}

/** Three short boxes: what, what else was considered, why. Ctrl+Enter saves. */
function QuickDecision({ auto, change, taskId, onSaved }: { auto: Context; change: { what: string; detail: string } | null; taskId?: string; onSaved: () => void }) {
  const { t } = useTranslation()
  const { add } = useLogbookMutations()
  const [what, setWhat] = useState('')
  const [alts, setAlts] = useState('')
  const [why, setWhy] = useState('')
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState<string | null>(null)
  const [saved, setSaved] = useState(false)
  const touched = useRef(false)
  const id = useId()
  const fields = change ? change.detail.split(', ').filter(Boolean).map(f => (FIELD_LABEL[f] ? t(FIELD_LABEL[f]) : /^[a-z_.]+$/.test(f) ? '' : f)).filter(Boolean) : []
  const changeText = change ? `${t(change.what)}${fields.length ? ` (${fields.join(', ')})` : ''}` : ''
  // prefill "what" with the change just made, unless the person is already typing
  useEffect(() => { if (changeText && !touched.current) setWhat(changeText) }, [changeText])
  const empty = !why.trim() || !what.trim()
  const save = async () => {
    if (empty || busy) return
    setBusy(true); setErr(null)
    try {
      const text = [t('Decided: {{what}}', { what: what.trim() }), alts.trim() ? t('Alternatives considered: {{alts}}', { alts: alts.trim() }) : '', t('Why: {{why}}', { why: why.trim() })].filter(Boolean).join('\n')
      await add({ kind: 'decision', text, context: { ...auto, ...(taskId ? { task: taskId } : {}) } })
      setWhat(''); setAlts(''); setWhy(''); touched.current = false; setSaved(true); onSaved()
      window.setTimeout(() => setSaved(false), 4000)
    } catch (e) { setErr(t('The logbook did not save: {{message}}', { message: e instanceof Error ? e.message : String(e) })) } finally { setBusy(false) }
  }
  const onKey = (e: React.KeyboardEvent) => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); void save() } }
  return (
    <form className="c2o-lb-now" onSubmit={e => { e.preventDefault(); void save() }} onKeyDown={onKey}>
      {change && <p className="t-12 m-0"><StatusBadge status="info">{t('You just changed: {{what}}', { what: changeText })}</StatusBadge></p>}
      <label htmlFor={`${id}-w`} className="c2o-field__label">{t('What was decided or changed')}</label>
      <input id={`${id}-w`} className="c2o-input" value={what} maxLength={400} onChange={e => { touched.current = true; setWhat(e.target.value) }} data-testid="now-what" />
      <label htmlFor={`${id}-a`} className="c2o-field__label">{t('What else was considered')}</label>
      <input id={`${id}-a`} className="c2o-input" value={alts} maxLength={400} onChange={e => setAlts(e.target.value)} data-testid="now-alts" />
      <label htmlFor={`${id}-y`} className="c2o-field__label">{t('Why this, and what would change your mind')}</label>
      <textarea id={`${id}-y`} className="c2o-textarea" rows={3} value={why} maxLength={4000} onChange={e => setWhy(e.target.value)} data-testid="now-why" />
      {err && <p className="t-12 c-alarm m-0" role="alert">{err}</p>}
      <div className="row">
        <span className="t-12 c-3 grow" role="status">{saved ? t('Saved in your logbook.') : t('Ctrl+Enter to save')}</span>
        <Button type="submit" variant="primary" size="sm" busy={busy} className="c2o-reason-end" data-testid="now-save"
          disabledReason={empty ? t('Say what was decided and why first') : undefined}>{t('Save entry')}</Button>
      </div>
    </form>
  )
}
