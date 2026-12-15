/**
 * Which activity tabs the workbench offers on the element in view (owner ruling 2026-12-14, logic
 * audit P7). The table is held on the server (services/tab_levels.py) and read here:
 * GET /api/studies/{id}/tab-levels?element_id= answers every tab with `applicable`, and for a tab
 * that is not offered the reason in both languages and the element where it is offered.
 * No copy of the rule lives in the frontend. An older server without the route answers 404 and
 * every tab stays, as before.
 */
import { useQuery } from '@tanstack/react-query'
import { useUIStore, type ActivityPanel } from '../stores/uiStore'

const API = '/api'

export interface TabPlace { element_id: string | null; name: string; place: string; path: Array<{ id: string; name: string; type?: string | null }> }
export interface TabLevel {
  id: ActivityPanel
  label: { en: string; fr: string }
  applicable: boolean
  reason?: { en: string; fr: string }
  open_at?: TabPlace | null
}
export interface TabLevels { study_id: string; element_id: string | null; place: string; applicable_tabs: ActivityPanel[]; tabs: TabLevel[] }

async function fetchTabLevels(studyId: string, elementId: string | null): Promise<TabLevels | null> {
  const q = elementId ? `?element_id=${encodeURIComponent(elementId)}` : ''
  const r = await fetch(`${API}/studies/${encodeURIComponent(studyId)}/tab-levels${q}`)
  return r.ok ? (r.json() as Promise<TabLevels>) : null
}

export function useTabLevels(studyId: string | null, elementId: string | null) {
  return useQuery<TabLevels | null>({
    queryKey: ['tab-levels', studyId, elementId],
    queryFn: () => fetchTabLevels(studyId!, elementId),
    enabled: !!studyId, staleTime: 30_000,
  })
}

/** Move the workbench to the place the server names (the top of the study, or an element by its path). */
export function goToPlace(place: TabPlace): void {
  const ui = useUIStore.getState()
  ui.drillUp(-1)
  for (const c of place.path) useUIStore.getState().drillInto(c.id, c.name, c.type ?? undefined)
}

/**
 * Open a tab where it is offered: on the element in view when the table offers it there, else on
 * the element the server names (a gate's Fix button, a link from another view). Returns false when
 * the study has no such place yet (no spacecraft); the tab is then set on the element in view.
 */
export async function openTabWhereOffered(tab: ActivityPanel): Promise<boolean> {
  const ui = useUIStore.getState()
  if (!ui.studyId) { ui.setActivePanel(tab); return false }
  let levels: TabLevels | null = null
  try { levels = await fetchTabLevels(ui.studyId, ui.focusElementId) } catch { levels = null }
  const row = levels?.tabs.find(t => t.id === tab)
  if (!row || row.applicable) { useUIStore.getState().setActivePanel(tab); return true }
  if (row.open_at) { goToPlace(row.open_at); useUIStore.getState().setActivePanel(tab); return true }
  useUIStore.getState().setActivePanel(tab)
  return false
}
