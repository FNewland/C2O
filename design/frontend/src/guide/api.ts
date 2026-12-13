/**
 * Guided use (WP7): the per-study guide state on the server (/api/guide/{study}: week, confirmed
 * inputs, closed tasks) and this browser's view state (focus on the current task or show
 * everything, the rail collapsed or not, the task a person picked).
 */
import { create } from 'zustand'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { useUIStore } from '../stores/uiStore'
import type { InputAck } from './gating'

export interface GuideStage { week: number; unlocked: number[]; by?: string; at?: string | null }
export interface DoneMark { by?: string; by_id?: string; role?: string; at?: string | null; note?: string; no_decision_reason?: string }
export interface PartMark { state: 'sized' | 'decided' | 'open'; owner?: string; due?: string; note?: string; by?: string; role?: string; at?: string | null }
export interface GuideState {
  stage: GuideStage
  inputs: Record<string, InputAck & { label?: string; note?: string }>
  done: Record<string, DoneMark>
  parts: Record<string, PartMark>
  rev: number
  can_set_stage?: boolean
}

const EMPTY: GuideState = { stage: { week: 1, unlocked: [] }, inputs: {}, done: {}, parts: {}, rev: 0 }

async function call<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`/api/guide/${path}`, { ...init, headers: init?.body ? { 'Content-Type': 'application/json' } : undefined })
  if (!res.ok) {
    let detail: any = null
    try { detail = (await res.json()).detail } catch { /* not JSON */ }
    throw new Error(typeof detail === 'string' ? detail : detail?.message || `${res.status}`)
  }
  return res.json()
}

export const guideKey = (studyId: string | null) => ['guide-state', studyId]

export function useGuideState() {
  const studyId = useUIStore(s => s.studyId)
  const q = useQuery<GuideState>({
    queryKey: guideKey(studyId),
    queryFn: () => call<GuideState>(encodeURIComponent(studyId!)),
    enabled: !!studyId, staleTime: 5_000, refetchInterval: 15_000, retry: 1,
  })
  return { state: q.data ?? EMPTY, loaded: !!q.data, error: q.isError }
}

/** Writes to the guide state; each returns the new state and refreshes the cache. */
export function useGuideActions() {
  const studyId = useUIStore(s => s.studyId)
  const qc = useQueryClient()
  const sid = encodeURIComponent(studyId ?? '')
  const put = async (path: string, method: string, body?: unknown) => {
    const next = await call<GuideState>(`${sid}/${path}`, { method, body: body === undefined ? undefined : JSON.stringify(body) })
    qc.setQueryData(guideKey(studyId), next)
    return next
  }
  return {
    setStage: (week: number, unlocked: number[] = []) => put('stage', 'PUT', { week, unlocked }),
    ackInput: (key: string, state: 'defined' | 'default_accepted', value: unknown, label = '', note = '') =>
      put(`inputs/${encodeURIComponent(key)}`, 'PUT', { state, value, label, note }),
    clearInput: (key: string) => put(`inputs/${encodeURIComponent(key)}`, 'DELETE'),
    markDone: (task: string, role = '', note = '', no_decision_reason = '') =>
      put(`done/${encodeURIComponent(task)}`, 'PUT', { role, note, no_decision_reason }),
    reopen: (task: string) => put(`done/${encodeURIComponent(task)}`, 'DELETE'),
    markPart: (element: string, state: 'sized' | 'decided' | 'open', owner = '', due = '', note = '') =>
      put(`parts/${encodeURIComponent(element)}`, 'PUT', { state, owner, due, note }),
    clearPart: (element: string) => put(`parts/${encodeURIComponent(element)}`, 'DELETE'),
  }
}

// ─── this browser's view ─────────────────────────────────────────────────────

const KEY = 'scdf.guide.view'
interface Stored { showEverything: boolean; railCollapsed: boolean; picked: Record<string, string> }
function read(): Stored {
  try {
    const v = JSON.parse(localStorage.getItem(KEY) || '{}')
    return { showEverything: !!v.showEverything, railCollapsed: !!v.railCollapsed, picked: v.picked && typeof v.picked === 'object' ? v.picked : {} }
  } catch { return { showEverything: false, railCollapsed: false, picked: {} } }
}
function write(s: Stored) { try { localStorage.setItem(KEY, JSON.stringify(s)) } catch { /* private mode */ } }

export interface LastChange { at: number; what: string; detail: string; panel?: string }

interface GuideView extends Stored {
  /** the last edit this person made to the model (for the logbook's "record now") */
  lastChange: LastChange | null
  /** a task being closed that has no decision recorded: the logbook asks for it */
  closing: { task: string; decisions: string[]; title: string } | null
  setShowEverything: (v: boolean) => void
  setRailCollapsed: (v: boolean) => void
  pick: (studyId: string, task: string | null) => void
  noteChange: (c: LastChange | null) => void
  setClosing: (c: GuideView['closing']) => void
}

export const useGuideView = create<GuideView>((set, get) => ({
  ...read(),
  lastChange: null,
  closing: null,
  setShowEverything: (showEverything) => { set({ showEverything }); const { railCollapsed, picked } = get(); write({ showEverything, railCollapsed, picked }) },
  setRailCollapsed: (railCollapsed) => { set({ railCollapsed }); const { showEverything, picked } = get(); write({ showEverything, railCollapsed, picked }) },
  pick: (studyId, task) => {
    const picked = { ...get().picked }
    if (task) picked[studyId] = task; else delete picked[studyId]
    set({ picked }); const { showEverything, railCollapsed } = get(); write({ showEverything, railCollapsed, picked })
  },
  noteChange: (lastChange) => set({ lastChange }),
  setClosing: (closing) => set({ closing }),
}))
