/**
 * The task rail (WP7, winter 2027): "what to do next" for the active role.
 *
 *   head     Tasks · the week the class is on (the instructor sets it) · collapse to a strip
 *   current  the task in work: why, what you need before you start and who provides it, what you
 *            produce, how you know it is done, the steps with "Open", help (what to weigh, an
 *            example from Northern Fire and Ice, common mistakes, book section, videos)
 *   outline  the other tasks as one line each, by week; later weeks as counts
 *   foot     focus on this task / show everything
 *
 * The rail sits beside the work and never covers it. Keyboard: Alt+T moves to the rail,
 * Alt+H opens the help of the task, Alt+L moves to the logbook.
 */
import { useEffect, useMemo, useRef, useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { Button, Disclosure, Note, Select, StatusBadge, Tag, Textarea, Input } from '../components/ui'
import { useUIStore } from '../stores/uiStore'
import { seatLabel, useSeatStore } from '../seats/api'
import { useLogbookUI } from '../logbook/store'
import { useGuideActions, useGuideState, useGuideView } from './api'
import { useGuide, type Guide } from './useFacts'
import { INPUTS } from './gating'
import { KIND_TEXT, SCREEN_TEXT, pickText, taskText } from './content'
import { VIDEOS } from './videos'
import { openTarget } from './open'
import { TASK_BY_ID, weekProgress, type TaskState } from './tasks'
import { installChangeObserver, setOnWrite } from './lastChange'
import './guide.css'

installChangeObserver()

const WEEKS = [1, 2, 3, 4, 5]
// English text is the i18n key
const LEVEL_LABEL: Record<string, string> = { mission: 'Mission', segment: 'Segment', system: 'System', subsystem: 'Subsystem', unit: 'Unit' }
// English text is the i18n key
const STATUS_LABEL: Record<string, string> = { later: 'later', waiting: 'waiting', ready: 'to do', done: 'done', recheck: 'check again' }
// English text is the i18n key
const ANALYSIS_LABEL: Record<string, string> = {
  design_loop: 'Design loop', mission_simulation: 'Mission simulation', ground_segment: 'Ground segment',
  physics: 'Physics (mass / AOCS / thermal)', vv: 'V&V', fmeca: 'FMECA',
}
const STATUS_MARK: Record<string, string> = { later: '·', waiting: '…', ready: '○', done: '✓', recheck: '↻' }

function roleOf(t: TaskState): string | undefined {
  const m = /:(.+)$/.exec(t.def.id)
  return m ? m[1] : Array.isArray(t.def.roles) ? t.def.roles[0] : undefined
}

export function useTaskTitle() {
  const { i18n } = useTranslation()
  return (t: TaskState | undefined) => (t ? taskText(t.def.content, roleOf(t), i18n.language)?.title ?? t.def.id : '')
}

export function GuideRail() {
  const { t } = useTranslation()
  const g = useGuide()
  const collapsed = useGuideView(s => s.railCollapsed)
  const setCollapsed = useGuideView(s => s.setRailCollapsed)
  const showEverything = useGuideView(s => s.showEverything)
  const setShowEverything = useGuideView(s => s.setShowEverything)
  const setDrawer = useSeatStore(s => s.setDrawer)
  const headRef = useRef<HTMLHeadingElement>(null)
  const [helpOpen, setHelpOpen] = useState(false)
  const helpRef = useRef<HTMLDivElement>(null)
  const title = useTaskTitle()

  // After a write to the study, the facts behind the task list are read again.
  const qc = useQueryClient()
  useEffect(() => {
    let timer = 0
    setOnWrite(() => {
      window.clearTimeout(timer)
      timer = window.setTimeout(() => {
        for (const k of ['study', 'elements', 'requirements', 'trades', 'guide-stakeholders', 'guide-modes', 'guide-stations', 'guide-negotiations', 'guide-ledger', 'guide-interfaces', 'guide-pending', 'options']) {
          void qc.invalidateQueries({ queryKey: [k] })
        }
      }, 500)
    })
    return () => { setOnWrite(null); window.clearTimeout(timer) }
  }, [qc])

  // Alt+T: the rail; Alt+H: help of the task; Alt+L: the logbook.
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (!e.altKey || e.ctrlKey || e.metaKey) return
      const k = e.key.toLowerCase()
      if (k === 't') { e.preventDefault(); setCollapsed(false); window.setTimeout(() => headRef.current?.focus(), 0) }
      else if (k === 'h') { e.preventDefault(); setCollapsed(false); setHelpOpen(true); window.setTimeout(() => helpRef.current?.focus(), 30) }
      else if (k === 'l') { e.preventDefault(); useLogbookUI.getState().setOpen(true); window.setTimeout(() => document.getElementById('c2o-logbook-title')?.focus(), 30) }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [setCollapsed])

  if (!g.studyId) return null
  const done = g.tasks.filter(x => x.status === 'done').length
  const open = g.tasks.filter(x => x.status !== 'later').length

  if (collapsed) {
    return (
      <aside className="c2o-guide c2o-guide--strip" aria-label={t('Tasks')}>
        <button type="button" className="c2o-guide__stripbtn" onClick={() => setCollapsed(false)} aria-expanded={false}
          title={g.current ? t('Tasks. Now: {{task}}', { task: title(g.current) }) : t('Tasks')}>
          <span>{t('Tasks')}</span>
          <span className="c2o-guide__count">{done}/{open}</span>
        </button>
      </aside>
    )
  }

  return (
    <aside className="c2o-guide" aria-labelledby="c2o-guide-title" data-testid="guide-rail">
      <header className="c2o-guide__head">
        <h2 id="c2o-guide-title" ref={headRef} tabIndex={-1} className="c2o-guide__title">{t('Tasks')}</h2>
        <StageControl g={g} />
        <Button variant="icon" aria-label={t('Collapse the task list to a strip')} aria-expanded onClick={() => setCollapsed(true)}>‹</Button>
      </header>
      <div className="c2o-guide__body">
        {!g.ready ? <p className="t-12 c-2">{t('Reading the study…')}</p>
          : g.noRole ? (
            <Note tone="info">
              {t('Take a role to see its tasks. In week 2 everyone starts as Customer.')}{' '}
              <Button size="sm" variant="primary" onClick={() => setDrawer('seats')}>{t('Choose a role')}</Button>
            </Note>
          ) : g.current ? (
            <TaskCard g={g} task={g.current} helpOpen={helpOpen} setHelpOpen={setHelpOpen} helpRef={helpRef} />
          ) : (
            <Note tone="ok">{t('Nothing is waiting for you in week {{week}}. The outline below shows what comes next.', { week: g.week })}</Note>
          )}
        {g.ready && !g.noRole && <Outline g={g} />}
      </div>
      <footer className="c2o-guide__foot">
        <label className="row gap-1 ai-c">
          <input type="checkbox" checked={showEverything} onChange={e => setShowEverything(e.target.checked)} data-testid="show-everything" />
          <span>{t('Show everything')}</span>
        </label>
        <span className="c-3">{showEverything ? t('Every tab and tool is shown.') : t('Tabs and tools outside this task are hidden.')}</span>
      </footer>
    </aside>
  )
}

// ─── week (stage) ────────────────────────────────────────────────────────────

function StageControl({ g }: { g: Guide }) {
  const { t } = useTranslation()
  const { setStage } = useGuideActions()
  const toast = useSeatStore(s => s.toast)
  if (!g.canSetStage) return <Tag title={t('The instructor sets the week the class is on')}>{t('Week {{week}}', { week: g.week })}</Tag>
  const next = g.week < 5 ? g.week + 1 : null
  const set = async (week: number, unlocked: number[]) => {
    try {
      await setStage(week, unlocked)
      // the level in work (WP6) follows the week: mission, then subsystems, then the system as a whole
      const level = week <= 2 ? 'mission' : week <= 4 ? 'subsystem' : 'system'
      if (g.studyId) void fetch(`/api/studies/${encodeURIComponent(g.studyId)}/team/level`, { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ level }) }).catch(() => { /* a solo study has no level */ })
    } catch (e) { toast((e as Error).message, 'alarm') }
  }
  return (
    <span className="row gap-1 ai-c">
      <Select dense aria-label={t('Week the class is on')} value={String(g.week)} data-testid="guide-week"
        onChange={e => void set(Number(e.target.value), [])}>
        {WEEKS.map(w => <option key={w} value={w}>{t('Week {{week}}', { week: w })}</option>)}
      </Select>
      {next && (
        <label className="row gap-1 ai-c t-12" title={t('Open the tasks of week {{week}} ahead of time', { week: next })}>
          <input type="checkbox" checked={g.unlocked.includes(next)} onChange={e => void set(g.week, e.target.checked ? [next] : [])} />
          <span>{t('+{{week}}', { week: next })}</span>
        </label>
      )}
    </span>
  )
}

// ─── the current task ────────────────────────────────────────────────────────

function TaskCard({ g, task, helpOpen, setHelpOpen, helpRef }: {
  g: Guide; task: TaskState; helpOpen: boolean; setHelpOpen: (v: boolean) => void; helpRef: React.RefObject<HTMLDivElement | null>
}) {
  const { t, i18n } = useTranslation()
  const lang = i18n.language
  const role = roleOf(task)
  const tx = taskText(task.def.content, role, lang)
  const activePanel = useUIStore(s => s.activePanel)
  const { markDone, reopen } = useGuideActions()
  const toast = useSeatStore(s => s.toast)
  const closing = useGuideView(s => s.closing)
  const setClosing = useGuideView(s => s.setClosing)
  const [reason, setReason] = useState('')
  const title = useTaskTitle()
  if (!tx) return null
  const [n, of] = task.progress
  const pct = of > 0 ? Math.round((100 * Math.min(n, of)) / of) : 0
  const recorded = task.def.decisions.some(d => g.facts.decisionsRecorded.includes(d))
  const go = async (target = task.def.open) => {
    if (task.def.content === 'log' && target === task.def.open) { useLogbookUI.getState().setOpen(true); useLogbookUI.getState().setTab('entries'); return }
    const ok = await openTarget(target)
    if (!ok) toast(t('That place does not exist in this study yet.'), 'caution')
  }
  const close = async (noDecision = '') => {
    try { await markDone(task.def.id, g.roles[0] ?? '', '', noDecision); setClosing(null); setReason('') }
    catch (e) { toast((e as Error).message, 'alarm') }
  }
  const askClose = () => {
    if (task.def.decisions.length && !recorded) setClosing({ task: task.def.id, decisions: task.def.decisions, title: tx.title })
    else void close()
  }
  const isClosing = closing?.task === task.def.id
  const screen = SCREEN_TEXT[activePanel]

  return (
    <section className={task.status === 'recheck' ? 'c2o-task c2o-task--recheck' : 'c2o-task'} aria-labelledby="c2o-task-title" data-testid="guide-current" data-task={task.def.id}>
      <div className="c2o-task__tags">
        <Tag accent>{pickText(KIND_TEXT[task.def.kind], lang)}</Tag>
        <Tag>{t('Week {{week}}', { week: task.def.week })}</Tag>
        <Tag>{t(LEVEL_LABEL[task.def.level])}</Tag>
        {task.status === 'recheck' && <StatusBadge status="caution">{t('check again')}</StatusBadge>}
        {task.status === 'waiting' && <StatusBadge status="info">{t('waiting')}</StatusBadge>}
        {task.status === 'done' && <StatusBadge status="ok">{t('done')}</StatusBadge>}
      </div>
      <h3 id="c2o-task-title" className="c2o-task__title">{tx.title}</h3>
      {task.def.with.length > 0 && <p className="t-12 c-2">{t('With: {{roles}}', { roles: task.def.with.map(r => seatLabel(r, lang)).join(', ') })}</p>}

      {task.status === 'recheck' && (
        <Note tone="caution" role="status">
          {task.changed.length > 0
            ? t('{{inputs}} changed after this was done. Check the result again.', { inputs: task.changed.map(k => pickText(INPUTS[k]?.label, lang) || k).join('; ') })
            : t('An input changed since the last run of the analysis. Run it again and check the result.')}
        </Note>
      )}
      <p className="c2o-task__why">{tx.why}</p>

      <dl>
        {task.def.needs.length > 0 && (
          <div>
            <dt>{t('Before you start')}</dt>
            <dd>
              <ul className="c2o-task__needs">
                {task.def.needs.map((need, i) => {
                  const label = need.input ? pickText(INPUTS[need.input]?.label, lang) || need.input
                    : need.task ? taskText(TASK_BY_ID[need.task]?.content ?? '', /:(.+)$/.exec(need.task)?.[1], lang)?.title ?? need.task : ''
                  const unmet = task.missing.includes(need)
                  return (
                    <li key={i}>
                      <StatusBadge status={unmet ? 'nodata' : 'ok'}>{unmet ? t('not yet') : t('there')}</StatusBadge>
                      <span>{label}</span>
                      <span className="t-12 c-3">{t('from {{roles}}', { roles: need.from.map(r => seatLabel(r, lang)).join(', ') })}</span>
                    </li>
                  )
                })}
              </ul>
            </dd>
          </div>
        )}
        <div><dt>{t('You produce')}</dt><dd>{tx.produce}</dd></div>
        <div>
          <dt>{t('Done when')}</dt>
          <dd>{tx.done}
            <div className="c2o-task__progress" aria-label={t('{{n}} of {{of}}', { n: Math.min(n, of), of })}>
              <span className="c2o-task__bar" aria-hidden="true"><span style={{ width: `${pct}%` }} /></span>
              <span className="mono">{Math.min(n, of)}/{of}</span>
            </div>
          </dd>
        </div>
      </dl>

      <div>
        <h4 className="c2o-guide__h">{t('Steps')}</h4>
        <ol className="c2o-task__steps">
          {tx.steps.map((s, i) => (
            <li key={i}>
              {s.text}
              {s.go && <Button size="sm" variant="quiet" onClick={() => void go(s.go === 'task' ? task.def.open : s.go as any)}>{t('Go there')}</Button>}
            </li>
          ))}
        </ol>
      </div>

      {task.def.content === 'w4.parts' && <CoverageList g={g} task={task} />}
      {task.def.id === 'w5.conflicts' && <ConflictBoard g={g} />}

      <div className="c2o-task__actions">
        <Button variant="primary" size="sm" onClick={() => void go()} data-testid="guide-open">{t('Open this task')}</Button>
        {task.def.decisions.length > 0 && (
          <Button size="sm" onClick={() => useLogbookUI.getState().recordDecision({ decision: task.def.decisions[0], fromStudy: true })}>
            {recorded ? t('Decision recorded') : t('Record the decision')}
          </Button>
        )}
        {task.def.manual && task.status !== 'done' && <Button size="sm" onClick={askClose} data-testid="guide-close">{t('Close this task')}</Button>}
        {task.def.manual && task.status === 'done' && task.closedBy && (
          <Button size="sm" variant="quiet" onClick={() => void reopen(task.def.id)}>{t('Reopen')}</Button>
        )}
      </div>
      {task.status === 'done' && task.closedBy?.by && (
        <p className="t-12 c-3">{t('Closed by {{name}} ({{role}})', { name: task.closedBy.by, role: seatLabel(task.closedBy.role || '', lang) || '—' })}</p>
      )}
      {task.decisionOpen && !isClosing && (
        <Note tone="caution">{t('This task is done and you have no decision recorded for it. Record it while the reasons are fresh.')}</Note>
      )}

      {isClosing && (
        <div className="c2o-task__close" role="group" aria-label={t('Close this task')}>
          <Note tone="caution">{t('You have no decision recorded for “{{task}}”.', { task: title(task) })}</Note>
          <Button size="sm" variant="primary" onClick={() => useLogbookUI.getState().recordDecision({ decision: task.def.decisions[0], fromStudy: true })}>
            {t('Record the decision now')}
          </Button>
          <label className="c2o-field">
            <span className="c2o-field__label">{t('Or say why nothing was decided')}</span>
            <Textarea rows={2} value={reason} maxLength={1000} onChange={e => setReason(e.target.value)} />
          </label>
          <div className="row gap-2">
            <Button size="sm" disabledReason={!reason.trim() && !recorded ? t('Record the decision or give a reason first') : undefined}
              onClick={() => void close(reason.trim())}>{t('Close the task')}</Button>
            <Button size="sm" variant="quiet" onClick={() => setClosing(null)}>{t('Cancel')}</Button>
          </div>
        </div>
      )}

      <div className="c2o-guide-help" ref={helpRef} tabIndex={-1} aria-label={t('Help for this task')}>
        <Disclosure summary={t('Help for this task')} meta={<kbd>Alt+H</kbd>} open={helpOpen} onToggle={setHelpOpen}>
          <div className="stack gap-2">
            <div>
              <h4 className="c2o-guide__h">{t('What to weigh')}</h4>
              <ul>{tx.consider.map((c, i) => <li key={i}>{c}</li>)}</ul>
            </div>
            {tx.example && (
              <div>
                <h4 className="c2o-guide__h">{t('How one team reasoned (Northern Fire and Ice)')}</h4>
                <p className="c2o-guide-help__ex">{tx.example}</p>
              </div>
            )}
            <div>
              <h4 className="c2o-guide__h">{t('Common mistakes')}</h4>
              <ul>{tx.mistakes.map((c, i) => <li key={i}>{c}</li>)}</ul>
            </div>
            <p className="c2o-guide-help__ref">{t('Book: Concurrent Spacecraft Design {{sections}}', { sections: tx.book })}</p>
            {tx.more && <p className="c2o-guide-help__ref">{t('Also in the series: {{refs}}', { refs: tx.more })}</p>}
            <ul className="c2o-guide-help__ref">
              {tx.videos.map(v => {
                const ref = VIDEOS[v]
                const name = ref ? (lang.startsWith('fr') && ref.fr ? ref.fr : ref.en) : ''
                return <li key={v}><span className="mono">{ref?.pipeline || v}</span>{name ? ` · ${name}` : ''}{ref?.planned ? ` (${t('video planned')})` : ''}</li>
              })}
            </ul>
          </div>
        </Disclosure>
        {screen && (
          <Disclosure summary={t('About this screen')}>
            <div className="stack gap-1">
              <p>{pickText(screen.what, lang)}</p>
              <p><span className="w-600">{t('What to enter')}</span> {pickText(screen.enter, lang)}</p>
              <p><span className="w-600">{t('Where the numbers come from')}</span> {pickText(screen.from, lang)}</p>
              <p className="c2o-guide-help__ref">{t('Book: Concurrent Spacecraft Design {{sections}}', { sections: screen.book })}</p>
            </div>
          </Disclosure>
        )}
      </div>
    </section>
  )
}

// ─── outline ─────────────────────────────────────────────────────────────────

function Outline({ g }: { g: Guide }) {
  const { t } = useTranslation()
  const pick = useGuideView(s => s.pick)
  const title = useTaskTitle()
  const byWeek = useMemo(() => WEEKS.map(w => ({ w, list: g.tasks.filter(x => x.def.week === w) })).filter(x => x.list.length), [g.tasks])
  return (
    <nav aria-label={t('All tasks of your role')}>
      {byWeek.map(({ w, list }) => {
        const [d, n] = weekProgress(g.tasks, w)
        const later = list.every(x => x.status === 'later')
        const past = w < g.week && d === n
        const body = (
          <ul className="c2o-outline">
            {list.map(x => {
              const cur = g.current?.def.id === x.def.id
              const disabled = x.status === 'later'
              return (
                <li key={x.def.id}>
                  <button type="button" className="c2o-outline__row" aria-current={cur || undefined} aria-disabled={disabled || undefined}
                    title={disabled ? t('Opens in week {{week}}', { week: x.def.week }) : undefined}
                    onClick={() => { if (!disabled && g.studyId) pick(g.studyId, x.def.id) }}>
                    <span className="c2o-outline__mark" aria-hidden="true">{STATUS_MARK[x.status]}</span>
                    <span>{title(x)}</span>
                    <span className="c2o-outline__meta">{t(STATUS_LABEL[x.status])}{x.status === 'ready' || x.status === 'waiting' ? ` ${Math.min(x.progress[0], x.progress[1])}/${x.progress[1]}` : ''}</span>
                  </button>
                </li>
              )
            })}
          </ul>
        )
        return (
          <div key={w}>
            {later || past ? (
              <Disclosure summary={t('Week {{week}}', { week: w })} meta={<span className="mono t-12">{later ? t('{{n}} tasks', { n }) : `${d}/${n}`}</span>}>{body}</Disclosure>
            ) : (
              <>
                <div className="c2o-outline__week"><span>{t('Week {{week}}', { week: w })}</span><span className="mono">{d}/{n}</span></div>
                {body}
              </>
            )}
          </div>
        )
      })}
    </nav>
  )
}

// ─── week 4: every element sized, decided, or open with an owner and a date ──

function CoverageList({ g, task }: { g: Guide; task: TaskState }) {
  const { t } = useTranslation()
  const { state } = useGuideState()
  const { markPart, clearPart } = useGuideActions()
  const toast = useSeatStore(s => s.toast)
  const userName = useUIStore(s => s.userName)
  const { data: elements = [] } = useQuery<any[]>({ queryKey: ['elements', g.studyId], queryFn: () => fetch(`/api/studies/${g.studyId}/elements`).then(r => r.json()), enabled: !!g.studyId })
  const [draft, setDraft] = useState<Record<string, { owner: string; due: string }>>({})
  // winter 2027: the verification state of each element's requirements (an entry or a recorded reason)
  const { data: vsum } = useQuery<any>({ queryKey: ['verification-summary', g.studyId], queryFn: () => fetch(`/api/studies/${g.studyId}/verification/summary`).then(r => (r.ok ? r.json() : null)), enabled: !!g.studyId })
  const vOf = (id: string): { requirements: number; complete: number } | undefined => vsum?.elements?.[id]
  const role = roleOf(task)
  const mine = (role ? domainsOf(role) : []).map(d => g.facts.subsystems[d]).filter((x): x is NonNullable<typeof x> => !!x)
  const rows = mine.flatMap(s => elements.filter(e => e.parent_id === s.id && !e.deleted_at).map(e => ({ sub: s.name, el: e })))
  if (rows.length === 0) return <Note tone="info">{t('No element under your subsystem yet. Choose equipment first.')}</Note>
  const set = async (id: string, value: string) => {
    try {
      if (!value) await clearPart(id)
      else if (value === 'open') {
        const d = draft[id] ?? { owner: userName, due: '' }
        setDraft(x => ({ ...x, [id]: d }))
        if (d.owner.trim() && /^\d{4}-\d{2}-\d{2}$/.test(d.due)) await markPart(id, 'open', d.owner, d.due)
      } else await markPart(id, value as 'sized' | 'decided')
    } catch (e) { toast((e as Error).message, 'alarm') }
  }
  return (
    <div>
      <h4 className="c2o-guide__h">{t('Coverage of your subsystem')}</h4>
      {mine.map(sb => (
        <p key={sb.id} className="t-12 m-0" data-testid="coverage-subsystem-verification">
          {t('{{name}}: requirements with verification defined, {{c}} of {{n}}', { name: sb.name, c: sb.requirementsVerified ?? 0, n: sb.requirements })}
        </p>
      ))}
      <table className="c2o-cover" data-testid="coverage">
        <thead><tr><th scope="col">{t('Element')}</th><th scope="col">{t('State')}</th><th scope="col">{t('Verification defined')}</th></tr></thead>
        <tbody>
          {rows.map(({ el }) => {
            const mark = state.parts?.[el.id]
            const d = draft[el.id]
            const pendingOpen = !!d && (!mark || mark.state !== 'open')
            const value = pendingOpen ? 'open' : mark?.state ?? ''
            return (
              <tr key={el.id}>
                <th scope="row" className="w-500">{el.name}
                  <div className="t-12 c-3 w-400">{el.mass_kg != null ? `${el.mass_kg} kg` : t('no mass')} · {el.power_avg_w != null ? `${el.power_avg_w} W` : t('no power')}</div>
                </th>
                <td>
                  <Select dense aria-label={t('State of {{name}}', { name: el.name })} value={value} onChange={e => { if (e.target.value !== 'open') setDraft(x => { const n = { ...x }; delete n[el.id]; return n }); void set(el.id, e.target.value) }}>
                    <option value="">{t('not looked at')}</option>
                    <option value="sized">{t('sized')}</option>
                    <option value="decided">{t('decided')}</option>
                    <option value="open">{t('open')}</option>
                  </Select>
                  {(pendingOpen || mark?.state === 'open') && (
                    <div className="c2o-cover__open">
                      <Input dense aria-label={t('Owner of {{name}}', { name: el.name })} placeholder={t('owner')} value={d?.owner ?? mark?.owner ?? ''}
                        onChange={e => setDraft(x => ({ ...x, [el.id]: { owner: e.target.value, due: x[el.id]?.due ?? mark?.due ?? '' } }))} />
                      <Input dense type="date" aria-label={t('Date for {{name}}', { name: el.name })} value={d?.due ?? mark?.due ?? ''}
                        onChange={e => setDraft(x => ({ ...x, [el.id]: { owner: x[el.id]?.owner ?? mark?.owner ?? userName, due: e.target.value } }))} />
                      {d && <Button size="sm" disabledReason={!d.owner.trim() || !d.due ? t('An open element needs an owner and a date') : undefined}
                        onClick={async () => { try { await markPart(el.id, 'open', d.owner, d.due); setDraft(x => { const n = { ...x }; delete n[el.id]; return n }) } catch (e) { toast((e as Error).message, 'alarm') } }}>
                        {t('Save')}</Button>}
                    </div>
                  )}
                </td>
                <td data-testid="coverage-verification">{(() => {
                  const v = vOf(el.id)
                  if (!v || !v.requirements) return <StatusBadge status="nodata">{t('no requirement here')}</StatusBadge>
                  return <StatusBadge status={v.complete >= v.requirements ? 'ok' : 'caution'}>{t('{{c}} of {{n}} requirements', { c: v.complete, n: v.requirements })}</StatusBadge>
                })()}</td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}

function domainsOf(role: string): string[] {
  const map: Record<string, string[]> = {
    payload_lead: ['payload'], power_engineer: ['power'], aocs_engineer: ['aocs'], comms_engineer: ['ttc', 'obc'],
    thermal_engineer: ['thermal'], structures_engineer: ['structure'], propulsion_engineer: ['propulsion'],
  }
  return map[role] ?? []
}

// ─── week 5: what is unsettled between subsystems, in one list ───────────────

export function ConflictBoard({ g }: { g: Guide }) {
  const { t, i18n } = useTranslation()
  const lang = i18n.language
  const qc = useQueryClient()
  const sid = g.studyId
  const { data: conflicts } = useQuery<any>({ queryKey: ['conflicts', sid, null], queryFn: () => fetch(`/api/studies/${sid}/conflicts`).then(r => (r.ok ? r.json() : {})), enabled: !!sid, structuralSharing: false })
  const { data: pending } = useQuery<any[]>({ queryKey: ['guide-pending', sid], queryFn: () => fetch(`/api/studies/${sid}/team/pending`).then(r => (r.ok ? r.json() : [])), enabled: !!sid })
  const { data: neg } = useQuery<any>({ queryKey: ['guide-negotiations', sid], queryFn: () => fetch(`/api/studies/${sid}/negotiations`).then(r => (r.ok ? r.json() : null)), enabled: !!sid })
  const { data: ledger } = useQuery<any>({ queryKey: ['guide-ledger', sid], queryFn: () => fetch(`/api/studies/${sid}/allocation-ledger`).then(r => (r.ok ? r.json() : null)), enabled: !!sid })
  const { data: elements = [] } = useQuery<any[]>({ queryKey: ['elements', sid], queryFn: () => fetch(`/api/studies/${sid}/elements`).then(r => r.json()), enabled: !!sid })
  void qc
  const elName = (id: string) => elements.find(e => e.id === id)?.name ?? ''
  const rows: Array<{ key: string; kind: string; what: string; who: string; open: () => void }> = []
  for (const k of Object.keys(g.gates) as Array<keyof typeof g.gates>) {
    for (const l of g.gates[k].changed) {
      if (rows.some(r => r.key === `in:${l.key}`)) continue
      rows.push({ key: `in:${l.key}`, kind: t('Changed after it was confirmed'), what: pickText(l.def.label, lang),
        who: t('Owner: {{roles}}', { roles: l.def.owners.map(r => seatLabel(r, lang)).join(', ') }),
        open: () => void openTarget({ level: l.def.where.level, panel: 'analyses', section: k }) })
    }
  }
  for (const [a, run] of Object.entries(g.facts.analyses)) {
    if (run?.stale) rows.push({ key: `an:${a}`, kind: t('Analysis to run again'), what: t(ANALYSIS_LABEL[a] ?? a), who: '', open: () => void openTarget({ level: 2, panel: 'analyses', section: a }) })
  }
  for (const c of [...(conflicts?.design ?? []), ...(conflicts?.analysis ?? [])].filter((c: any) => !c.resolved && !c.resolved_at)) {
    rows.push({ key: `cf:${c.id}`, kind: t('Conflict from an analysis'), what: String(c.title ?? c.code),
      who: (c.element_ids ?? []).map(elName).filter(Boolean).join(', '), open: () => void openTarget({ level: 2, panel: 'analyses', section: 'conflicts' }) })
  }
  for (const p of (Array.isArray(pending) ? pending : []).filter((p: any) => p.status === 'pending')) {
    rows.push({ key: `pc:${p.id}`, kind: t('Change waiting for its owner'), what: `${p.element_name} · ${(p.param_keys ?? []).join(', ')}`,
      who: t('Owner: {{owner}}. Asked by {{by}}', { owner: seatLabel(p.owner_seat, lang), by: `${p.by_name} (${seatLabel(p.by_seat, lang)})` }),
      open: () => useSeatStore.getState().setDrawer('review') })
  }
  for (const n of (neg?.items ?? []).filter((n: any) => n.status !== 'agreed')) {
    const issue = typeof n.issue === 'string' ? n.issue : pickText(n.issue, lang)
    rows.push({ key: `ng:${n.id}`, kind: t('Negotiation not signed by all'), what: `${n.code ?? ''} ${issue}`.trim(),
      who: (n.seats ?? []).map((s: string) => seatLabel(s, lang)).join(', '), open: () => void openTarget({ level: 2, panel: 'decide', section: 'negotiations' }) })
  }
  for (const l of (ledger?.items ?? []).filter((l: any) => l.status === 'disputed')) {
    rows.push({ key: `lg:${l.id}`, kind: t('Allocation disputed'), what: `${l.element_code} · ${l.budget_type}`,
      who: t('Owner: {{roles}}', { roles: seatLabel(l.owner_seat, lang) }), open: () => void openTarget({ level: 2, panel: 'budget' }) })
  }
  return (
    <div data-testid="conflict-board">
      <h4 className="c2o-guide__h">{t('Unsettled between subsystems')} <span className="mono c-3">{rows.length}</span></h4>
      {rows.length === 0 ? <p className="t-12 c-2">{t('Nothing is open between subsystems.')}</p> : (
        <ul className="c2o-board">
          {rows.slice(0, 40).map(r => (
            <li key={r.key}>
              <span className="t-12 c-3">{r.kind}</span>
              <span className="c2o-board__what">{r.what}</span>
              {r.who && <span className="c2o-board__who">{r.who}</span>}
              <span><Button size="sm" variant="quiet" onClick={r.open}>{t('Go there')}</Button></span>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
