/**
 * The verification matrix (winter 2027): every requirement by level with its entries, filters by
 * level, role, method and stage, gaps highlighted, exports as a table (CSV, PDF) and as the
 * se_trace requirement and VCD files. V&V view › Verification matrix.
 */
import { Fragment, useMemo, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Button, Note, Panel, Select, StatusBadge, Tag } from '../components/ui'
import { seatLabel } from '../seats/api'
import { useUIStore } from '../stores/uiStore'
import {
  GAP_TONE, LEVELS, METHODS, STAGES, downloadUrl, gapHelp, gapLabel, levelLabel, methodLabel, stageLabel, statusLabel,
  STATUS_TONE, testKindLabel, useMatrix, type Row,
} from './api'
import { ROLE_KEYS, VerificationEditor } from './VerificationEditor'
import './verification.css'

const REQ_LEVELS = ['stakeholder', 'mission', 'segment', 'system', 'interface', 'subsystem', 'unit']

function reqLevelLabel(t: (k: string, o?: any) => string, l: string): string {
  switch (l) {
    case 'stakeholder': return t('Stakeholder need')
    case 'mission': return t('Mission')
    case 'segment': return t('Segment')
    case 'system': return t('System')
    case 'interface': return t('Interface')
    case 'subsystem': return t('Subsystem')
    case 'unit': return t('Unit')
    default: return l
  }
}

export function VerificationMatrix() {
  const { t, i18n } = useTranslation()
  const lang = i18n.language.startsWith('fr') ? 'fr' : 'en'
  const studyId = useUIStore(s => s.studyId)
  const { data, isLoading } = useMatrix(studyId)
  const [level, setLevel] = useState('')
  const [role, setRole] = useState('')
  const [method, setMethod] = useState('')
  const [stage, setStage] = useState('')
  const [gapsOnly, setGapsOnly] = useState(false)
  const [open, setOpen] = useState<string | null>(null)

  const rows = useMemo(() => (data?.rows ?? []).filter(r => {
    if (level && r.level !== level) return false
    if (role && r.owner_role !== role && !r.entries.some(e => e.role === role)) return false
    if (method && !r.entries.some(e => e.method === method)) return false
    if (stage && !r.entries.some(e => e.stage === stage)) return false
    if (gapsOnly && !r.gaps.some(g => GAP_TONE[g] !== 'info')) return false
    return true
  }), [data, level, role, method, stage, gapsOnly])

  if (!studyId) return null
  if (isLoading || !data) return <p className="t-13 c-2">{t('Loading the verification matrix…')}</p>
  const s = data.summary
  const byLevel = REQ_LEVELS.map(l => [l, rows.filter(r => r.level === l)] as const).filter(([, rs]) => rs.length)
  const campaignName = (id: string | null) => {
    const c = id ? data.campaigns[id] : undefined
    return c ? `${c.code} ${lang === 'fr' ? c.name_fr || c.name : c.name}` : ''
  }

  return (
    <div className="c2o-vvm" data-testid="verification-matrix">
      <Panel title={t('Verification matrix')}
        meta={t('{{c}} of {{n}} requirements say how they are checked', { c: s.complete, n: s.requirements })}
        actions={<>
          <a className="c2o-btn c2o-btn--sm" href={downloadUrl.matrix(studyId, 'csv', lang)} download>{t('Download CSV')}</a>
          <a className="c2o-btn c2o-btn--sm" href={downloadUrl.matrix(studyId, 'pdf', lang)} download>{t('Download PDF')}</a>
          <a className="c2o-btn c2o-btn--sm" href={downloadUrl.matrix(studyId, 'se_trace', lang)} download
            title={t('Requirement and VCD case files for the se_trace tool (detailed design)')}>{t('Files for se_trace')}</a>
        </>}>
        <div className="c2o-vvm__stats" role="group" aria-label={t('Summary')}>
          <StatusBadge status={s.alarm ? 'alarm' : 'ok'}>{t('Requirements with a gap that stops the PDR line: {{n}}', { n: s.alarm })}</StatusBadge>
          <span className="t-12">{t('Entries: {{n}}', { n: s.entries })} · {t('defined: {{n}}', { n: s.defined })} · {t('in a campaign: {{n}}', { n: s.in_campaign })}</span>
          <span className="t-12">{METHODS.map(m => `${methodLabel(t, m)} ${s.by_method[m] ?? 0}`).join(' · ')}</span>
          <span className="t-12">{t('Needs with verification: {{c}} of {{n}}', { c: s.needs_complete, n: s.needs })}</span>
        </div>
        <div className="c2o-vvm__filters" role="group" aria-label={t('Filters')}>
          <Select dense className="w-auto" aria-label={t('Requirement level')} value={level} onChange={e => setLevel(e.target.value)}>
            <option value="">{t('All levels')}</option>
            {REQ_LEVELS.map(l => <option key={l} value={l}>{reqLevelLabel(t, l)}</option>)}
          </Select>
          <Select dense className="w-auto" aria-label={t('Role')} value={role} onChange={e => setRole(e.target.value)}>
            <option value="">{t('All roles')}</option>
            {ROLE_KEYS.map(r => <option key={r} value={r}>{seatLabel(r, lang)}</option>)}
          </Select>
          <Select dense className="w-auto" aria-label={t('Method')} value={method} onChange={e => setMethod(e.target.value)}>
            <option value="">{t('All methods')}</option>
            {METHODS.map(m => <option key={m} value={m}>{methodLabel(t, m)}</option>)}
          </Select>
          <Select dense className="w-auto" aria-label={t('Stage')} value={stage} onChange={e => setStage(e.target.value)}>
            <option value="">{t('All stages')}</option>
            {STAGES.map(x => <option key={x} value={x}>{stageLabel(t, x)}</option>)}
          </Select>
          <label className="c2o-vvm__check"><input type="checkbox" checked={gapsOnly} onChange={e => setGapsOnly(e.target.checked)} /> {t('Only requirements with gaps')}</label>
          <span className="t-12 c-2">{t('Shown: {{n}} of {{of}}', { n: rows.length, of: data.total })}</span>
        </div>
        {rows.length === 0 && <Note tone="info">{t('No requirement matches these filters.')}</Note>}
        <table className="c2o-vvm__table">
          <caption className="sr-only">{t('Requirements and how each will be verified')}</caption>
          <thead>
            <tr><th scope="col">{t('Code')}</th><th scope="col">{t('Requirement')}</th><th scope="col">{t('Verification entries')}</th><th scope="col">{t('Gaps')}</th><th scope="col"><span className="sr-only">{t('Edit its verification')}</span></th></tr>
          </thead>
          <tbody>
            {byLevel.map(([lv, rs]) => (
              <Fragment key={lv}>
                <tr className="c2o-vvm__group"><th scope="rowgroup" colSpan={5}>{reqLevelLabel(t, lv)} <span className="c-3">({rs.length})</span></th></tr>
                {rs.map(r => <MatrixRow key={r.id} r={r} open={open === r.id} onToggle={() => setOpen(o => (o === r.id ? null : r.id))}
                  campaignName={campaignName} studyId={studyId} />)}
              </Fragment>
            ))}
          </tbody>
        </table>
      </Panel>
    </div>
  )
}

function MatrixRow({ r, open, onToggle, campaignName, studyId }: { r: Row; open: boolean; onToggle: () => void; campaignName: (id: string | null) => string; studyId: string }) {
  const { t, i18n } = useTranslation()
  const serious = r.gaps.filter(g => GAP_TONE[g] !== 'info')
  const worst = serious.some(g => GAP_TONE[g] === 'alarm') ? 'alarm' : serious.length ? 'caution' : null
  return (
    <>
      <tr className={worst ? `c2o-vvm__row c2o-vvm__row--${worst}` : 'c2o-vvm__row'} data-testid="matrix-row" data-code={r.code}>
        <th scope="row" className="mono">{r.code}{r.must_have && <Tag accent title={t('Must-have')}>{t('must')}</Tag>}</th>
        <td className="c2o-vvm__text">{r.text}{r.owner_role && <div className="t-12 c-3">{t('Owner: {{role}}', { role: seatLabel(r.owner_role, i18n.language) })}</div>}</td>
        <td>
          {r.entries.length === 0 ? <span className="c-3 t-12">{r.offers.length ? t('suggestion waiting') : t('none')}</span> : (
            <ul className="c2o-vvm__entries">
              {r.entries.map(e => (
                <li key={e.id}>
                  <strong>{e.method ? methodLabel(t, e.method) : t('not verifiable')}</strong>
                  {e.test_kind && <span className="t-12"> ({testKindLabel(t, e.test_kind)})</span>}
                  {e.method && <span className="t-12"> · {levelLabel(t, e.level)} · {stageLabel(t, e.stage)}</span>}
                  {e.role && <span className="t-12 c-2"> · {seatLabel(e.role, i18n.language)}</span>}
                  {' '}<StatusBadge status={STATUS_TONE[e.status] ?? 'neutral'}>{statusLabel(t, e.status)}</StatusBadge>
                  {e.campaign_id && <span className="t-12 c-3"> · {campaignName(e.campaign_id)}</span>}
                </li>
              ))}
            </ul>
          )}
        </td>
        <td>{serious.length === 0 ? <StatusBadge status="ok">{t('none')}</StatusBadge> : (
          <ul className="c2o-vvm__gaplist">{serious.map(g => <li key={g} title={gapHelp(t, g)}><StatusBadge status={GAP_TONE[g]}>{gapLabel(t, g)}</StatusBadge></li>)}</ul>
        )}</td>
        <td><Button size="sm" variant="quiet" aria-expanded={open} onClick={onToggle}>{open ? t('Hide its verification') : t('Edit its verification')}<span className="sr-only"> {r.code}</span></Button></td>
      </tr>
      {open && <tr className="c2o-vvm__detail"><td colSpan={5}><VerificationEditor requirementId={r.id} studyId={studyId} /></td></tr>}
    </>
  )
}

export { LEVELS }
