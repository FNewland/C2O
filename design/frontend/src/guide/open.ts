/**
 * "Open" from a task or a help step: go to the level, the block, the tab and the section a task
 * uses (WP7). Builds on the "Where in SpaceCDF" navigation (where/where.ts); adds the non-space
 * segments, the Roles drawer and "show everything" when the tab is outside the current focus.
 */
import { useUIStore, type ActivityPanel, type Level } from '../stores/uiStore'
import { useSeatStore } from '../seats/api'
import { goWhere, flashAnchor, useWhereStore } from '../where/where'
import type { OpenTarget } from './tasks'

async function openSegment(segment: string): Promise<boolean> {
  const ui = useUIStore.getState()
  if (!ui.studyId) return false
  try {
    const r = await fetch(`/api/studies/${encodeURIComponent(ui.studyId)}/elements`)
    const els: any[] = r.ok ? await r.json() : []
    const live = els.filter(e => !e.deleted_at)
    const root = live.find(e => !e.parent_id && e.element_type === 'mission')
    const seg = live.find(e => e.element_type === 'segment' && e.segment === segment)
    if (!seg) return false
    ui.drillUp(-1)
    if (root) useUIStore.getState().drillInto(root.id, root.name, root.element_type)
    useUIStore.getState().drillInto(seg.id, seg.name, seg.element_type)
    return true
  } catch { return false }
}

/** Go where the task is done. Returns false when the place does not exist yet (no such block). */
export async function openTarget(t: OpenTarget): Promise<boolean> {
  const ui = useUIStore.getState()
  if (t.section === 'review') { useSeatStore.getState().setDrawer('review'); return true }
  if (t.section === 'export') { ui.setShowExport(true); return true }
  if (t.level === 4) {
    const r = await goWhere({ id: 'guide', label: '', vv: t.section || 'gates' })
    return r === 'ok'
  }
  if (t.segment) {
    const ok = await openSegment(t.segment)
    ui.setActivePanel(t.panel as ActivityPanel)
    if (t.section) { useWhereStore.getState().request(t.panel, t.section); flashAnchor(`${t.panel}:${t.section}`) }
    return ok
  }
  const r = await goWhere({
    id: 'guide', label: '', tab: t.panel as ActivityPanel, level: Math.min(t.level, 3) as 0 | 1 | 2 | 3,
    ...(t.domain ? { domain: t.domain } : {}), ...(t.section ? { section: t.section } : {}),
  })
  return r === 'ok'
}

export function levelName(level: number): string {
  // English text is the i18n key
  return (['Mission', 'Segment', 'System / element', 'Subsystem', 'V&V'] as const)[Math.max(0, Math.min(4, level)) as Level]
}
