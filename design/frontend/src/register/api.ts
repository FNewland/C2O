/**
 * Parameter register: types and data hooks (routers/register.py, services/parameter_register.py).
 * The register is the study's one list of the system-level values several disciplines and tools
 * share. Labels come from the server in both languages; nothing of the rule (who may change
 * what) is decided here: each entry and each request says what this person may do.
 */
import { useQuery } from '@tanstack/react-query'
import { api, post, type Lang2 } from '../seats/api'

const enc = encodeURIComponent

export type RegValue = number | string | null

export interface RegParam {
  key: string
  name: Lang2
  unit: string
  kind: string
  discipline: string
  value: RegValue
  known: boolean
  /** false: a value that needs the contact prediction, shown as last recorded */
  fresh: boolean
  source: string
  source_label: Lang2
  status: 'working' | 'baselined'
  baseline: { gate: string; baseline_id: string; at: string; value: RegValue } | null
  version: number
  last_change: { at: string; by: string; seat: string; cause: string; request_id: string } | null
  open_requests: number
  tools: string[]
  slow: boolean
  min?: number | null
  max?: number | null
  changeable: boolean
  owner_seat: string
  owner_label: Lang2
  deciding_seat: string
  deciding_label: Lang2
  seats_enabled: boolean
  can_request: boolean
  cannot_request_reason: string
  can_agree: boolean
  can_decide: boolean
  can_set: boolean
}

export interface RegView {
  study_id: string
  parameters: RegParam[]
  disciplines: { id: string; label: Lang2 }[]
  seats: { id: string; label: Lang2 }[]
  counts: { total: number; known: number; computed: number; typed: number; open_requests: number }
  me: { instructor: boolean; seats_enabled: boolean; held: string[]; active: string | null; member: boolean }
  rule: Lang2
}

export interface RegRequest {
  id: string
  key: string
  name: Lang2
  unit: string
  proposed: RegValue
  was: RegValue
  title: string
  reason: string
  state: 'raised' | 'agreed' | 'objected' | 'approved' | 'rejected' | 'withdrawn'
  raised_by: string
  raised_seat: string
  raised_at: string | null
  owner_seat: string
  owner_label: Lang2 | null
  agreement: { decision: 'agree' | 'object'; by: string; seat: string; at: string; note: string } | null
  decision: { by: string; seat: string; at: string | null; reason: string; override: boolean } | null
  /** who an open request waits for: the owning seat, or the decision (when the owning seat decides itself) */
  awaiting?: 'owner' | 'decision' | null
  can_agree?: boolean
  can_decide?: boolean
  can_approve?: boolean
  can_withdraw?: boolean
}

export interface RegPoint {
  ts: string
  value: RegValue
  version: number
  cause: string
  by: string
  seat: string
  request_id: string
  note: string
  source: string
  /** the last gate or baseline saved before this value: the phase it belongs to */
  baseline?: { gate: string; label: string; baseline_id: string } | null
}

export interface RegSeries { key: string; name: Lang2; unit: string; kind: string; numeric: boolean; points: RegPoint[] }
export interface RegMarker { ts: string | null; gate: string; baseline_id: string; by: string; kind: 'gate' | 'change'; label: string }
export interface RegHistory { study_id: string; series: RegSeries[]; markers: RegMarker[] }

export interface RegLogRow extends RegPoint { unit: string; with_request: string; request_title: string }

export interface RegDetail {
  parameter: RegParam
  values: RegLogRow[]
  baselines: { ts: string; gate: string; baseline_id: string; value: RegValue; version: number; by: string }[]
  requests: RegRequest[]
  history: RegHistory
}

const base = (studyId: string) => `/api/studies/${enc(studyId)}`

export function useRegister(studyId: string | null) {
  return useQuery<RegView>({
    queryKey: ['register', studyId],
    queryFn: () => api(`${base(studyId!)}/register`),
    enabled: !!studyId, refetchInterval: 20_000,
  })
}

export function useRegisterDetail(studyId: string | null, key: string | null) {
  return useQuery<RegDetail>({
    queryKey: ['register-detail', studyId, key],
    queryFn: () => api(`${base(studyId!)}/register/parameters/${enc(key!)}`),
    enabled: !!studyId && !!key,
  })
}

export function useRegisterHistory(studyId: string | null, keys: string[]) {
  const list = [...keys].sort().join(',')
  return useQuery<RegHistory>({
    queryKey: ['register-history', studyId, list],
    queryFn: () => api(`${base(studyId!)}/register/history?keys=${enc(list)}`),
    enabled: !!studyId && keys.length > 0,
  })
}

export function useRegisterRequests(studyId: string | null, status: string) {
  return useQuery<{ requests: RegRequest[] }>({
    queryKey: ['register-requests', studyId, status],
    queryFn: () => api(`${base(studyId!)}/register/requests?status=${enc(status)}`),
    enabled: !!studyId, refetchInterval: 20_000,
  })
}

export const raiseRequest = (studyId: string, key: string, value: string, reason: string) =>
  post<RegRequest>(`${base(studyId)}/team/register/requests`, { key, value, reason })

export const agreeRequest = (studyId: string, id: string, decision: 'agree' | 'object', note: string) =>
  post<RegRequest>(`${base(studyId)}/team/register/requests/${enc(id)}/agree`, { decision, note })

export const decideRequest = (studyId: string, id: string, decision: 'approve' | 'reject', reason: string) =>
  post<RegRequest>(`${base(studyId)}/team/register/requests/${enc(id)}/decide`, { decision, reason })

export const withdrawRequest = (studyId: string, id: string) =>
  post<RegRequest>(`${base(studyId)}/team/register/requests/${enc(id)}/withdraw`, {})

export const setValue = (studyId: string, key: string, value: string, reason: string) =>
  api(`${base(studyId)}/team/register/parameters/${enc(key)}`, { method: 'PUT', body: JSON.stringify({ value, reason }) })

export const sampleNow = (studyId: string, slow: boolean) =>
  post<{ recorded: number; keys: string[] }>(`${base(studyId)}/team/register/sample`, { slow })

/** The export for the tools site, fetched with the person's identity (a plain link would not carry it). */
export async function downloadMissionValues(studyId: string, format: 'json' | 'yaml'): Promise<void> {
  const text = await api<string | object>(`${base(studyId)}/register/export?format=${format}&download=1`)
  const body = typeof text === 'string' ? text : JSON.stringify(text, null, 1)
  const url = URL.createObjectURL(new Blob([body], { type: format === 'yaml' ? 'application/x-yaml' : 'application/json' }))
  const a = document.createElement('a')
  a.href = url
  a.download = `mission_values_${studyId}.${format}`
  document.body.appendChild(a)
  a.click()
  a.remove()
  URL.revokeObjectURL(url)
}

/** A register value as text: a number without trailing noise, a text as it is, null as null. */
export function fmtValue(v: RegValue): string | null {
  if (v === null || v === undefined) return null
  if (typeof v === 'string') return v
  if (!Number.isFinite(v)) return null
  if (v === 0) return '0'
  const a = Math.abs(v)
  if (a >= 1e6 || a < 1e-3) return v.toExponential(3)
  return String(Number(v.toPrecision(6)))
}
