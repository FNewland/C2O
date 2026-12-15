/**
 * LevelWorkbench — The primary view.
 *
 * Levels 0-3: BlockDiagram (top) + ActivityPanel tabs (bottom)
 * Level 4: Full-screen V&V panel
 */
import { useCallback, useEffect, useRef, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useUIStore, type ActivityPanel } from '../stores/uiStore'
import { BlockDiagram } from './BlockDiagram'
import { BlocksPanel } from './BlocksPanel'
import { BudgetPanel } from './BudgetPanel'
import { RequirementsPanel } from './RequirementsPanel'
import { InterfacesPanel } from './InterfacesPanel'
import { ElectricalPanel } from './ElectricalPanel'
import { DataBusPanel } from './DataBusPanel'
import { DecisionPanel } from './DecisionPanel'
import { VVPanel } from './VVPanel'
import { FunctionTree } from '../components/FunctionTree'
import { ICDTable } from '../components/ICDTable'
import { TraceabilityTree } from '../components/TraceabilityTree'
import { MissionNeedCard } from '../components/MissionNeedCard'
import { ErrorBoundary } from '../components/ErrorBoundary'
import { AnalysesPanel } from './AnalysesPanel'
import { SpacecraftView } from '../spacecraft/SpacecraftView'
import { ModesPanel } from '../modes/ModesPanel'
import { TmtcPanel } from '../cdr/TmtcPanel'
import { FdirPanel } from '../cdr/FdirPanel'
import { AocsModesPanel } from '../cdr/AocsModesPanel'
import { OpsPanel } from '../cdr/OpsPanel'
import { DiagramsView } from '../diagrams/DiagramsView'
import { LicensingPanel } from './LicensingPanel'
import { useSeatView } from '../seats/view'
import { useSeatStore } from '../seats/api'
import { useGuide } from '../guide/useFacts'
import { useGuideView } from '../guide/api'
import { goToPlace, useTabLevels } from './tabLevels'

const PANELS: ActivityPanel[] = ['blocks', 'spacecraft', 'modes', 'budget', 'requirements', 'functions', 'interfaces', 'electrical', 'data', 'icd', 'tmtc', 'fdir', 'aocs', 'ops', 'trace', 'decide', 'analyses', 'licensing', 'diagrams']

/** Tabs that are tables or lists: the diagram collapses to a strip so they get the height. */
const TABLE_PANELS = new Set<ActivityPanel>(['spacecraft', 'modes', 'budget', 'requirements', 'functions', 'electrical', 'data', 'icd', 'tmtc', 'fdir', 'aocs', 'ops', 'trace', 'decide', 'analyses', 'licensing', 'diagrams'])

const MIN_PANEL = 160

function storageKey(user: string) { return `scdf.panelHeight.${user || 'anon'}` }
function readHeight(user: string): number {
  try { const v = Number(localStorage.getItem(storageKey(user))); return Number.isFinite(v) && v >= MIN_PANEL ? v : 320 } catch { return 320 }
}

// English text is the i18n key: tab labels, translated at render time with t().
// Also the ErrorBoundary phaseName values below ('Functions', 'ICD', …).
const PANEL_LABELS: Partial<Record<ActivityPanel, string>> = {
  blocks: 'Blocks',
  spacecraft: 'Spacecraft',
  modes: 'Modes',
  budget: 'Budget',
  requirements: 'Requirements',
  functions: 'Functions',
  interfaces: 'Interfaces',
  electrical: 'Electrical',
  data: 'Data',
  icd: 'ICD',
  tmtc: 'TM/TC',
  fdir: 'FDIR',
  aocs: 'AOCS modes',
  ops: 'Operations',
  trace: 'Traceability',
  decide: 'Decide',
  analyses: 'Analyses',
  licensing: 'Licensing',
  diagrams: 'Diagrams',
}

export function LevelWorkbench() {
  const { t, i18n } = useTranslation()
  const lang: 'en' | 'fr' = i18n.language === 'fr' ? 'fr' : 'en'
  const activePanel = useUIStore(s => s.activePanel)
  const setActivePanel = useUIStore(s => s.setActivePanel)
  const currentLevel = useUIStore(s => s.currentLevel)
  const studyId = useUIStore(s => s.studyId)
  const userName = useUIStore(s => s.userName)
  const [panelHeight, setPanelHeight] = useState(() => readHeight(userName))
  const [showDiagram, setShowDiagram] = useState<Partial<Record<ActivityPanel, boolean>>>({})
  const rootRef = useRef<HTMLDivElement>(null)
  const tabsRef = useRef<HTMLDivElement>(null)
  // Seats (WP9): the tabs of the active seat's domain; "Show all" adds the others read-only.
  const seat = useSeatView()
  const setShowAll = useSeatStore(s => s.setShowAll)
  // Guided use (WP7): while a task is in work, only the tabs it uses are shown (read-only where
  // the role does not own them); "Show everything" brings the rest back.
  const guide = useGuide()
  const setShowEverything = useGuideView(s => s.setShowEverything)
  const focusTabs = guide.focus && guide.current && guide.current.def.tabs.length ? guide.current.def.tabs : null
  const everything = useGuideView(s => s.showEverything)
  // P7 (owner ruling 2026-12-14): the tabs offered on the element in view come from the server's
  // table (services/tab_levels.py). A tab that is not offered here is listed with its reason and
  // with the element where it is offered; "Open it here" still shows it on this element, so
  // nothing recorded here before the rule is out of reach.
  const focusElementId = useUIStore(s => s.focusElementId)
  const tabLevels = useTabLevels(studyId, focusElementId).data
  const [openHere, setOpenHere] = useState<{ el: string | null; tabs: ActivityPanel[] }>({ el: null, tabs: [] })
  const forced = openHere.el === focusElementId ? openHere.tabs : []
  const offered = (p: ActivityPanel) => !tabLevels || tabLevels.applicable_tabs.includes(p) || forced.includes(p)
  const HERE = PANELS.filter(offered)
  const notOffered = tabLevels ? tabLevels.tabs.filter(x => !x.applicable && !forced.includes(x.id)) : []
  const [showNotOffered, setShowNotOffered] = useState(false)
  const visiblePanels = focusTabs ? HERE.filter(p => focusTabs.includes(p)) : everything ? HERE : HERE.filter(p => seat.visible(p) || forced.includes(p))
  const hiddenCount = focusTabs ? HERE.length - visiblePanels.length : 0
  useEffect(() => {
    if (visiblePanels.length && !visiblePanels.includes(activePanel)) setActivePanel(visiblePanels[0])
  }, [visiblePanels.join(','), activePanel, setActivePanel])  // eslint-disable-line react-hooks/exhaustive-deps
  // Analyses stays live for every role: an input is confirmed there by the role that owns it
  // (a Customer confirms the design life); the server refuses the writes a role may not make.
  const readOnly = seat.readOnly(activePanel) && activePanel !== 'analyses'

  // Persist per user (the name entered at sign-in).
  useEffect(() => { setPanelHeight(readHeight(userName)) }, [userName])
  const commit = useCallback((h: number) => {
    try { localStorage.setItem(storageKey(userName), String(Math.round(h))) } catch { /* private mode */ }
  }, [userName])

  const clamp = useCallback((h: number) => {
    const total = rootRef.current?.clientHeight ?? 800
    return Math.max(MIN_PANEL, Math.min(h, total - 120))
  }, [])

  const onPointerDown = (e: React.PointerEvent<HTMLDivElement>) => {
    e.preventDefault()
    const startY = e.clientY, startH = panelHeight
    const el = e.currentTarget
    el.setPointerCapture(e.pointerId)
    let last = startH
    const move = (ev: PointerEvent) => { last = clamp(startH - (ev.clientY - startY)); setPanelHeight(last) }
    const up = () => { el.removeEventListener('pointermove', move); el.removeEventListener('pointerup', up); commit(last) }
    el.addEventListener('pointermove', move)
    el.addEventListener('pointerup', up)
  }
  const onKeyDown = (e: React.KeyboardEvent<HTMLDivElement>) => {
    const step = e.shiftKey ? 64 : 16
    let h = panelHeight
    if (e.key === 'ArrowUp') h += step
    else if (e.key === 'ArrowDown') h -= step
    else if (e.key === 'Home') h = MIN_PANEL
    else if (e.key === 'End') h = clamp(10_000)
    else return
    e.preventDefault()
    h = clamp(h); setPanelHeight(h); commit(h)
  }

  const onTabKey = (e: React.KeyboardEvent) => {
    const list = visiblePanels
    const i = list.indexOf(activePanel)
    let j = i
    if (e.key === 'ArrowRight') j = (i + 1) % list.length
    else if (e.key === 'ArrowLeft') j = (i - 1 + list.length) % list.length
    else if (e.key === 'Home') j = 0
    else if (e.key === 'End') j = list.length - 1
    else return
    e.preventDefault()
    setActivePanel(list[j])
    tabsRef.current?.querySelectorAll<HTMLButtonElement>('[role="tab"]')[j]?.focus()
  }

  // Level 4 = V&V — full-screen panel, no diagram
  if (currentLevel === 4) {
    return seat.readOnly('requirements') && seat.readOnly('blocks')
      ? <fieldset disabled className="c2o-roset"><VVPanel /></fieldset>
      : <VVPanel />
  }

  const collapsed = TABLE_PANELS.has(activePanel) && !showDiagram[activePanel]
  const tabLabel = t(PANEL_LABELS[activePanel] ?? activePanel)

  return (
    <div ref={rootRef} className="c2o-wb">
      {!collapsed && (
        <div className="c2o-wb__diagram">
          <BlockDiagram />
          {TABLE_PANELS.has(activePanel) && (
            <button type="button" className="c2o-btn c2o-btn--sm c2o-wb__hide"
              onClick={() => setShowDiagram(m => ({ ...m, [activePanel]: false }))}>
              {t('Hide diagram')}
            </button>
          )}
        </div>
      )}

      {!collapsed && (
        <div
          role="separator"
          aria-orientation="horizontal"
          aria-label={t('Resize activity panel')}
          aria-valuemin={MIN_PANEL}
          aria-valuenow={Math.round(panelHeight)}
          tabIndex={0}
          className="c2o-splitter"
          onPointerDown={onPointerDown}
          onKeyDown={onKeyDown}
          onDoubleClick={() => { const h = clamp(320); setPanelHeight(h); commit(h) }}
          title={t('Drag to resize. Double-click to reset.')}
        />
      )}

      {/* Activity panel tabs + content */}
      <div className="c2o-wb__activity" style={{ height: collapsed ? undefined : panelHeight, flex: collapsed ? 1 : 'none' }}>
        <div className="c2o-wb__tabbar">
        <div ref={tabsRef} role="tablist" aria-label={t('Activity panel')} className="c2o-tabs c2o-wb__tabs"
          onKeyDown={onTabKey}>
          {visiblePanels.map(id => {
            const active = activePanel === id
            const ro = seat.ownTabs && !seat.ownTabs.includes(id)
            return (
              <button
                key={id}
                type="button"
                role="tab"
                id={`act-tab-${id}`}
                aria-selected={active}
                aria-controls="act-panel"
                tabIndex={active ? 0 : -1}
                className={ro ? 'c2o-tab c2o-tab--ro' : 'c2o-tab'}
                onClick={() => setActivePanel(id)}
              >
                {t(PANEL_LABELS[id] ?? id)}
                {ro && <span className="sr-only"> {t('(read-only)')}</span>}
              </button>
            )
          })}
        </div>
        {focusTabs && (
          <button type="button" className="c2o-btn c2o-btn--sm c2o-btn--quiet" onClick={() => setShowEverything(true)} data-testid="tabs-show-everything"
            title={t('The other tabs are hidden while you work on this task')}>
            {t('Show everything ({{n}} more tabs)', { n: hiddenCount })}
          </button>
        )}
        {seat.ownTabs && !focusTabs && (
          <button type="button" className="c2o-btn c2o-btn--sm c2o-btn--quiet" aria-pressed={seat.showAll}
            onClick={() => setShowAll(!seat.showAll)} data-testid="show-all"
            title={t('Tabs outside your seat open read-only')}>
            {seat.showAll ? t('My tabs only') : t('Show all')}
          </button>
        )}
        {notOffered.length > 0 && (
          <button type="button" className="c2o-btn c2o-btn--sm c2o-btn--quiet" aria-expanded={showNotOffered} data-testid="tabs-not-offered"
            onClick={() => setShowNotOffered(o => !o)}
            title={t('Tabs that describe something this element does not have, with the reason and where to find them')}>
            {t('{{count}} tabs not offered here', { count: notOffered.length, defaultValue_one: '{{count}} tab not offered here' })}
          </button>
        )}
        {collapsed && (
          <button type="button" className="c2o-btn c2o-btn--sm c2o-btn--quiet c2o-wb__show"
            title={t('Block diagram collapsed while {{tab}} is open.', { tab: tabLabel })}
            onClick={() => setShowDiagram(m => ({ ...m, [activePanel]: true }))}>
            {t('Show diagram')}
          </button>
        )}
        </div>

        {showNotOffered && notOffered.length > 0 && (
          <div className="c2o-wb__notoffered stack gap-2 t-12" data-testid="tabs-not-offered-list" role="region" aria-label={t('Tabs not offered here')}
            style={{ padding: '8px 12px', maxHeight: '50%', overflowY: 'auto', borderBottom: '1px solid var(--border)' }}>
            <p className="m-0 c-2 measure">{t('These tabs are not offered on this element. Nothing was deleted: each one opens where it applies, and you can still open it here to see what was recorded.')}</p>
            <ul className="list-reset stack gap-2">
              {notOffered.map(x => (
                <li key={x.id} className="row wrap gap-2 ai-c" data-testid={`tab-not-offered-${x.id}`}>
                  <span className="w-600">{t(PANEL_LABELS[x.id] ?? x.id)}</span>
                  <span className="c-2 measure grow">{x.reason?.[lang] ?? ''}</span>
                  {x.open_at && (
                    <button type="button" className="c2o-btn c2o-btn--sm" onClick={() => { goToPlace(x.open_at!); setActivePanel(x.id); setShowNotOffered(false) }}>
                      {x.open_at.element_id ? t('Open it on {{name}}', { name: x.open_at.name }) : t('Open it at mission level')}
                    </button>
                  )}
                  <button type="button" className="c2o-btn c2o-btn--sm c2o-btn--quiet"
                    onClick={() => { setOpenHere(o => ({ el: focusElementId, tabs: [...(o.el === focusElementId ? o.tabs : []), x.id] })); setActivePanel(x.id) }}>
                    {t('Open it here')}
                  </button>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Panel content */}
        <div id="act-panel" role="tabpanel" aria-labelledby={`act-tab-${activePanel}`} className="c2o-wb__panel" tabIndex={0}>
          {readOnly && <p className="c2o-roset__note t-12">{t('Read-only for your seat.')}</p>}
          <fieldset disabled={readOnly} className="c2o-roset">
          {activePanel === 'blocks' && <BlocksPanel />}
          {activePanel === 'spacecraft' && <ErrorBoundary phaseName="Spacecraft"><SpacecraftView /></ErrorBoundary>}
          {activePanel === 'modes' && <ErrorBoundary phaseName="Modes"><ModesPanel /></ErrorBoundary>}
          {activePanel === 'budget' && <BudgetPanel />}
          {activePanel === 'requirements' && <RequirementsPanel />}
          {activePanel === 'functions' && <ErrorBoundary phaseName="Functions"><FunctionTree /></ErrorBoundary>}
          {activePanel === 'interfaces' && <InterfacesPanel />}
          {activePanel === 'electrical' && <ErrorBoundary phaseName="Electrical"><ElectricalPanel /></ErrorBoundary>}
          {activePanel === 'data' && <ErrorBoundary phaseName="Data"><DataBusPanel /></ErrorBoundary>}
          {activePanel === 'tmtc' && <ErrorBoundary phaseName="TM/TC"><TmtcPanel /></ErrorBoundary>}
          {activePanel === 'fdir' && <ErrorBoundary phaseName="FDIR"><FdirPanel /></ErrorBoundary>}
          {activePanel === 'aocs' && <ErrorBoundary phaseName="AOCS modes"><AocsModesPanel /></ErrorBoundary>}
          {activePanel === 'ops' && <ErrorBoundary phaseName="Operations"><OpsPanel /></ErrorBoundary>}
          {activePanel === 'icd' && <ErrorBoundary phaseName="ICD"><ICDTable /></ErrorBoundary>}
          {activePanel === 'trace' && <ErrorBoundary phaseName="Traceability"><div className="c2o-pane"><MissionNeedCard studyId={studyId} /><TraceabilityTree /></div></ErrorBoundary>}
          {activePanel === 'decide' && <DecisionPanel />}
          {activePanel === 'analyses' && <ErrorBoundary phaseName="Analyses"><AnalysesPanel /></ErrorBoundary>}
          {activePanel === 'licensing' && studyId && <ErrorBoundary phaseName="Licensing"><LicensingPanel studyId={studyId} /></ErrorBoundary>}
          {activePanel === 'diagrams' && <ErrorBoundary phaseName="Diagrams"><DiagramsView /></ErrorBoundary>}
          </fieldset>
        </div>
      </div>
    </div>
  )
}
