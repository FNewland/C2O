/**
 * Test plan builder (winter 2027): verification entries grouped into campaigns that the team edits
 * (move, split, merge, name, order, owner role, dependencies, plan text), shared campaigns agreed by
 * every role involved, the model philosophy recorded as a team decision, and the draft test plan.
 * The tool assembles and orders; the team decides. V&V view › Test plan.
 */
import { useMemo, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Button, Disclosure, Field, Input, Note, Panel, Select, StatusBadge, Tag, Textarea } from '../components/ui'
import { seatLabel, useSeatStore } from '../seats/api'
import { useUIStore } from '../stores/uiStore'
import {
  STAGES, describe, downloadUrl, levelLabel, philosophyLabel, stageLabel, useTestPlan, useVerificationWrite,
  type Campaign, type TestPlan,
} from './api'
import { ROLE_KEYS } from './VerificationEditor'
import './verification.css'

export function TestPlanBuilder() {
  const { t, i18n } = useTranslation()
  const lang = i18n.language.startsWith('fr') ? 'fr' : 'en'
  const studyId = useUIStore(s => s.studyId)
  const { data: tp, isLoading } = useTestPlan(studyId)
  const w = useVerificationWrite(studyId)
  const toast = useSeatStore(s => s.toast)
  const [mergeSel, setMergeSel] = useState<string[]>([])
  if (!studyId) return null
  if (isLoading || !tp) return <p className="t-13 c-2">{t('Loading the test plan…')}</p>
  const fail = (e: unknown) => toast((e as Error).message, 'alarm')
  const name = (c: Campaign) => (lang === 'fr' ? c.name_fr || c.name : c.name)
  const ids = tp.campaigns.map(c => c.id)
  const move = (id: string, dir: -1 | 1) => {
    const i = ids.indexOf(id)
    const j = i + dir
    if (j < 0 || j >= ids.length) return
    const next = [...ids]
    ;[next[i], next[j]] = [next[j], next[i]]
    w.order.mutateAsync(next).catch(fail)
  }

  return (
    <div className="c2o-tpb" data-testid="test-plan-builder">
      <Panel title={t('Test plan')} meta={t('{{n}} campaigns · {{a}} agreed · {{u}} entries in no campaign', { n: tp.summary.campaigns, a: tp.summary.agreed, u: tp.summary.unassigned })}
        actions={<>
          <Button size="sm" variant="primary" busy={w.propose.isPending} onClick={() => w.propose.mutateAsync().then(() => toast(t('Groupings proposed. Read them, change them, then agree.'), 'ok')).catch(fail)}
            disabledReason={tp.summary.entries === 0 ? t('Write verification entries on the requirements first') : undefined} data-testid="tp-propose">
            {tp.campaigns.length ? t('Group the entries in no campaign') : t('Propose groupings')}</Button>
          <a className="c2o-btn c2o-btn--sm" href={downloadUrl.draft(studyId, 'pdf', lang)} download data-testid="tp-draft-pdf">{t('Draft test plan (PDF)')}</a>
          <a className="c2o-btn c2o-btn--sm" href={downloadUrl.draft(studyId, 'md', lang)} download>{t('Draft test plan (Markdown)')}</a>
        </>}>
        <Note tone="info">{t('SpaceCDF groups the entries by method, kind of test, level, stage and model, and orders them (unit before subsystem before spacecraft; qualification before acceptance; vibration before thermal vacuum). The team decides: rename, move, split, merge, reorder, and each role in a shared campaign agrees to it.')}</Note>
        <Philosophy tp={tp} />
        <FlowDiagram tp={tp} name={name} />
        {tp.problems.length > 0 && (
          <Note tone="caution" role="status">
            <strong>{t('Order to check')}</strong>
            <ul>{tp.problems.map((p, i) => {
              const a = tp.campaigns.find(c => c.id === p.first)
              const b = tp.campaigns.find(c => c.id === p.then)
              return <li key={i}>{p.code === 'stage_order'
                ? t('{{a}} (a later stage) comes before {{b}}.', { a: a ? `${a.code} ${name(a)}` : '', b: b ? `${b.code} ${name(b)}` : '' })
                : t('{{a}} (a higher level) comes before {{b}}.', { a: a ? `${a.code} ${name(a)}` : '', b: b ? `${b.code} ${name(b)}` : '' })}</li>
            })}</ul>
          </Note>
        )}
        {mergeSel.length >= 2 && (
          <div className="row gap-2 ai-c">
            <Button size="sm" onClick={() => w.merge.mutateAsync({ ids: mergeSel }).then(() => setMergeSel([])).catch(fail)}>{t('Merge the {{n}} selected campaigns', { n: mergeSel.length })}</Button>
            <Button size="sm" variant="quiet" onClick={() => setMergeSel([])}>{t('Clear the selection')}</Button>
          </div>
        )}
        <ol className="c2o-tpb__list">
          {tp.campaigns.map((c, i) => (
            <li key={c.id}>
              <CampaignCard c={c} tp={tp} name={name} first={i === 0} last={i === tp.campaigns.length - 1} onMove={d => move(c.id, d)}
                selected={mergeSel.includes(c.id)} onSelect={on => setMergeSel(s => (on ? [...s, c.id] : s.filter(x => x !== c.id)))} />
            </li>
          ))}
        </ol>
        {tp.unassigned.length > 0 && <Unassigned tp={tp} name={name} />}
        <Disclosure summary={t('Files for the detailed-design tools')}>
          <p className="t-12">{t('Procedure skeletons for ait_kit (one per test campaign) and the AIT schedule for mfg, built from the campaigns in your order.')}</p>
          <div className="row gap-2">
            <a className="c2o-btn c2o-btn--sm" href={downloadUrl.handoff(studyId, 'ait_kit')} download>{t('Procedure skeletons (ait_kit)')}</a>
            <a className="c2o-btn c2o-btn--sm" href={downloadUrl.handoff(studyId, 'mfg')} download>{t('AIT schedule (mfg)')}</a>
          </div>
        </Disclosure>
      </Panel>
    </div>
  )
}

function Philosophy({ tp }: { tp: TestPlan }) {
  const { t, i18n } = useTranslation()
  const studyId = useUIStore(s => s.studyId)
  const w = useVerificationWrite(studyId)
  const toast = useSeatStore(s => s.toast)
  const [choice, setChoice] = useState('')
  const [why, setWhy] = useState('')
  const [edit, setEdit] = useState(false)
  const p = tp.plan
  if (p.philosophy && !edit) {
    return (
      <div className="c2o-tpb__phil" data-testid="tp-philosophy">
        <h4 className="c2o-guide__h">{t('Model philosophy')}</h4>
        <p className="m-0"><strong>{philosophyLabel(t, p.philosophy)}</strong> · <span className="t-12">{p.decided_role
          ? t('Decided by {{by}} ({{role}}) on {{at}}', { by: p.decided_by ?? '', role: seatLabel(p.decided_role, i18n.language), at: (p.decided_at ?? '').slice(0, 10) })
          : t('Decided by {{by}} on {{at}}', { by: p.decided_by ?? '', at: (p.decided_at ?? '').slice(0, 10) })}</span></p>
        <p className="t-12 m-0">{p.rationale}</p>
        <Button size="sm" variant="quiet" onClick={() => { setEdit(true); setChoice(p.philosophy ?? ''); setWhy('') }}>{t('Change the decision')}</Button>
      </div>
    )
  }
  return (
    <fieldset className="c2o-tpb__phil" data-testid="tp-philosophy">
      <legend className="c2o-guide__h">{t('Model philosophy: a team decision')}</legend>
      <p className="t-12 m-0">{t('Which models will you build, and which one flies? Decide together; the draft plan quotes your reason (book V1 §3.1).')}</p>
      {['protoflight', 'prototype', 'hybrid'].map(ph => (
        <label key={ph} className="c2o-tpb__radio"><input type="radio" name="philosophy" value={ph} checked={choice === ph} onChange={() => setChoice(ph)} /> {philosophyLabel(t, ph)}</label>
      ))}
      <Field label={t('Why this philosophy (cost, risk, schedule, heritage)')}><Textarea rows={2} value={why} onChange={e => setWhy(e.target.value)} /></Field>
      <div className="row gap-2">
        <Button size="sm" variant="primary" disabledReason={!choice ? t('Choose a philosophy') : !why.trim() ? t('Give the reason first') : undefined}
          onClick={() => w.philosophy.mutateAsync({ philosophy: choice, rationale: why }).then(() => { setEdit(false); toast(t('Decision recorded in the team decision log.'), 'ok') }).catch(e => toast((e as Error).message, 'alarm'))}>
          {t('Record the decision')}</Button>
        {edit && <Button size="sm" variant="quiet" onClick={() => setEdit(false)}>{t('Cancel')}</Button>}
      </div>
    </fieldset>
  )
}

const STAGE_CLASS: Record<string, string> = { development: 'dev', qualification: 'qual', acceptance: 'acc', pre_launch: 'pre', in_orbit: 'iov' }

function FlowDiagram({ tp, name }: { tp: TestPlan; name: (c: Campaign) => string }) {
  const { t } = useTranslation()
  if (!tp.campaigns.length) return null
  const code = (id: string) => tp.campaigns.find(c => c.id === id)?.code ?? '?'
  return (
    <figure className="c2o-tpb__flow" aria-labelledby="tp-flow-cap">
      <figcaption id="tp-flow-cap" className="c2o-guide__h">{t('Test flow, in your order')}</figcaption>
      <ol className="c2o-tpb__flowlist">
        {tp.campaigns.map(c => (
          <li key={c.id} className={`c2o-tpb__node c2o-tpb__node--${STAGE_CLASS[c.stage] ?? 'dev'}`}>
            <span className="mono">{c.code}</span> {name(c)}
            <span className="t-12 c-2"> · {stageLabel(t, c.stage)}</span>
            {c.depends_on.length > 0 && <span className="t-12"> · {t('needs {{list}}', { list: c.depends_on.map(code).join(', ') })}</span>}
          </li>
        ))}
      </ol>
      <p className="t-12 c-3 m-0">{t('Colour shows the stage; the text says it too.')}</p>
    </figure>
  )
}

function CampaignCard({ c, tp, name, first, last, onMove, selected, onSelect }: {
  c: Campaign; tp: TestPlan; name: (c: Campaign) => string; first: boolean; last: boolean; onMove: (d: -1 | 1) => void
  selected: boolean; onSelect: (on: boolean) => void
}) {
  const { t, i18n } = useTranslation()
  const lang = i18n.language
  const studyId = useUIStore(s => s.studyId)
  const w = useVerificationWrite(studyId)
  const toast = useSeatStore(s => s.toast)
  const team = useSeatStore(s => s.team)
  const active = team?.enabled ? team?.me?.active ?? null : null
  const [sel, setSel] = useState<string[]>([])
  const [target, setTarget] = useState('')
  const [rename, setRename] = useState<string | null>(null)
  const [plan, setPlan] = useState(c.plan)
  const [soloRole, setSoloRole] = useState('')
  const fail = (e: unknown) => toast((e as Error).message, 'alarm')
  const entries = c.entry_ids.map(id => tp.entries[id]).filter(Boolean)
  const req = (rid: string) => tp.requirements[rid]?.code ?? rid
  const canAgree = team?.enabled ? !!active && c.agreement.roles.includes(active) && !c.agreement.agreed.includes(active) : true
  const others = tp.campaigns.filter(x => x.id !== c.id)
  const titleId = `tp-c-${c.id}`
  return (
    <article className="c2o-tpb__card" aria-labelledby={titleId} data-testid="tp-campaign" data-code={c.code}>
      <header className="c2o-tpb__cardhead">
        <label className="c2o-tpb__mergebox"><input type="checkbox" checked={selected} onChange={e => onSelect(e.target.checked)} /><span className="sr-only">{t('Select {{code}} to merge', { code: c.code })}</span></label>
        {rename === null ? (
          <h4 id={titleId} className="c2o-tpb__title"><span className="mono">{c.code}</span> {name(c)}</h4>
        ) : (
          <form className="row gap-1 grow" onSubmit={e => { e.preventDefault(); w.patchCampaign.mutateAsync({ id: c.id, body: lang.startsWith('fr') ? { name_fr: rename } : { name: rename } }).then(() => setRename(null)).catch(fail) }}>
            <Input dense aria-label={t('Name of {{code}}', { code: c.code })} value={rename} onChange={e => setRename(e.target.value)} autoFocus />
            <Button size="sm" type="submit">{t('Save')}</Button>
          </form>
        )}
        <span className="row gap-1">
          {rename === null && <Button size="sm" variant="quiet" onClick={() => setRename(name(c))}>{t('Rename')}</Button>}
          <Button size="sm" variant="quiet" disabledReason={first ? t('Already first') : undefined} onClick={() => onMove(-1)} aria-label={t('Move {{code}} earlier', { code: c.code })}>↑</Button>
          <Button size="sm" variant="quiet" disabledReason={last ? t('Already last') : undefined} onClick={() => onMove(1)} aria-label={t('Move {{code}} later', { code: c.code })}>↓</Button>
        </span>
      </header>
      <div className="c2o-tpb__tags">
        <Tag>{stageLabel(t, c.stage)}</Tag><Tag>{levelLabel(t, c.level)}</Tag>{c.model && <Tag mono>{c.model}</Tag>}
        {c.origin === 'proposed' && <Tag accent>{t('proposed by SpaceCDF')}</Tag>}
        {c.order_problems.length > 0 && <StatusBadge status="caution">{t('needs a campaign placed after it')}</StatusBadge>}
      </div>
      {(lang.startsWith('fr') ? c.reason.fr : c.reason.en) && <p className="t-12 c-2 m-0">{lang.startsWith('fr') ? c.reason.fr : c.reason.en}</p>}

      <div className="c2o-tpb__agree" data-testid="tp-agreement">
        <span className="t-12">{c.agreement.shared ? t('Shared by {{n}} roles. Each agrees:', { n: c.agreement.roles.length }) : t('Agreement:')}</span>
        {c.agreement.roles.map(r => (
          <StatusBadge key={r} status={c.agreement.agreed.includes(r) ? 'ok' : 'nodata'}>{seatLabel(r, lang)} {c.agreement.agreed.includes(r) ? t('agreed') : t('not yet')}</StatusBadge>
        ))}
        {team?.enabled ? (
          canAgree && <Button size="sm" onClick={() => w.agree.mutateAsync({ id: c.id }).catch(fail)}>{t('Agree for {{role}}', { role: seatLabel(active ?? '', lang) })}</Button>
        ) : c.agreement.missing.length > 0 && (
          <span className="row gap-1">
            <Select dense aria-label={t('Role that agrees')} value={soloRole} onChange={e => setSoloRole(e.target.value)}>
              <option value="">{t('Role…')}</option>
              {c.agreement.missing.map(r => <option key={r} value={r}>{seatLabel(r, lang)}</option>)}
            </Select>
            <Button size="sm" disabledReason={!soloRole ? t('Choose the role that agrees') : undefined} onClick={() => w.agree.mutateAsync({ id: c.id, role: soloRole }).then(() => setSoloRole('')).catch(fail)}>{t('Agree')}</Button>
          </span>
        )}
        {c.agreement.complete && <StatusBadge status="ok">{t('agreed by every role')}</StatusBadge>}
      </div>

      <table className="c2o-tpb__entries">
        <caption className="sr-only">{t('Entries in {{code}}', { code: c.code })}</caption>
        <thead><tr><th scope="col"><span className="sr-only">{t('Select')}</span></th><th scope="col">{t('Requirement')}</th><th scope="col">{t('Verification')}</th><th scope="col">{t('Role')}</th></tr></thead>
        <tbody>
          {entries.map(e => (
            <tr key={e.id}>
              <td><input type="checkbox" aria-label={t('Select the entry of {{code}}', { code: req(e.requirement_id) })} checked={sel.includes(e.id)} onChange={ev => setSel(s => (ev.target.checked ? [...s, e.id] : s.filter(x => x !== e.id)))} /></td>
              <th scope="row" className="mono">{req(e.requirement_id)}</th>
              <td>{describe(t, e)}<div className="t-12 c-2">{e.activity}</div></td>
              <td className="t-12">{e.role ? seatLabel(e.role, lang) : '-'}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {sel.length > 0 && (
        <div className="row gap-1 wrap ai-c">
          <Select dense aria-label={t('Move the selected entries to')} value={target} onChange={e => setTarget(e.target.value)}>
            <option value="">{t('Move to…')}</option>
            {others.map(o => <option key={o.id} value={o.id}>{o.code} {name(o)}</option>)}
            <option value="__none">{t('No campaign')}</option>
          </Select>
          <Button size="sm" disabledReason={!target ? t('Choose where they go') : undefined}
            onClick={() => (target === '__none' ? w.move.mutateAsync({ id: c.id, remove: sel }) : w.move.mutateAsync({ id: target, add: sel })).then(() => { setSel([]); setTarget('') }).catch(fail)}>{t('Move')}</Button>
          <Button size="sm" disabledReason={sel.length === entries.length ? t('Keep at least one entry here') : undefined}
            onClick={() => w.split.mutateAsync({ id: c.id, entry_ids: sel, name: `${name(c)} (2)` }).then(() => setSel([])).catch(fail)}>{t('Split them into a new campaign')}</Button>
        </div>
      )}

      <Disclosure summary={t('Owner, dependencies and plan text')}>
        <div className="c2o-vv__grid">
          <Field label={t('Owner role')}>
            <Select dense value={c.owner_role ?? ''} onChange={e => w.patchCampaign.mutateAsync({ id: c.id, body: { owner_role: e.target.value || null } }).catch(fail)}>
              <option value="">{t('Choose a role')}</option>
              {ROLE_KEYS.map(r => <option key={r} value={r}>{seatLabel(r, lang)}</option>)}
            </Select>
          </Field>
          <Field label={t('Stage')}>
            <Select dense value={c.stage} onChange={e => w.patchCampaign.mutateAsync({ id: c.id, body: { stage: e.target.value } }).catch(fail)}>
              {STAGES.map(s => <option key={s} value={s}>{stageLabel(t, s)}</option>)}
            </Select>
          </Field>
        </div>
        <fieldset className="c2o-tpb__deps">
          <legend className="t-12">{t('Needs first')}</legend>
          {others.map(o => (
            <label key={o.id} className="c2o-tpb__dep"><input type="checkbox" checked={c.depends_on.includes(o.id)}
              onChange={e => w.patchCampaign.mutateAsync({ id: c.id, body: { depends_on: e.target.checked ? [...c.depends_on, o.id] : c.depends_on.filter(x => x !== o.id) } }).catch(fail)} /> <span className="mono">{o.code}</span> {name(o)}</label>
          ))}
        </fieldset>
        <form onSubmit={e => { e.preventDefault(); w.patchCampaign.mutateAsync({ id: c.id, body: { plan } }).then(() => toast(t('Saved. The roles of this campaign agree again.'), 'ok')).catch(fail) }}>
          <Field label={t('Objectives')}><Textarea rows={2} value={plan.objectives} onChange={e => setPlan({ ...plan, objectives: e.target.value })} /></Field>
          <Field label={t('Set-up')}><Textarea rows={2} value={plan.setup} onChange={e => setPlan({ ...plan, setup: e.target.value })} /></Field>
          <Field label={t('Success criteria')}><Textarea rows={2} value={plan.success} onChange={e => setPlan({ ...plan, success: e.target.value })} /></Field>
          <Field label={t('Risks')}><Textarea rows={2} value={plan.risks} onChange={e => setPlan({ ...plan, risks: e.target.value })} /></Field>
          <Field label={t('Duration (working days)')}><Input dense type="number" min={0} value={plan.duration_wd ?? ''} onChange={e => setPlan({ ...plan, duration_wd: e.target.value ? Number(e.target.value) : null })} /></Field>
          <Button size="sm" type="submit">{t('Save the plan text')}</Button>
        </form>
      </Disclosure>
    </article>
  )
}

function Unassigned({ tp, name }: { tp: TestPlan; name: (c: Campaign) => string }) {
  const { t } = useTranslation()
  const studyId = useUIStore(s => s.studyId)
  const w = useVerificationWrite(studyId)
  const toast = useSeatStore(s => s.toast)
  const [target, setTarget] = useState<Record<string, string>>({})
  const entries = useMemo(() => tp.unassigned.map(id => tp.entries[id]).filter(Boolean), [tp])
  return (
    <section aria-labelledby="tp-loose" className="c2o-tpb__loose">
      <h4 id="tp-loose" className="c2o-guide__h">{t('Entries in no campaign')}</h4>
      <ul>
        {entries.map(e => (
          <li key={e.id} className="row gap-1 ai-c wrap">
            <span className="mono">{tp.requirements[e.requirement_id]?.code ?? e.requirement_id}</span> <span>{describe(t, e)}</span>
            <Select dense aria-label={t('Campaign for this entry')} value={target[e.id] ?? ''} onChange={ev => setTarget(x => ({ ...x, [e.id]: ev.target.value }))}>
              <option value="">{t('Move to…')}</option>
              {tp.campaigns.map(c => <option key={c.id} value={c.id}>{c.code} {name(c)}</option>)}
            </Select>
            <Button size="sm" disabledReason={!target[e.id] ? t('Choose where it goes') : undefined}
              onClick={() => w.move.mutateAsync({ id: target[e.id], add: [e.id] }).catch(err => toast((err as Error).message, 'alarm'))}>{t('Move')}</Button>
          </li>
        ))}
      </ul>
    </section>
  )
}
