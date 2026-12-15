/**
 * BudgetPanel — budget allocation and rollup for the elements at this level.
 *
 * Picture first (C2O brief §1.1): the parent's value against its allocation,
 * then one bar per child on a shared scale. The detail table (allocations,
 * nominal, maturity margin, quantities) is one click deeper.
 *
 * ECSS vocabulary (ECSS-E-ST-10C / ECSS-M-ST-10C): nominal = current best
 * estimate; maturity margin = the per-element margin for design maturity;
 * allocation = the value apportioned from the level above; margin to
 * allocation = (allocation − nominal with margin) / allocation.
 *
 * Where a budget applies (logic audit 2026-12-14; the server holds the rule in
 * services/budget_levels.py and says so in `applicable_kinds`): mass and power
 * belong to the space segment and the levels below it; cost is carried at every
 * level; data is read end to end (mission, space, ground, user, operations).
 * At a level where a kind does not apply its tab is not offered. A value stored
 * there by an earlier version is shown as "set aside" and can be moved to the
 * space segment or removed; it is never deleted without the person's action.
 */
import { useState, useCallback, useEffect, useMemo } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import i18n from '../i18n'
import { useUIStore } from '../stores/uiStore'
import { useWhereSection } from '../where/where'
import { displayElementName } from './BlocksPanel'
import { isSpaceSegment } from './blockLevels'
import { RecordDecision } from '../logbook'
import { alreadyShown, apiErrorFrom, refusalText } from '../seats/api'
import { Button, DataTable, Disclosure, MarginBar, MarginBarKey, Note, NoData, Panel, Tabs, fmtNum, tabPanelProps, type Column } from '../components/ui'
import { ProjectPanel } from './ProjectPanel'
import { AllocationLedger } from './AllocationLedger'

const API = '/api'

/** System line: caution below the system margin of the gate in preparation (20 % when the server names none). Element lines: caution when within 5 % of their allocation. */
const ELEMENT_CAUTION_PCT = 5

/** Budget → the workbook decision it backs (decision_catalogue.yaml). */
const BUDGET_DECISION: Record<BudgetKind, string> = {
  mass: 'D-2.4-MASS', power: 'D-2.4-POWER', data: 'D-3.3-DATA', cost: 'D-4.4-COST',
}
const BUDGET_CAPTURE: Record<BudgetKind, string> = {
  mass: 'budget:mass', power: 'budget:power', data: 'budget:data', cost: 'budget:cost',
}

type BudgetKind = 'mass' | 'power' | 'data' | 'cost'

// English text is the i18n key
const BUDGET_TYPES: Array<{ id: BudgetKind; label: string; unit: string; digits: number }> = [
  { id: 'mass', label: 'Mass', unit: 'kg', digits: 2 },
  { id: 'power', label: 'Power', unit: 'W', digits: 1 },
  { id: 'data', label: 'Data', unit: 'Mbps', digits: 3 },
  { id: 'cost', label: 'Cost', unit: 'kEUR', digits: 0 },
]

interface BudgetLine {
  element_id: string; name: string; nominal: number; with_margin: number; margin_pct: number
  maturity_category?: string | null
  quantity: number; per_unit: number; allocation: number | null; allocation_per_unit: number | null
  /** false on a line that is shown and not added (data carried onward by a ground or user segment) */
  counts_in_total?: boolean
  power_avg_w?: number; power_peak_w?: number; duty_cycle?: number | null
  data_rate_mbps?: number; volume_per_orbit_mb?: number; data_volume_gb_per_day?: number
}

export function BudgetPanel() {
  const { t } = useTranslation()
  const studyId = useUIStore(s => s.studyId)
  const focusElementId = useUIStore(s => s.focusElementId)
  const [activeBudget, setActiveBudget] = useState<BudgetKind>('mass')
  useWhereSection('budget', sec => { if (sec === 'mass' || sec === 'power' || sec === 'data' || sec === 'cost') setActiveBudget(sec as BudgetKind) })
  const [autoBusy, setAutoBusy] = useState(false)
  const qc = useQueryClient()

  const { data: allElements = [] } = useQuery({
    queryKey: ['elements', studyId],
    queryFn: () => fetch(`${API}/studies/${studyId}/elements`).then(r => r.json()),
    enabled: !!studyId, structuralSharing: false, refetchInterval: 3000,
  })
  const targetId = focusElementId || allElements.find((e: any) => !e.parent_id)?.id
  const drillInto = useUIStore(s => s.drillInto)

  // Constellation context: an ancestor with quantity > 1 means per-spacecraft values.
  const constellationQty = useMemo(() => {
    if (!focusElementId) return 1
    let current = allElements.find((e: any) => e.id === focusElementId)
    while (current) {
      if ((current.quantity || 1) > 1) return current.quantity
      current = current.parent_id ? allElements.find((e: any) => e.id === current.parent_id) : null
    }
    return 1
  }, [focusElementId, allElements])

  const { data: budget } = useQuery({
    queryKey: ['budget', targetId, activeBudget],
    queryFn: () => fetch(`${API}/elements/${targetId}/budget/${activeBudget}`).then(r => r.json()),
    enabled: !!targetId,
    structuralSharing: false,
    refetchInterval: 3000,  // live multi-user updates
  })

  // W1.08: the study roll-up (services/rollup.py) gives the two power figures side by side —
  // the sum of the units' ON powers and the orbit average from the Modes energy balance.
  // The mass limit (CubeSat Design Specification or the study's mass target) comes from the same roll-up.
  const { data: rollup } = useQuery({
    queryKey: ['rollup', studyId],
    queryFn: () => fetch(`${API}/studies/${studyId}/rollup`).then(r => (r.ok ? r.json() : null)),
    enabled: !!studyId && (activeBudget === 'power' || activeBudget === 'mass'),
    refetchInterval: 5000,
  })
  const ruMass: { limit_kg?: number | null; limit_source?: string | null; total_dry_kg?: number; system_margin_percent?: number; system_margin_source?: string; ladder_percent?: number; nominal_dry_kg?: number; harness_kg?: number; harness_modelled_kg?: number } | null = rollup?.mass ?? null

  // Kinds the server offers at this element; an older server sends none and every tab stays.
  const applicableKinds: BudgetKind[] | null = Array.isArray(budget?.applicable_kinds)
    ? BUDGET_TYPES.map(b => b.id).filter(k => (budget.applicable_kinds as string[]).includes(k)) : null
  useEffect(() => {
    if (applicableKinds && applicableKinds.length && !applicableKinds.includes(activeBudget)) setActiveBudget(applicableKinds[0])
  }, [applicableKinds?.join(','), activeBudget])  // eslint-disable-line react-hooks/exhaustive-deps
  const shownTypes = applicableKinds && applicableKinds.length ? BUDGET_TYPES.filter(b => applicableKinds.includes(b.id)) : BUDGET_TYPES
  const hiddenKinds = BUDGET_TYPES.filter(b => !shownTypes.includes(b))

  // Allocations kept from before the level rule: on record, checked against nothing.
  const { data: studyAllocations = [] } = useQuery({
    queryKey: ['budget', 'allocations', studyId],
    queryFn: () => fetch(`${API}/studies/${studyId}/allocations`).then(r => (r.ok ? r.json() : [])),
    enabled: !!studyId, refetchInterval: 10000,
  })
  const setAside: Array<{ budget_type: string; allocation_value: number; unit?: string }> =
    (Array.isArray(studyAllocations) ? studyAllocations : []).filter((a: any) => a.applicable === false && a.element_id === targetId)
  // Where mass and power budgets start: the server's list (space segments, or the spacecraft of an
  // older tree without segments); an older server sends none and the space segments are found here.
  const spaceSegments: Array<{ id: string; name: string; element_type?: string }> = useMemo(
    () => (Array.isArray(budget?.space_roots)
      ? (budget.space_roots as any[]).map(r => ({ id: r.element_id, name: r.name, element_type: r.element_type }))
      : allElements.filter((e: any) => !e.deleted_at && e.element_type === 'segment' && isSpaceSegment(allElements, e.id))),
    [allElements, budget?.space_roots])
  const [asideBusy, setAsideBusy] = useState(false)
  const [asideError, setAsideError] = useState<string | null>(null)
  const actOnSetAside = useCallback(async (kind: string, action: 'move' | 'remove') => {
    setAsideBusy(true); setAsideError(null)
    try {
      const res = action === 'move'
        ? await fetch(`${API}/elements/${targetId}/allocations/${kind}/move`, {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ to_element_id: spaceSegments[0]?.id }),
          })
        : await fetch(`${API}/elements/${targetId}/allocations/${kind}`, { method: 'DELETE' })
      if (!res.ok) {
        const body = await res.json().catch(() => null)
        const msg = body?.detail?.message
        setAsideError((msg && typeof msg === 'object' && (msg[i18n.language === 'fr' ? 'fr' : 'en'] ?? msg.en))
          || (body ? refusalText(res.status, body) : i18n.t('The change was not saved.')))
      }
    } finally {
      // UI audit: busy until the lists are fetched again, so a second click sees the new state
      await qc.invalidateQueries({ queryKey: ['budget'] })
      setAsideBusy(false)
    }
  }, [targetId, spaceSegments, qc])
  const ruPower: { sum_on_power_w?: number; orbit_average_w?: number | null; orbit_average_with_margin_w?: number | null; system_margin_percent?: number; worst_mode_w?: number | null; worst_mode_name?: string | null } | null = rollup?.power ?? null

  const bt = BUDGET_TYPES.find(b => b.id === activeBudget)!

  const [allocError, setAllocError] = useState<string | null>(null)
  const setAllocation = useCallback(async (elementId: string, value: number) => {
    setAllocError(null)
    const res = await fetch(`${API}/elements/${elementId}/allocations`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ budget_type: activeBudget, allocation_value: value, unit: bt.unit, source: 'manual', rationale: '' }),
    })
    // UI audit: a refused allocation used to leave the old value with no word
    if (!res.ok && res.status !== 202) {
      const e = await apiErrorFrom(res)
      if (!alreadyShown(e)) setAllocError(t('The allocation was not saved: {{message}}', { message: e.message }))
    }
    await qc.invalidateQueries({ queryKey: ['budget'] })
  }, [activeBudget, bt.unit, qc, t])

  if (!targetId) {
    return <div className="c2o-pane c2o-pane--empty c-2">{t('Add a mission element first.')}</div>
  }

  const lines: BudgetLine[] = budget?.lines || []
  const counted = lines.filter(l => l.counts_in_total !== false)
  const totalChildAlloc = counted.reduce((s, l) => s + (l.allocation || 0), 0)
  const parentAlloc: number | null = budget?.allocation ?? null
  const unallocated = parentAlloc != null && totalChildAlloc > 0 ? parentAlloc - totalChildAlloc : null
  const unallocatedLines = counted.filter(l => l.nominal > 0 && l.allocation == null)
  const targetEl = allElements.find((e: any) => e.id === targetId)
  const notApplicable = budget?.applicable === false
  const sysMargin: { gate?: string | null; percent?: number } | null = budget?.system_margin ?? null
  const kindWord = (k: string) => t(BUDGET_TYPES.find(b => b.id === k)?.label ?? k).toLowerCase()
  const scaleMax = Math.max(0, ...lines.map(l => Math.max(l.allocation ?? 0, l.with_margin ?? 0)))
  const parentName = budget?.element_name ? displayElementName(budget.element_name, t) : t('Parent')
  const kindLabel = t(bt.label)

  const autoAllocate = async () => {
    setAutoBusy(true)
    try {
      for (const line of unallocatedLines) {
        // Allocation = nominal with margin + 10 %
        await setAllocation(line.element_id, Math.round(line.with_margin * 1.1 * 100) / 100)
      }
    } finally { setAutoBusy(false) }
  }

  return (
    <div className="c2o-pane stack gap-4">
      <div className="row wrap gap-3">
        <Tabs idBase="budget" variant="segmented" label={t('Budget type')} value={activeBudget} onChange={setActiveBudget}
          items={shownTypes.map(b => ({ id: b.id, label: t(b.label) }))} />
        {constellationQty > 1 && (
          <span className="t-12 c-2">{t('Per spacecraft, ×{{qty}} in the constellation', { qty: constellationQty })}</span>
        )}
        <span className="grow" />
        <RecordDecision decision={BUDGET_DECISION[activeBudget]} capture={BUDGET_CAPTURE[activeBudget]}
          context={{ element: parentName }}
          prefill={() => {
            const u = bt.unit
            const marginPct = parentAlloc && budget?.sum_with_margin != null
              ? Math.round(((parentAlloc - budget.sum_with_margin) / parentAlloc) * 1000) / 10 : null
            return {
              options: lines.map(l => ({
                name: displayElementName(l.name, t) + (l.quantity > 1 ? ` ×${l.quantity}` : ''),
                values: {
                  [t('nominal')]: l.nominal,
                  [t('with margin')]: l.with_margin,
                  ...(l.allocation != null ? { [t('allocation')]: l.allocation } : {}),
                  [t('maturity margin %')]: l.margin_pct,
                },
              })),
              evidence: [
                { label: t('{{name}}: nominal', { name: parentName }), value: budget?.sum_nominal ?? 0, unit: u },
                { label: t('{{name}}: with maturity margin', { name: parentName }), value: budget?.sum_with_margin ?? 0, unit: u },
                ...(parentAlloc != null ? [{ label: t('{{name}}: allocation', { name: parentName }), value: parentAlloc, unit: u }] : []),
                ...(marginPct != null ? [{ label: t('Margin to allocation'), value: marginPct, unit: '%' }] : []),
                ...(activeBudget === 'power' && budget?.total_avg_power != null ? [{ label: t('Average of the units'), value: budget.total_avg_power, unit: 'W' }, { label: t('Sum of unit peaks'), value: budget.total_peak_power, unit: 'W' }] : []),
                ...(activeBudget === 'power' && ruPower ? [{ label: t('Sum of ON powers'), value: ruPower.sum_on_power_w ?? 0, unit: 'W' }, ...(ruPower.orbit_average_w != null ? [{ label: `${t('Orbit average')} (${t('Modes')})`, value: ruPower.orbit_average_w, unit: 'W' }] : [])] : []),
                ...(activeBudget === 'data' && budget?.total_data_volume_gb_per_day != null ? [{ label: t('Volume per day'), value: budget.total_data_volume_gb_per_day, unit: 'GB' }] : []),
              ],
              margin_impact: marginPct != null
                ? (sysMargin?.percent != null
                  ? t('{{kind}} margin to allocation: {{pct}} % (system margin at {{gate}}: {{sys}} %, added to the nominal value)', { kind: kindLabel, pct: marginPct, gate: String(sysMargin.gate ?? '').toUpperCase() || '—', sys: sysMargin.percent })
                  : t('{{kind}} margin to allocation: {{pct}} %', { kind: kindLabel, pct: marginPct }))
                : t('{{kind}}: no allocation set, so no margin to allocation yet', { kind: kindLabel }),
            }
          }} />
        {unallocatedLines.length > 0 && (
          <Button size="sm" onClick={autoAllocate} busy={autoBusy}
            title={t('Sets each missing allocation to its nominal with margin, plus 10 %')}>
            {autoBusy ? t('Allocating...') : t('Allocate the {{n}} unallocated (+10 %)', { n: unallocatedLines.length })}
          </Button>
        )}
      </div>

      {/* Kinds that do not apply at this level, and where they are held */}
      {hiddenKinds.length > 0 && (
        <div className="row wrap gap-3 t-12 c-2" data-testid="budget-level-note">
          <span className="measure">
            {hiddenKinds.some(b => b.id === 'mass' || b.id === 'power')
              && t('Mass and power budgets belong to the space segment and the levels below it. The launch capacity limits the mass of the space segment; power is generated and used on board. No other segment takes a share of either.')}
            {/* UI audit: at the launch segment both apply; the data sentence was not shown there */}
            {hiddenKinds.some(b => b.id === 'data') && <>{' '}{t('The launch segment carries no mission data, so it has no data budget.')}</>}
          </span>
          {spaceSegments.length > 0 && targetEl?.element_type === 'mission' && spaceSegments.map(seg => (
            <Button key={seg.id} size="sm" onClick={() => drillInto(seg.id, seg.name, seg.element_type)}>
              {t('Open {{name}}', { name: displayElementName(seg.name, t) })}
            </Button>
          ))}
        </div>
      )}
      {setAside.map(a => (
        <Note key={a.budget_type} tone="caution">
          <span data-testid={`budget-set-aside-${a.budget_type}`}>
            {t('An allocation of {{value}} {{unit}} ({{kind}}) was recorded on {{name}} before budgets were limited to the levels where they apply. It is kept on record and is compared with nothing.', {
              value: fmtNum(a.allocation_value, 2), unit: a.unit || '', kind: kindWord(a.budget_type), name: parentName })}
          </span>{' '}
          {spaceSegments.length === 1 && a.budget_type !== 'data' && (
            <Button size="sm" busy={asideBusy} onClick={() => actOnSetAside(a.budget_type, 'move')}>
              {t('Move it to {{name}}', { name: displayElementName(spaceSegments[0].name, t) })}
            </Button>
          )}{' '}
          <Button size="sm" busy={asideBusy} onClick={() => actOnSetAside(a.budget_type, 'remove')}>{t('Remove it')}</Button>
        </Note>
      ))}
      {asideError && <Note tone="alarm" role="alert">{asideError}</Note>}
      {allocError && <Note tone="alarm" role="alert">{allocError}</Note>}

      {notApplicable ? (
        <Note>{budget?.reason?.[i18n.language === 'fr' ? 'fr' : 'en'] ?? ''}</Note>
      ) : (
      <div {...tabPanelProps('budget', activeBudget)} className="stack gap-4">
        {/* Level 1: the parent against its allocation */}
        <section aria-label={t('{{name}}: {{kind}} budget', { name: parentName, kind: kindLabel })} className="stack gap-2">
          {activeBudget === 'data' ? <DailyDataClosure closure={budget?.daily_closure ?? null} /> : (
          <MarginBar lead label={parentName} nominal={budget?.sum_nominal ?? null} withMargin={budget?.sum_with_margin ?? null}
            allocation={parentAlloc} unit={bt.unit} digits={bt.digits} cautionBelowPct={sysMargin?.percent ?? 20} />
          )}
          <div className="row wrap gap-4 t-12 c-3" hidden={activeBudget === 'data'}>
            <span className="row gap-1">
              {t('Allocation')}
              <AllocationInput currentValue={parentAlloc} onSet={v => setAllocation(targetId, v)} unit={bt.unit} label={t('Allocation for {{name}}', { name: parentName })} />
              {bt.unit}
            </span>
            {activeBudget === 'power' && budget?.total_avg_power != null && (
              <span title={t('Every unit at its own peak at the same moment: a figure no mode reaches. The simultaneous peak is the worst mode of the Modes tab.')}>
                {t('Average of the units')} <span className="mono c-v t-13">{fmtNum(budget.total_avg_power, 1)}</span> W · {t('Sum of unit peaks')} <span className="mono c-v t-13" data-testid="budget-sum-unit-peaks">{fmtNum(budget.total_peak_power, 1)}</span> W
              </span>
            )}
          </div>
          {activeBudget === 'power' && ruPower && (
            <div className="row wrap gap-4 t-12 c-3" data-testid="budget-power-figures">
              <span title={t('Every space unit counted as if it were always on (power × quantity, most detailed level only)')}>
                {t('Sum of ON powers')} <span className="mono c-v t-13" data-testid="budget-sum-on-power">{fmtNum(ruPower.sum_on_power_w ?? 0, 2)}</span> W
              </span>
              <span title={t('Load averaged over the operational orbit from the Modes tab (nominal, imaging and downlink modes weighted by their share of the orbit)')}>
                {t('Orbit average')} ({t('Modes')}){' '}
                {ruPower.orbit_average_w != null ? (
                  <>
                    <span className="mono c-v t-13" data-testid="budget-orbit-average">{fmtNum(ruPower.orbit_average_w, 2)}</span> W
                    {ruPower.orbit_average_with_margin_w != null && (
                      <> · {t('{{value}} W with the {{pct}} % system margin', { value: fmtNum(ruPower.orbit_average_with_margin_w, 2), pct: ruPower.system_margin_percent ?? 0 })}</>
                    )}
                  </>
                ) : <span className="c-3">{t('no operational modes yet')}</span>}
              </span>
              {ruPower.worst_mode_w != null && (
                <span data-testid="budget-worst-mode" title={t('The highest load of any one mode of the Modes tab, nominal: what the spacecraft draws at once.')}>
                  {t('Simultaneous peak (worst mode, {{mode}})', { mode: ruPower.worst_mode_name ?? '' })}{' '}
                  <span className="mono c-v t-13">{fmtNum(ruPower.worst_mode_w, 2)}</span> W
                </span>
              )}
            </div>
          )}
          {activeBudget === 'data' && budget?.total_data_rate_mbps != null && (
            <div className="row wrap gap-4 t-12 c-3" data-testid="budget-data-inputs-note">
              <span className="measure">{t('The table below lists each block’s data rate and duty. These are inputs: the sum of the rates is no budget, and the daily closure above is what the gates check.')}</span>
              {lines.some(l => l.counts_in_total === false) && (
                <span>{t('The total is the data produced on board; the other segments carry the same data onward and are not added.')}</span>
              )}
            </div>
          )}
          {/* The launch limit constrains the spacecraft; nothing shares it out between segments. */}
          {activeBudget === 'mass' && ruMass?.limit_kg != null && (targetEl?.element_type === 'segment' || targetEl?.element_type === 'system') && (
            <p className="t-12 c-3 m-0 measure" data-testid="budget-mass-limit">
              {t('Mass limit {{limit}} kg ({{source}}). The launch sets this limit on each spacecraft; it is compared with the mass with margins of the spacecraft, {{total}} kg (estimate, maturity margins, harness allowance less the harness already modelled, system margin).', {
                limit: fmtNum(ruMass.limit_kg, 2),
                source: String(ruMass.limit_source ?? '').startsWith('cds:')
                  ? t('CubeSat Design Specification, {{ff}}', { ff: String(ruMass.limit_source).slice(4) })
                  : t('mass target of the study'),
                total: fmtNum(ruMass.total_dry_kg ?? 0, 2) })}
            </p>
          )}
          {budget?.system_margin && (
            <p className="t-12 c-3 m-0 measure" data-testid="budget-system-margin">
              {/* Owner ruling 2026-12-14 (P1, P2): on the space segment and the spacecraft the mass total is
                  the one "mass with margins" of the roll-up; the margin is the study's hold where larger. */}
              {activeBudget === 'mass' && ruMass?.total_dry_kg != null && (targetEl?.element_type === 'segment' || targetEl?.element_type === 'system')
                ? t('System margin at {{gate}}: {{pct}} % ({{label}}), on top of the maturity margins and the harness allowance; mass with margins {{total}} kg.', {
                    gate: String(budget.system_margin.gate ?? '').toUpperCase() || '—', pct: ruMass.system_margin_percent ?? budget.system_margin.percent,
                    label: budget.system_margin.source === 'study_hold'
                      ? t('study hold; ladder {{pct}} %', { pct: budget.system_margin.ladder_percent })
                      : (budget.system_margin.label?.[i18n.language === 'fr' ? 'fr' : 'en'] ?? ''),
                    total: fmtNum(ruMass.total_dry_kg, 2) })
                : t('System margin at {{gate}}: {{pct}} % ({{label}}), on top of the maturity margins; total with system margin {{total}} {{unit}}.', {
                    gate: String(budget.system_margin.gate ?? '').toUpperCase() || '—', pct: budget.system_margin.percent,
                    label: budget.system_margin.source === 'study_hold'
                      ? t('study hold; ladder {{pct}} %', { pct: budget.system_margin.ladder_percent })
                      : (budget.system_margin.label?.[i18n.language === 'fr' ? 'fr' : 'en'] ?? ''),
                    total: fmtNum((budget.sum_with_margin ?? 0) * (1 + (budget.system_margin.percent ?? 0) / 100), bt.digits), unit: bt.unit })}{' '}
              {budget.system_margin.convention?.text?.[i18n.language === 'fr' ? 'fr' : 'en']}
            </p>
          )}
          {unallocated != null && Math.abs(unallocated) > 1e-9 && (
            unallocated < 0
              ? <Note tone="caution">{t('Child allocations total {{sum}} {{unit}}, {{over}} {{unit}} more than the {{alloc}} {{unit}} allocated to {{name}}.', { sum: fmtNum(totalChildAlloc, bt.digits), over: fmtNum(-unallocated, bt.digits), alloc: fmtNum(parentAlloc!, bt.digits), unit: bt.unit, name: parentName })}</Note>
              : <Note>{t('{{value}} {{unit}} unallocated to children', { value: fmtNum(unallocated, bt.digits), unit: bt.unit })}</Note>
          )}
        </section>

        {/* Level 2: each child against its own allocation, on one scale */}
        <Panel title={t('By element')} meta={t('{{count}} elements', { count: lines.length, defaultValue_one: '{{count}} element' })} actions={lines.length > 0 ? <MarginBarKey /> : undefined}>
          {lines.length === 0 ? (
            <p className="t-13 c-2 m-0">{t('No child elements. Add elements in the Blocks panel first.')}</p>
          ) : (
            <div className="c2o-mbar-list">
              {lines.map(l => (
                <MarginBar key={l.element_id}
                  label={(l.quantity > 1 ? `${displayElementName(l.name, t)} ×${l.quantity}` : displayElementName(l.name, t))
                    + (l.counts_in_total === false ? ` (${t('carried onward; left out of the total')})` : '')}
                  nominal={l.nominal} withMargin={l.with_margin} allocation={l.allocation}
                  unit={bt.unit} digits={bt.digits} scaleMax={scaleMax} cautionBelowPct={ELEMENT_CAUTION_PCT} />
              ))}
            </div>
          )}
        </Panel>

        {/* Level 3: the numbers */}
        {lines.length > 0 && (
          <Disclosure summary={t('Detail table')} meta={t('allocations, nominal, maturity margin')} ruled>
            <BudgetTable kind={activeBudget} unit={bt.unit} digits={bt.digits} lines={lines} budget={budget} totalChildAlloc={totalChildAlloc} onSet={setAllocation} />
          </Disclosure>
        )}

        {/* wave 3 (3.A2): the allocations each owner seat signs up to, for this budget */}
        {activeBudget !== 'cost' && <AllocationLedger studyId={studyId} budget={activeBudget} />}
        {activeBudget !== 'cost' && (
          <Disclosure summary={t('Performance allocations')} meta={t('pointing, registration, timing')} ruled>
            <AllocationLedger studyId={studyId} budget="performance" />
          </Disclosure>
        )}

        {/* W11a: the project view (schedule, WBS, long-lead items, bottom-up cost) under Cost */}
        {activeBudget === 'cost' && <ProjectPanel studyId={studyId} />}
      </div>
      )}
    </div>
  )
}

function BudgetTable({ kind, unit, digits, lines, budget, totalChildAlloc, onSet }: {
  kind: BudgetKind; unit: string; digits: number; lines: BudgetLine[]; budget: any; totalChildAlloc: number
  onSet: (id: string, v: number) => void
}) {
  const { t } = useTranslation()
  const nd = <NoData label={t('no data')} />
  const num = (v: number | null | undefined, d = digits) => (v != null && v > 0 ? fmtNum(v, d) : nd)
  const name: Column<BudgetLine> = { key: 'name', header: t('Element'), render: l => <span className="w-500">{displayElementName(l.name, t)}</span>, sort: l => l.name }
  const qty: Column<BudgetLine> = { key: 'qty', header: t('Qty'), num: true, render: l => (l.quantity > 1 ? `×${l.quantity}` : ''), sort: l => l.quantity }
  const alloc: Column<BudgetLine> = {
    key: 'alloc', header: t('Allocation ({{unit}})', { unit }), num: true, sort: l => l.allocation,
    render: l => <AllocationInput currentValue={l.allocation} onSet={v => onSet(l.element_id, v)} unit={unit} label={t('Allocation for {{name}}', { name: displayElementName(l.name, t) })} />,
    foot: totalChildAlloc > 0 ? fmtNum(totalChildAlloc, digits) : '',
  }
  const mgn: Column<BudgetLine> = {
    key: 'mgn', header: t('Maturity margin'), num: true, sort: l => l.margin_pct,
    render: l => <span title={t('Margin policy category A–D (ESA margin philosophy 1.3)')}>{l.maturity_category ? `${l.maturity_category} · ` : ''}{l.margin_pct} %</span>,
  }

  let columns: Column<BudgetLine>[]
  if (kind === 'power') {
    columns = [name, alloc,
      { key: 'avg', header: t('Avg (W)'), num: true, render: l => num(l.power_avg_w, 2), sort: l => l.power_avg_w, foot: fmtNum(budget?.total_avg_power ?? 0, 2) },
      { key: 'peak', header: t('Unit peak (W)'), num: true, render: l => num(l.power_peak_w, 2), sort: l => l.power_peak_w, foot: fmtNum(budget?.total_peak_power ?? 0, 2) },
      { key: 'duty', header: t('Duty %'), num: true, render: l => (l.duty_cycle != null ? `${(l.duty_cycle * 100).toFixed(0)} %` : nd), sort: l => l.duty_cycle },
      mgn, qty]
  } else if (kind === 'data') {
    columns = [name,
      { key: 'rate', header: t('Data Rate (Mbps)'), num: true, render: l => num(l.data_rate_mbps, 3), sort: l => l.data_rate_mbps, foot: fmtNum(budget?.total_data_rate_mbps ?? 0, 3) },
      { key: 'duty', header: t('Duty %'), num: true, render: l => (l.duty_cycle != null ? `${(l.duty_cycle * 100).toFixed(0)} %` : nd), sort: l => l.duty_cycle },
      { key: 'orbit', header: t('Vol/Orbit (MB)'), num: true, render: l => num(l.volume_per_orbit_mb, 2), sort: l => l.volume_per_orbit_mb, foot: fmtNum(lines.reduce((s, l) => s + (l.volume_per_orbit_mb || 0), 0), 2) },
      { key: 'day', header: t('Vol/Day (GB)'), num: true, render: l => num(l.data_volume_gb_per_day, 3), sort: l => l.data_volume_gb_per_day, foot: fmtNum(budget?.total_data_volume_gb_per_day ?? 0, 3) },
      qty]
  } else {
    columns = [name, alloc,
      {
        key: 'nom', header: t('Nominal ({{unit}})', { unit }), num: true, sort: l => l.nominal, foot: fmtNum(budget?.sum_nominal ?? 0, digits),
        render: l => <>{num(l.nominal)}{l.quantity > 1 && l.per_unit > 0 && <div className="t-12 c-3">{t('{{value}} ea', { value: fmtNum(l.per_unit, digits) })}</div>}</>,
      },
      mgn,
      { key: 'wm', header: t('With margin ({{unit}})', { unit }), num: true, render: l => <span className="w-600">{num(l.with_margin)}</span>, sort: l => l.with_margin, foot: fmtNum(budget?.sum_with_margin ?? 0, digits) },
      qty]
  }
  return <DataTable dense caption={t('Budget detail')} columns={columns} rows={lines} rowKey={l => l.element_id} />
}

/** Inline allocation editor: shows the value, edits on click (Enter saves, Esc cancels). */
function AllocationInput({ currentValue, onSet, unit, label }: { currentValue: number | null | undefined; onSet: (v: number) => void; unit: string; label: string }) {
  const { t } = useTranslation()
  const [editing, setEditing] = useState(false)
  const [value, setValue] = useState('')

  if (editing) {
    return (
      <input
        type="number"
        autoFocus
        aria-label={label}
        value={value}
        onChange={e => setValue(e.target.value)}
        onKeyDown={e => {
          if (e.key === 'Enter' && value) { onSet(parseFloat(value)); setEditing(false); setValue('') }
          if (e.key === 'Escape') { setEditing(false); setValue('') }
        }}
        onBlur={() => {
          if (value) onSet(parseFloat(value))
          setEditing(false); setValue('')
        }}
        placeholder={unit}
        className="c2o-input c2o-input--sm c2o-input--num c2o-alloc-input"
      />
    )
  }

  return (
    <button
      type="button"
      className={currentValue != null ? 'c2o-alloc mono' : 'c2o-alloc c2o-alloc--unset'}
      onClick={() => { setValue(currentValue != null ? String(currentValue) : ''); setEditing(true) }}
      aria-label={`${label}: ${currentValue != null ? `${currentValue} ${unit}` : t('not set')}`}
      title={t('Click to set allocation')}
    >
      {currentValue != null ? fmtNum(currentValue, currentValue < 10 ? 2 : 1) : t('set')}
    </button>
  )
}

/** Budget › Data (owner ruling 2026-12-14, logic audit P5): the daily closure in MB per day from
 *  the one data-budget service, the same capacity and demand the Modes data chain and the gates quote. */
function DailyDataClosure({ closure }: { closure: { capacity_mb?: number | null; housekeeping_mb?: number | null; science_mb?: number | null; other_mb?: number | null; demand_mb?: number | null; margin_pct?: number | null; margin_required_percent?: number | null; status?: string | null; case?: string | null } | null }) {
  const { t } = useTranslation()
  if (!closure || closure.capacity_mb == null) {
    return <p className="t-12 c-2 m-0 measure" data-testid="budget-data-closure-none">{t('Daily data budget not computed yet: it needs the operating modes, the housekeeping (TM/TC) and at least one ground station.')}</p>
  }
  const f = (v: number | null | undefined) => (v == null ? '—' : fmtNum(v, 2))
  return (
    <div className="stack gap-2" data-testid="budget-data-closure">
      <MarginBar lead label={t('Daily demand against capacity ({{case}})', { case: closure.case ?? '' })} unit={t('MB/day')}
        nominal={closure.demand_mb ?? null} allocation={closure.capacity_mb} digits={2} cautionBelowPct={closure.margin_required_percent ?? 20} />
      <div className="row wrap gap-4 t-12 c-3">
        <span>{t('Capacity')} <span className="mono c-v t-13" data-testid="budget-data-capacity">{f(closure.capacity_mb)}</span> {t('MB/day')}</span>
        <span>{t('Housekeeping')} <span className="mono c-v t-13">{f(closure.housekeeping_mb)}</span> {t('MB/day')}</span>
        <span>{t('Science')} <span className="mono c-v t-13">{f(closure.science_mb)}</span> {t('MB/day')}</span>
        <span>{t('Margin')} <span className="mono c-v t-13" data-testid="budget-data-margin">{closure.margin_pct == null ? '—' : fmtNum(closure.margin_pct, 1)}</span> %
          {closure.margin_required_percent != null && <> ({t('required {{pct}} %', { pct: closure.margin_required_percent })})</>}</span>
      </div>
    </div>
  )
}
