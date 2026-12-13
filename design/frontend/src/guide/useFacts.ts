/**
 * The study's state as the guided view needs it (WP7): the API objects, the value and state of
 * every analysis input, the facts and the task list of the person's active role.
 * Shared query keys where the workbench already has them (study, elements, requirements,
 * trades, analyses, conflicts, options), so an edit refreshes the task list at once.
 */
import { useMemo } from 'react'
import { useQuery } from '@tanstack/react-query'
import { useUIStore } from '../stores/uiStore'
import { useActiveOptionId, optionQuery } from '../stores/optionStore'
import { useSeatStore } from '../seats/api'
import { useDecisions, useLogbook } from '../logbook/api'
import { useGuideState, useGuideView } from './api'
import { buildFacts, reqsWithThreshold, type RawFacts } from './facts'
import { ANALYSES, INPUTS, analysisGate, inputState, readInputValues, type AnalysisId, type Gate, type InputAck } from './gating'
import { currentTask, deriveTasks, splitRoles, type GuideFacts, type TaskState } from './tasks'

const API = '/api'
const get = (url: string) => fetch(url).then(r => (r.ok ? r.json() : null)).catch(() => null)

export interface Guide {
  ready: boolean
  studyId: string | null
  facts: GuideFacts
  values: Record<string, unknown>
  acks: Record<string, InputAck>
  gates: Record<AnalysisId, Gate>
  week: number
  unlocked: number[]
  canSetStage: boolean
  roles: string[]
  instructor: boolean
  /** no role in a study with roles: nothing to list */
  noRole: boolean
  tasks: TaskState[]
  current: TaskState | undefined
  /** focus on the current task (false = show everything) */
  focus: boolean
}

export function useGuide(): Guide {
  const studyId = useUIStore(s => s.studyId)
  const optionId = useActiveOptionId(studyId)
  const team = useSeatStore(s => s.team)
  const shadow = useSeatStore(s => s.shadow)
  const { state, loaded } = useGuideState()
  const showEverything = useGuideView(s => s.showEverything)
  const picked = useGuideView(s => (studyId ? s.picked[studyId] : undefined))
  const on = !!studyId
  const slow = { enabled: on, staleTime: 10_000, refetchInterval: 30_000, retry: 1 as const }
  const sid = encodeURIComponent(studyId ?? '')

  const study = useQuery<any>({ queryKey: ['study', studyId], queryFn: () => get(`${API}/studies/${sid}`), enabled: on, staleTime: 10_000, refetchInterval: 30_000 })
  const elements = useQuery<any[]>({ queryKey: ['elements', studyId], queryFn: () => fetch(`${API}/studies/${sid}/elements`).then(r => r.json()), enabled: on, structuralSharing: false, refetchInterval: 30_000 })
  const reqs = useQuery<any[]>({ queryKey: ['requirements', studyId], queryFn: () => fetch(`${API}/requirements/tree?study_id=${sid}`).then(r => r.json()), enabled: on, refetchInterval: 30_000 })
  const stake = useQuery<any>({ queryKey: ['guide-stakeholders', studyId], queryFn: () => get(`${API}/studies/${sid}/stakeholders`), ...slow })
  const modes = useQuery<any>({ queryKey: ['guide-modes', studyId], queryFn: () => get(`${API}/studies/${sid}/modes`), ...slow })
  const stations = useQuery<any>({ queryKey: ['guide-stations', studyId], queryFn: () => get(`${API}/studies/${sid}/ground-stations`), ...slow })
  const trades = useQuery<any>({ queryKey: ['trades', studyId], queryFn: () => fetch(`${API}/studies/${sid}/trades`).then(r => (r.ok ? r.json() : { items: [] })), enabled: on, refetchInterval: 30_000 })
  const runs = useQuery<any[]>({ queryKey: ['analyses', studyId, optionId ?? null], queryFn: () => fetch(`${API}/studies/${sid}/analyses${optionQuery(optionId)}`).then(r => (r.ok ? r.json() : [])), enabled: on, structuralSharing: false, refetchInterval: 30_000 })
  const conflicts = useQuery<any>({ queryKey: ['conflicts', studyId, optionId ?? null], queryFn: () => fetch(`${API}/studies/${sid}/conflicts${optionQuery(optionId)}`).then(r => (r.ok ? r.json() : {})), enabled: on, structuralSharing: false, refetchInterval: 30_000 })
  const negotiations = useQuery<any>({ queryKey: ['guide-negotiations', studyId], queryFn: () => get(`${API}/studies/${sid}/negotiations`), ...slow })
  const ledger = useQuery<any>({ queryKey: ['guide-ledger', studyId], queryFn: () => get(`${API}/studies/${sid}/allocation-ledger`), ...slow })
  const interfaces = useQuery<any[]>({ queryKey: ['guide-interfaces', studyId], queryFn: () => get(`${API}/studies/${sid}/interfaces`), ...slow })
  const options = useQuery<any[]>({ queryKey: ['options', studyId], queryFn: () => fetch(`${API}/studies/${sid}/options`).then(r => (r.ok ? r.json() : [])), enabled: on })
  const pending = useQuery<any[]>({ queryKey: ['guide-pending', studyId], queryFn: () => get(`${API}/studies/${sid}/team/pending`), ...slow, enabled: on && !!team?.enabled })
  const verification = useQuery<any>({ queryKey: ['verification-summary', studyId], queryFn: () => get(`${API}/studies/${sid}/verification/summary`), ...slow })
  const decisions = useDecisions(studyId, null, on)
  const logbook = useLogbook()

  const active = team?.enabled && !shadow ? team.me?.active ?? null : null
  const instructor = !!team?.me?.instructor
  const solo = !!team && !team.enabled
  const roles = useMemo(() => splitRoles(solo ? ['team_leader', 'systems_engineer', 'mission_analyst', 'customer'] : [active]), [solo, active])

  return useMemo(() => {
    const els = Array.isArray(elements.data) ? elements.data : []
    const rq = Array.isArray(reqs.data) ? reqs.data : []
    const values = readInputValues({
      study: study.data, elements: els, modes: modes.data?.modes ?? [],
      stationsSelected: (stations.data?.selected ?? []).map((s: any) => String(s.id ?? s.station_id ?? s.name ?? s)),
      reqsWithThreshold: reqsWithThreshold(rq),
    })
    const acks = state.inputs as Record<string, InputAck>
    const inputs = Object.fromEntries(Object.keys(INPUTS).map(k => [k, inputState(k, values, acks)]))
    const gates = Object.fromEntries((Object.keys(ANALYSES) as AnalysisId[]).map(a => [a, analysisGate(a, values, acks)])) as Record<AnalysisId, Gate>
    const raw: RawFacts = {
      study: study.data, elements: els, requirements: rq, stakeholders: stake.data ?? undefined, modes: modes.data ?? undefined,
      stations: stations.data ?? undefined, trades: trades.data ?? undefined, runs: Array.isArray(runs.data) ? runs.data : [],
      conflicts: conflicts.data ?? undefined, negotiations: negotiations.data ?? undefined, ledger: ledger.data ?? undefined,
      interfaces: Array.isArray(interfaces.data) ? interfaces.data : [], options: Array.isArray(options.data) ? options.data : [],
      pending: Array.isArray(pending.data) ? pending.data : [], decisions: decisions.data?.decisions ?? [],
      logbook: logbook.data ?? undefined, done: state.done, parts: state.parts, myRoles: roles,
      verification: verification.data ?? undefined,
    }
    const facts = buildFacts(raw, inputs, Object.fromEntries(Object.entries(gates).map(([k, g]) => [k, g.canRun])))
    const week = state.stage?.week ?? 1
    const unlocked = state.stage?.unlocked ?? []
    const showAllRoles = instructor && roles.length === 0
    const tasks = on ? deriveTasks(facts, { roles, week, unlocked, instructor: showAllRoles }) : []
    const current = currentTask(tasks, picked)
    return {
      ready: on && loaded && !!study.data && Array.isArray(elements.data), studyId, facts, values, acks, gates, week, unlocked,
      canSetStage: !!state.can_set_stage, roles, instructor, noRole: !!team?.enabled && roles.length === 0 && !instructor,
      tasks, current, focus: !showEverything && !!current,
    }
  }, [on, loaded, studyId, state, picked, showEverything, roles, instructor, team?.enabled,
    study.data, elements.data, reqs.data, stake.data, modes.data, stations.data, trades.data, runs.data, conflicts.data,
    negotiations.data, ledger.data, interfaces.data, options.data, pending.data, decisions.data, logbook.data, verification.data])
}

/** Sections of the Decide and Analyses tabs the current task uses; null = show all. */
export function useFocusSections(): string[] | null {
  const g = useGuide()
  if (!g.focus || !g.current || g.current.def.sections.length === 0) return null
  return g.current.def.sections
}
