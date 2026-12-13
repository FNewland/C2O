/**
 * Roles in the room (WP6, winter 2027). One card per role with the people in it (any number);
 * a person may hold several roles and switch between them from the app bar without signing out.
 * The instructor (on a laptop, the session owner) adds people to the roster, puts them in roles,
 * puts everyone in one role in one action, and prepares assignments to apply during a class.
 */
import { useMemo, useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { useUIStore } from '../stores/uiStore'
import { StatusBadge, Tag } from '../components/ui/StatusBadge'
import { askConfirm } from '../components/ui/Dialog'
import { api, pick, post, useSeatStore, type RoleView } from './api'

const enc = encodeURIComponent
const SHOW = 6

interface RosterPerson { id: string; name: string; verified: boolean; email: string; source: string; roles: string[]; status: string }
interface RolesDoc {
  roles: RoleView[]; roster: RosterPerson[]; can_assign: boolean; self_claim: boolean
  registry: { configured: boolean; class_id?: string; synced_at?: string }
}
interface Plan { id: string; name: string; assignments: Record<string, string[]>; apply_at: string | null; applied_at: string | null; people: number }

function useAct() {
  const qc = useQueryClient()
  const toast = useSeatStore(s => s.toast)
  return async (fn: () => Promise<unknown>, ok?: string) => {
    try { await fn(); if (ok) toast(ok, 'ok') } catch (e) { toast((e as Error).message, 'alarm') }
    for (const k of ['team', 'team-roles', 'team-plans']) await qc.invalidateQueries({ queryKey: [k] })
  }
}

export function RolesPanel() {
  const { t, i18n } = useTranslation()
  const studyId = useUIStore(s => s.studyId)
  const team = useSeatStore(s => s.team)
  const base = `/api/studies/${enc(studyId!)}/team`
  const q = useQuery<RolesDoc>({ queryKey: ['team-roles', studyId], queryFn: () => api(`${base}/roles`), enabled: !!studyId, refetchInterval: 10_000 })
  const act = useAct()
  const myId = team?.me?.id
  const roles = team?.roles ?? q.data?.roles ?? []
  const canAssign = !!(team?.can_assign ?? q.data?.can_assign)
  const selfClaim = team?.self_claim !== false

  return (
    <div className="stack gap-3">
      <section className="c2o-seatsec" aria-labelledby="roles-h">
        <h3 id="roles-h" className="c2o-logbook__h">{t('Roles')}</h3>
        <p className="t-12 c-2 m-0">{t('People in the same role share its permissions and see each other here. Every edit, proposal and decision is recorded with your name and the role.')}</p>
        <ul className="list-reset c2o-rolegrid">
          {roles.map(r => <RoleCard key={r.key} role={r} myId={myId} canAssign={canAssign} selfClaim={selfClaim}
            roster={q.data?.roster ?? []} base={base} lang={i18n.language} act={act} />)}
        </ul>
      </section>
      {canAssign && <AssignTools base={base} roles={roles} roster={q.data?.roster ?? []} act={act} doc={q.data} />}
    </div>
  )
}

function RoleCard({ role, myId, canAssign, selfClaim, roster, base, lang, act }: {
  role: RoleView; myId?: string; canAssign: boolean; selfClaim: boolean; roster: RosterPerson[]; base: string; lang: string
  act: ReturnType<typeof useAct>
}) {
  const { t } = useTranslation()
  const [all, setAll] = useState(false)
  const [pick1, setPick1] = useState('')
  const mine = role.people.some(p => p.person_id === myId)
  const shown = all ? role.people : role.people.slice(0, SHOW)
  const headId = `role-${role.key.replace(/[^a-z0-9]/gi, '-')}`
  return (
    <li className={`c2o-rolecard${mine ? ' is-mine' : ''}`} data-testid={`role-${role.key}`} aria-labelledby={headId}>
      <div className="flex ai-c gap-2 wrap">
        <span id={headId} className="w-600 grow">{pick(role.label, lang)}</span>
        <Tag>{t('{{count}} people', { count: role.count, defaultValue_one: '{{count}} person' })}</Tag>
        {role.count > 0 && <span className="t-12 c-3">{t('{{count}} here now', { count: role.active_count })}</span>}
      </div>
      {role.count === 0 ? <p className="t-12 c-3 m-0">{t('Nobody in this role yet.')}</p> : (
        <ul className="list-reset c2o-rolecard__people">
          {shown.map(p => (
            <li key={p.person_id} className="c2o-rolecard__person">
              <span className={`c2o-dot c2o-dot--${p.status}`} aria-hidden="true" />
              <span>{p.name}</span>
              <span className="sr-only">{p.status === 'active' ? t('active') : p.status === 'away' ? t('not signed in') : t('idle')}</span>
              {p.person_id === myId && <Tag>{t('you')}</Tag>}
              {!p.verified && <Tag>{t('unverified')}</Tag>}
              {p.editing.length > 0 && <Tag>{t('editing')}</Tag>}
              {canAssign && (
                <button type="button" className="c2o-btn c2o-btn--icon c2o-btn--sm" aria-label={t('Remove {{name}} from {{role}}', { name: p.name, role: pick(role.label, lang) })}
                  onClick={() => act(() => post(`${base}/roles/assign`, { role: role.key, person_ids: [p.person_id], mode: 'remove' }))}>×</button>
              )}
            </li>
          ))}
        </ul>
      )}
      {role.count > SHOW && (
        <button type="button" className="c2o-btn c2o-btn--quiet c2o-btn--sm" aria-expanded={all} onClick={() => setAll(!all)}>
          {all ? t('Show fewer') : t('Show all {{count}}', { count: role.count })}
        </button>
      )}
      <div className="flex gap-1 wrap ai-c">
        {mine
          ? <button type="button" className="c2o-btn c2o-btn--sm c2o-btn--quiet" onClick={() => act(async () => { for (const s of role.seats) await post(`${base}/release`, { seat: s }) })}>{t('Leave')}</button>
          : selfClaim && <button type="button" className="c2o-btn c2o-btn--sm" data-testid={`join-${role.key}`}
            onClick={() => act(() => post(`${base}/claim`, { seats: role.seats }), t('You joined the role'))}>{t('Join this role')}</button>}
        {canAssign && (
          <>
            <label className="sr-only" htmlFor={`${headId}-add`}>{t('Add a person to {{role}}', { role: pick(role.label, lang) })}</label>
            <select id={`${headId}-add`} className="c2o-select c2o-select--sm" value={pick1} onChange={e => setPick1(e.target.value)}>
              <option value="">{t('Add a person…')}</option>
              {roster.filter(p => !role.people.some(x => x.person_id === p.id)).map(p => <option key={p.id} value={p.id}>{p.name}</option>)}
            </select>
            <button type="button" className="c2o-btn c2o-btn--sm" disabled={!pick1}
              onClick={() => { const id = pick1; setPick1(''); void act(() => post(`${base}/roles/assign`, { role: role.key, person_ids: [id] })) }}>{t('Add')}</button>
            <button type="button" className="c2o-btn c2o-btn--sm" data-testid={`everyone-${role.key}`}
              onClick={async () => {
                if (!(await askConfirm(t('Put everyone on the roster in {{role}}? They keep their other roles.', { role: pick(role.label, lang) }), { confirmLabel: t('Put everyone in') }))) return
                void act(() => post(`${base}/roles/assign-all`, { role: role.key }), t('Everyone is in {{role}}', { role: pick(role.label, lang) }))
              }}>{t('Everyone')}</button>
          </>
        )}
      </div>
    </li>
  )
}

function AssignTools({ base, roles, roster, act, doc }: {
  base: string; roles: RoleView[]; roster: RosterPerson[]; act: ReturnType<typeof useAct>; doc?: RolesDoc
}) {
  const { t, i18n } = useTranslation()
  const [text, setText] = useState('')
  const [classId, setClassId] = useState(doc?.registry?.class_id || 'orbit-north-2027w')
  const plans = useQuery<{ plans: Plan[] }>({ queryKey: ['team-plans', base], queryFn: () => api(`${base}/roles/plans`) })
  const [planName, setPlanName] = useState('')
  const [planAt, setPlanAt] = useState('')
  const snapshot = useMemo(() => Object.fromEntries(roles.map(r => [r.key, r.people.map(p => p.person_id)])), [roles])
  return (
    <section className="c2o-seatsec" aria-labelledby="assign-h">
      <h3 id="assign-h" className="c2o-logbook__h">{t('People and assignments')}</h3>
      <p className="t-12 c-2 m-0">{t('{{count}} people on the roster.', { count: roster.length })}</p>
      {doc?.registry?.configured ? (
        <div className="flex gap-2 ai-e wrap">
          <label className="c2o-field">
            <span className="c2o-field__label">{t('Class in the registry')}</span>
            <input className="c2o-input" value={classId} onChange={e => setClassId(e.target.value)} />
          </label>
          <button type="button" className="c2o-btn c2o-btn--sm" onClick={() => act(() => post(`${base}/roles/sync`, { class_id: classId }), t('Roles copied from the registry'))}>
            {t('Copy roles from the registry')}
          </button>
          {doc.registry.synced_at && <span className="t-12 c-3">{t('Last copied {{at}}', { at: doc.registry.synced_at.slice(0, 16).replace('T', ' ') })}</span>}
        </div>
      ) : (
        <label className="c2o-field">
          <span className="c2o-field__label">{t('Add people (one per line: name, then an optional c2o.live address)')}</span>
          <textarea className="c2o-textarea" rows={4} value={text} onChange={e => setText(e.target.value)}
            placeholder={'Ana Ruiz\nBen Okafor, ben.okafor@c2o.live'} />
          <button type="button" className="c2o-btn c2o-btn--sm mt-1" disabled={!text.trim()}
            onClick={() => { const v = text; setText(''); void act(() => post(`${base}/roster`, { text: v }), t('Added to the roster')) }}>{t('Add to the roster')}</button>
        </label>
      )}
      <h4 className="c2o-logbook__h">{t('Prepared assignments')}</h4>
      <p className="t-12 c-2 m-0">{t('Save the roles as they are now, then change them and apply the saved set when the class moves on (for example at 19:20). A saved set with a time applies by itself.')}</p>
      <div className="flex gap-2 ai-e wrap">
        <label className="c2o-field"><span className="c2o-field__label">{t('Name')}</span>
          <input className="c2o-input" value={planName} onChange={e => setPlanName(e.target.value)} /></label>
        <label className="c2o-field"><span className="c2o-field__label">{t('Apply at (optional)')}</span>
          <input className="c2o-input" type="datetime-local" value={planAt} onChange={e => setPlanAt(e.target.value)} /></label>
        <button type="button" className="c2o-btn c2o-btn--sm" disabled={!planName.trim()}
          onClick={() => act(() => post(`${base}/roles/plans`, { name: planName.trim(), assignments: snapshot,
            apply_at: planAt ? new Date(planAt).toISOString() : null }), t('Assignments saved'))}>{t('Save the current roles')}</button>
      </div>
      <ul className="list-reset stack gap-1">
        {(plans.data?.plans ?? []).map(p => (
          <li key={p.id} className="flex gap-2 ai-c wrap t-12">
            <span className="w-600">{p.name}</span>
            <span className="c-3">{t('{{count}} people', { count: p.people })}</span>
            {p.applied_at ? <StatusBadge status="ok">{t('Applied')}</StatusBadge>
              : p.apply_at ? <StatusBadge status="info">{t('Applies {{at}}', { at: new Date(p.apply_at).toLocaleString(i18n.language) })}</StatusBadge> : null}
            <button type="button" className="c2o-btn c2o-btn--sm" onClick={() => act(() => post(`${base}/roles/plans/${p.id}/apply`, {}), t('Assignments applied'))}>{t('Apply now')}</button>
            <button type="button" className="c2o-btn c2o-btn--sm c2o-btn--quiet" onClick={() => act(() => api(`${base}/roles/plans/${p.id}`, { method: 'DELETE' }))}>{t('Delete')}</button>
          </li>
        ))}
      </ul>
    </section>
  )
}
