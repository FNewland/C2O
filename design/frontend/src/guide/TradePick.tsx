/**
 * The team chooses which candidates of a trade tool to compare (WP7, winter 2027).
 *
 * One selection feeds both the trade ("Compare these in a trade", options lettered A, B, C … in
 * table order) and the decision record ("Record the decision"); once the trade exists, the
 * decision record shows the trade's own options. See guide/tradeOptions.ts.
 */
import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { Button, Note, StatusBadge } from '../components/ui'
import { useSeatStore } from '../seats/api'
import { useLogbookUI } from '../logbook/store'
import { openTarget } from './open'
import { useUIStore } from '../stores/uiStore'
import { useGuide } from './useFacts'
import { INPUTS } from './gating'
import { pickText } from './content'
import {
  chosenOptions, decisionOptions, decisionOptionsFromTrade, selectionProblem, tradeFromTool, tradePayload, type CandidateRow,
} from './tradeOptions'

export function PickBox({ row, picked, toggle, other }: { row: CandidateRow; picked: string[]; toggle: (key: string) => void; other?: string }) {
  const { t } = useTranslation()
  return (
    <input type="checkbox" className="c2o-pick__box" checked={picked.includes(row.key)} onChange={() => toggle(row.key)}
      aria-label={t('Compare {{name}}', { name: row.label })} data-testid={`pick-${row.key}`}
      title={row.duplicateOf ? t('Same orbit as {{name}}', { name: other ?? '' }) : undefined} />
  )
}

export function TradePick({ studyId, tool, title, rows, picked, setPicked, decision, capture, rests }: {
  studyId: string | null; tool: 'orbit' | 'ground'; title: string
  rows: CandidateRow[]; picked: string[]; setPicked: (keys: string[]) => void
  /** catalogue decision the trade ends in */
  decision: string
  /** capture point of the decision catalogue (decide:orbit-trade …) */
  capture: string
  /** inputs the tool's numbers rest on (shown when nobody has confirmed them) */
  rests: string[]
}) {
  const { t, i18n } = useTranslation()
  const qc = useQueryClient()
  const toast = useSeatStore(s => s.toast)
  const guide = useGuide()
  const [busy, setBusy] = useState(false)
  const { data: trades } = useQuery<{ items: Array<{ id: string; state: any }> }>({
    queryKey: ['trades', studyId], queryFn: () => fetch(`/api/studies/${studyId}/trades`).then(r => (r.ok ? r.json() : { items: [] })), enabled: !!studyId,
  })
  const existing = tradeFromTool(trades?.items ?? [], tool)
  const chosen = chosenOptions(rows, picked)
  const problem = selectionProblem(rows, picked)
  const tr = (s: string) => t(s)
  const unconfirmed = rests.filter(k => guide.ready && !(guide.facts.inputs[k] === 'defined' || guide.facts.inputs[k] === 'default_accepted'))

  const make = async () => {
    if (!studyId) return
    setBusy(true)
    try {
      const res = await fetch(`/api/studies/${studyId}/trades/from-tool`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ tool, title, options: tradePayload(chosen, tr) }),
      })
      if (!res.ok) throw new Error(String(res.status))
      const it = await res.json()
      void qc.invalidateQueries({ queryKey: ['trades', studyId] })
      void qc.invalidateQueries({ queryKey: ['trades-summary', studyId] })
      toast(t('Trade {{id}} made with {{n}} options. Write the criteria, their sources and weights, then score and decide.', { id: it.id, n: chosen.length }), 'ok')
      void openTarget({ level: useUIStore.getState().currentLevel, panel: 'decide', section: 'trades' })
    } catch (e) { toast(t('The trade could not be made ({{msg}}).', { msg: (e as Error).message }), 'alarm') } finally { setBusy(false) }
  }
  const record = () => {
    const options = existing ? decisionOptionsFromTrade(existing.state) : decisionOptions(chosen, null, tr)
    const sel = existing?.state?.decision?.selected
    useLogbookUI.getState().recordDecision({
      decision, capture, options,
      ...(sel ? { choice: options.find(o => o.chosen)?.name ?? String(sel) } : {}),
      ...(existing?.state?.decision?.rationale ? { rationale: String(existing.state.decision.rationale) } : {}),
    } as any)
  }

  return (
    <div data-testid={`trade-pick-${tool}`}>
      {unconfirmed.length > 0 && (
        <Note tone="caution" className="mt-1">
          {t('These numbers are computed from values nobody has confirmed yet: {{inputs}}. Treat the scores as a first look.', { inputs: unconfirmed.map(k => pickText(INPUTS[k]?.label, i18n.language)).join('; ') })}
        </Note>
      )}
      <div className="c2o-pick">
        <StatusBadge status={problem ? 'nodata' : 'ok'}>{t('{{n}} chosen to compare', { n: chosen.length })}</StatusBadge>
        {chosen.length > 0 && <span className="t-12 c-2">{chosen.map(o => `${o.id} ${o.label}`).join(' · ')}</span>}
        <Button size="sm" variant="primary" busy={busy} onClick={() => void make()} data-testid={`make-trade-${tool}`}
          disabledReason={problem === 'few' ? t('Tick at least two candidates to compare') : problem === 'many' ? t('Tick at most eight candidates') : undefined}>
          {t('Compare these in a trade')}
        </Button>
        {picked.length > 0 && <Button size="sm" variant="quiet" onClick={() => setPicked([])}>{t('Clear')}</Button>}
        <Button size="sm" onClick={record} data-testid={`record-${tool}`}
          disabledReason={!existing && problem === 'few' ? t('Tick the candidates you considered first, or make the trade') : undefined}>
          {t('Record the decision')}
        </Button>
      </div>
      {existing && (
        <p className="t-12 c-2 m-0">
          {t('Trade {{id}} holds {{n}} options. The decision record uses the same list.', { id: existing.id, n: (existing.state?.options ?? []).length })}{' '}
          <Button size="sm" variant="quiet" onClick={() => void openTarget({ level: useUIStore.getState().currentLevel, panel: 'decide', section: 'trades' })}>{t('Open the trade')}</Button>
        </p>
      )}
    </div>
  )
}
