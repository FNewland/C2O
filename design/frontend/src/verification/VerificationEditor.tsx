/**
 * The verification of one requirement (winter 2027): its entries, the starting suggestion the
 * tool offers (never an entry until a person accepts or changes it; the server logs the choice),
 * "cannot be verified as written", how the children roll up, and the gaps.
 * Opened under a requirement row (workbench/RequirementsPanel.tsx) and from the matrix.
 */
import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { ArmButton, Button, Field, Input, Note, Select, StatusBadge, Tag, Textarea } from '../components/ui'
import { seatLabel, useSeatStore } from '../seats/api'
import {
  GAP_TONE, LEVELS, METHODS, STAGES, STATUS_TONE, TEST_KINDS, describe, gapHelp, gapLabel, levelLabel, methodLabel,
  stageLabel, statusLabel, testKindLabel, useRequirementVerification, useVerificationWrite,
  type Entry, type Offer, type Row,
} from './api'
import './verification.css'

export const ROLE_KEYS = ['customer', 'team_leader', 'systems_engineer', 'mission_analyst', 'payload_lead', 'power_engineer',
  'aocs_engineer', 'comms_engineer', 'thermal_engineer', 'structures_engineer', 'propulsion_engineer', 'cost_engineer']
const MODELS = ['design files', 'BB', 'EM', 'flat-sat', 'QM', 'PFM', 'FM', 'ground segment', 'flight']

type Draft = Partial<Entry> & { offer?: Offer }

function blank(role: string | null): Draft {
  return { method: null, test_kind: null, level: null, stage: null, activity: '', acceptance_criterion: '', role, item_model: '', facility: '', status: 'planned', evidence_ref: '', waiver_reason: '' }
}

export function VerificationEditor({ requirementId, studyId, compact }: { requirementId: string; studyId: string | null; compact?: boolean }) {
  const { t, i18n } = useTranslation()
  const lang = i18n.language
  const { data: row, isLoading } = useRequirementVerification(requirementId)
  const w = useVerificationWrite(studyId)
  const toast = useSeatStore(s => s.toast)
  const active = useSeatStore(s => s.team?.me?.active ?? null)
  const [draft, setDraft] = useState<Draft | null>(null)
  const [editing, setEditing] = useState<string | null>(null)
  const [noneOpen, setNoneOpen] = useState(false)
  const [reason, setReason] = useState('')
  if (isLoading || !row) return <p className="t-12 c-3">{t('Loading verification…')}</p>

  const fail = (e: unknown) => toast((e as Error).message, 'alarm')
  const save = async () => {
    if (!draft) return
    const body: Record<string, unknown> = { ...draft }
    delete body.id
    try {
      if (editing) await w.patch.mutateAsync({ id: editing, body })
      else await w.add.mutateAsync({ rid: requirementId, body })
      setDraft(null); setEditing(null)
    } catch (e) { fail(e) }
  }
  const accept = async (o: Offer) => {
    try {
      await w.add.mutateAsync({ rid: requirementId, body: { method: o.method, level: o.level, stage: o.stage, test_kind: o.test_kind, role: active, offer: o } })
      toast(t('Suggestion accepted and logged. Now say what will be done and what passes.'), 'ok')
    } catch (e) { fail(e) }
  }
  const real = row.entries.filter(e => e.method)
  const noMethod = row.entries.find(e => !e.method)

  return (
    <section className="c2o-vv" aria-label={t('Verification of {{code}}', { code: row.code })} data-testid="verification-editor">
      <div className="c2o-vv__head">
        <h4 className="c2o-vv__title">{t('Verification')}</h4>
        {row.complete
          ? <StatusBadge status={row.gaps.some(g => GAP_TONE[g] === 'alarm') ? 'alarm' : 'ok'}>{t('Entries: {{n}}', { n: real.length })}</StatusBadge>
          : <StatusBadge status="alarm">{t('not complete')}</StatusBadge>}
        {row.measure && <span className="t-12 c-2">{t('Measure: {{m}}', { m: row.measure })}</span>}
      </div>

      {row.gaps.filter(g => g !== 'offer_open').length > 0 && (
        <ul className="c2o-vv__gaps" aria-label={t('Gaps')}>
          {row.gaps.filter(g => g !== 'offer_open').map(g => (
            <li key={g}><StatusBadge status={GAP_TONE[g] ?? 'caution'}>{gapLabel(t, g)}</StatusBadge> <span className="t-12">{gapHelp(t, g)}</span></li>
          ))}
        </ul>
      )}

      {real.length > 0 && (
        <ol className="c2o-vv__entries">
          {real.map(e => (
            <li key={e.id} className="c2o-vv__entry" data-testid="verification-entry">
              <div className="c2o-vv__line">
                <strong>{describe(t, e)}</strong>
                <StatusBadge status={STATUS_TONE[e.status] ?? 'neutral'}>{statusLabel(t, e.status)}</StatusBadge>
                {e.role && <Tag>{seatLabel(e.role, lang)}</Tag>}
                {e.item_model && <Tag mono>{e.item_model}</Tag>}
              </div>
              <dl className="c2o-vv__dl">
                <div><dt>{t('What will be done')}</dt><dd>{e.activity || <span className="c-3">{t('not written yet')}</span>}</dd></div>
                <div><dt>{t('Success criterion')}</dt><dd>{e.acceptance_criterion || <span className="c-3">{t('not written yet')}</span>}</dd></div>
                {e.facility && <div><dt>{t('Facilities or tools')}</dt><dd>{e.facility}</dd></div>}
                {e.evidence_ref && <div><dt>{t('Evidence')}</dt><dd>{e.evidence_ref}</dd></div>}
                {e.waiver_reason && <div><dt>{t('Reason for the waiver')}</dt><dd>{e.waiver_reason}</dd></div>}
              </dl>
              {!compact && (
                <div className="row gap-1">
                  <Button size="sm" variant="quiet" onClick={() => { setEditing(e.id); setDraft({ ...e, level: e.level === 'system' ? 'spacecraft' : e.level }) }}>{t('Edit entry')}</Button>
                  <ArmButton variant="quiet" size="sm" label={t('Remove')} armedLabel={t('Remove this entry')} onConfirm={() => { void w.remove.mutateAsync(e.id).catch(fail) }} />
                </div>
              )}
            </li>
          ))}
        </ol>
      )}
      {noMethod && (
        <Note tone="alarm">{t('Recorded as not verifiable as written ({{who}}): {{why}}', { who: noMethod.decided_by ?? '', why: noMethod.waiver_reason })}
          {' '}<ArmButton variant="quiet" size="sm" label={t('Withdraw')} armedLabel={t('Withdraw this record')} onConfirm={() => { void w.remove.mutateAsync(noMethod.id).catch(fail) }} /></Note>
      )}

      {row.entries.length === 0 && row.offers.length > 0 && !draft && (
        <div className="c2o-vv__offer" data-testid="verification-offer">
          <p className="t-12 m-0">{row.offers[0].source === 'generated'
            ? t('The V&V analysis offers a starting point. Nothing is decided until a person accepts or changes it.')
            : t('A starting suggestion from the requirement’s type and level. Nothing is decided until you accept or change it.')}</p>
          <ul>
            {row.offers.map((o, i) => (
              <li key={i}>
                <span><strong>{describe(t, o)}</strong> <span className="t-12 c-2">{lang.startsWith('fr') ? o.why.fr : o.why.en}</span></span>
                <span className="row gap-1">
                  <Button size="sm" onClick={() => void accept(o)}>{t('Accept')}</Button>
                  <Button size="sm" variant="quiet" onClick={() => { setEditing(null); setDraft({ ...blank(active), method: o.method, level: o.level, stage: o.stage, test_kind: o.test_kind, offer: o }) }}>{t('Change it')}</Button>
                </span>
              </li>
            ))}
          </ul>
          <Button size="sm" variant="quiet" onClick={() => w.decline.mutateAsync({ rid: requirementId }).catch(fail)}>{t('Discard the suggestion')}</Button>
        </div>
      )}

      {draft ? (
        <EntryForm draft={draft} setDraft={setDraft} row={row} editing={!!editing} busy={w.add.isPending || w.patch.isPending}
          onSave={() => void save()} onCancel={() => { setDraft(null); setEditing(null) }} />
      ) : !compact && (
        <div className="row gap-2 wrap">
          <Button size="sm" variant="primary" onClick={() => { setEditing(null); setDraft(blank(active)) }} data-testid="verification-add">{t('+ Add a verification entry')}</Button>
          {!noMethod && <Button size="sm" variant="quiet" onClick={() => setNoneOpen(o => !o)} aria-expanded={noneOpen}>{t('It cannot be verified as written')}</Button>}
        </div>
      )}
      {noneOpen && !draft && (
        <div className="c2o-vv__none">
          <Field label={t('Why can it not be checked? (the requirement then needs rewriting)')}>
            <Textarea rows={2} value={reason} maxLength={1000} onChange={e => setReason(e.target.value)} />
          </Field>
          <Button size="sm" disabledReason={!reason.trim() ? t('Give the reason first') : undefined}
            onClick={() => w.none.mutateAsync({ rid: requirementId, reason }).then(() => { setNoneOpen(false); setReason('') }).catch(fail)}>{t('Record it')}</Button>
        </div>
      )}

      <RollupLine row={row} />
    </section>
  )
}

function RollupLine({ row }: { row: Row }) {
  const { t } = useTranslation()
  const r = row.rollup
  if (!r.children_total) return null
  return (
    <div className="c2o-vv__rollup" data-testid="verification-rollup">
      <p className="t-12 m-0">{t('Requirements under it: {{v}} of {{n}} have verification; below it the checks reach: {{levels}}.', {
        v: r.children_verified, n: r.children_total, levels: r.below_levels.map(l => levelLabel(t, l)).join(', ') || t('nothing yet') })}</p>
      <ul className="c2o-vv__kids">
        {r.children.map(c => (
          <li key={c.id}><span className="mono">{c.code}</span> {c.entries
            ? <span className="t-12">{c.methods.map(m => methodLabel(t, m)).join(', ')} · {c.levels.map(l => levelLabel(t, l)).join(', ')} · {c.stages.map(s => stageLabel(t, s)).join(', ')}</span>
            : <StatusBadge status="nodata">{t('no verification yet')}</StatusBadge>}</li>
        ))}
      </ul>
    </div>
  )
}

function EntryForm({ draft, setDraft, row, editing, busy, onSave, onCancel }: {
  draft: Draft; setDraft: (d: Draft) => void; row: Row; editing: boolean; busy: boolean; onSave: () => void; onCancel: () => void
}) {
  const { t, i18n } = useTranslation()
  const lang = i18n.language
  const set = (k: keyof Draft, v: unknown) => setDraft({ ...draft, [k]: v === '' ? null : v })
  const listId = `vv-models-${row.id}`
  return (
    <form className="c2o-vv__form" aria-label={editing ? t('Edit verification entry') : t('New verification entry')}
      onSubmit={e => { e.preventDefault(); onSave() }} data-testid="verification-form">
      {draft.offer && <Note tone="info">{t('Started from the suggestion: {{s}}. Your change is logged as a decision.', { s: describe(t, draft.offer) })}</Note>}
      <div className="c2o-vv__grid">
        <Field label={t('Method')}>
          <Select dense value={draft.method ?? ''} onChange={e => set('method', e.target.value)} required>
            <option value="">{t('Choose a method')}</option>
            {METHODS.map(m => <option key={m} value={m}>{methodLabel(t, m)}</option>)}
          </Select>
        </Field>
        {draft.method === 'T' && (
          <Field label={t('Kind of test (software: unit, integration, system)')}>
            <Select dense value={draft.test_kind ?? ''} onChange={e => set('test_kind', e.target.value)}>
              <option value="">{t('not said')}</option>
              {TEST_KINDS.map(k => <option key={k} value={k}>{testKindLabel(t, k)}</option>)}
            </Select>
          </Field>
        )}
        <Field label={t('Level where it is done')}>
          <Select dense value={draft.level ?? ''} onChange={e => set('level', e.target.value)}>
            <option value="">{t('Choose a level')}</option>
            {LEVELS.map(l => <option key={l} value={l}>{levelLabel(t, l)}</option>)}
          </Select>
        </Field>
        <Field label={t('Stage')}>
          <Select dense value={draft.stage ?? ''} onChange={e => set('stage', e.target.value)}>
            <option value="">{t('Choose a stage')}</option>
            {STAGES.map(s => <option key={s} value={s}>{stageLabel(t, s)}</option>)}
          </Select>
        </Field>
        <Field label={t('Responsible role')}>
          <Select dense value={draft.role ?? ''} onChange={e => set('role', e.target.value)}>
            <option value="">{t('Choose a role')}</option>
            {ROLE_KEYS.map(r => <option key={r} value={r}>{seatLabel(r, lang)}</option>)}
          </Select>
        </Field>
        <Field label={t('Model or item')} help={t('Design files, breadboard, EM, flat-sat, PFM, flight model…')}>
          <Input dense list={listId} value={draft.item_model ?? ''} onChange={e => set('item_model', e.target.value)} />
        </Field>
        <datalist id={listId}>{MODELS.map(m => <option key={m} value={m} />)}</datalist>
      </div>
      <Field label={t('What will be done (one sentence)')}>
        <Input dense value={draft.activity ?? ''} maxLength={400} onChange={e => set('activity', e.target.value)} />
      </Field>
      <Field label={t('Success criterion')} help={row.measure ? t('From the requirement’s measure: {{m}}', { m: row.measure }) : t('Write the result that passes. A test needs one.')}>
        <Input dense value={draft.acceptance_criterion ?? ''} maxLength={400} onChange={e => set('acceptance_criterion', e.target.value)} />
      </Field>
      <Field label={t('Facilities or tools')}>
        <Input dense value={draft.facility ?? ''} maxLength={160} onChange={e => set('facility', e.target.value)} />
      </Field>
      <div className="c2o-vv__grid">
        <Field label={t('Status')}>
          <Select dense value={draft.status ?? 'planned'} onChange={e => set('status', e.target.value)}>
            {['planned', 'defined', 'in_progress', 'passed', 'failed', 'waived'].map(s => <option key={s} value={s}>{statusLabel(t, s)}</option>)}
          </Select>
        </Field>
        {draft.status === 'passed' && (
          <Field label={t('Evidence (report, record or run)')}><Input dense value={draft.evidence_ref ?? ''} onChange={e => set('evidence_ref', e.target.value)} /></Field>
        )}
        {draft.status === 'waived' && (
          <Field label={t('Reason for the waiver')}><Input dense value={draft.waiver_reason ?? ''} onChange={e => set('waiver_reason', e.target.value)} /></Field>
        )}
      </div>
      <div className="row gap-2">
        <Button type="submit" size="sm" variant="primary" busy={busy}
          disabledReason={!draft.method ? t('Choose a method first') : !draft.level ? t('Choose the level') : !draft.stage ? t('Choose the stage') : undefined}>
          {t('Save entry')}</Button>
        <Button size="sm" onClick={onCancel}>{t('Cancel')}</Button>
      </div>
    </form>
  )
}

/** The short state shown on a requirement row: "2 entries", "no verification yet", "not verifiable". */
export function VerificationChip({ row, onOpen, open }: { row: { entries: number; complete: boolean; alarm: boolean; unverifiable: boolean } | undefined; onOpen: () => void; open: boolean }) {
  const { t } = useTranslation()
  const status = !row ? 'nodata' : row.unverifiable || row.alarm ? 'alarm' : row.complete ? 'ok' : 'caution'
  const text = !row || row.entries === 0
    ? (row?.unverifiable ? t('not verifiable as written') : t('verification: how?'))
    : t('Checks: {{n}}', { n: row.entries })
  return (
    <button type="button" className="c2o-vv__chip" onClick={onOpen} aria-expanded={open} data-testid="verification-chip">
      <StatusBadge status={status as any}>{text}</StatusBadge>
    </button>
  )
}
