/**
 * Verification planning (winter 2027): server calls and labels.
 * Server: routers/verification.py; rules: services/verification_entries.py, services/campaigns.py.
 * Docs: docs/plan_2027-01/SPACECDF_VERIFICATION.md.
 *
 * Labels are literal t() calls so the i18n check sees every key; French in locales/fr.u_vv.json.
 */
import type { TFunction } from 'i18next'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import type { Status } from '../components/ui'

const API = '/api'

export type Method = 'T' | 'A' | 'R' | 'I'
export type VLevel = 'unit' | 'subsystem' | 'spacecraft' | 'segment' | 'in_orbit'
export type VStage = 'development' | 'qualification' | 'acceptance' | 'pre_launch' | 'in_orbit'
export type TestKind = 'unit_test' | 'integration_test' | 'system_test'

export interface Entry {
  id: string; requirement_id: string; origin: string; method: Method | null; test_kind: TestKind | null
  level: VLevel | 'system' | null; stage: VStage | null; activity: string; acceptance_criterion: string | null
  role: string | null; item_model: string | null; facility: string | null; status: string; evidence_ref: string | null
  waiver_reason: string; notes: string; decided_by: string | null; decided_at: string | null; campaign_id: string | null; phase: string | null
}
export interface Offer { method: Method | null; level: VLevel | null; stage: VStage | null; test_kind: TestKind | null; why: { en: string; fr: string }; source: string; item_id?: string }
export interface Rollup { children: Array<{ id: string; code: string; level: string; entries: number; methods: string[]; levels: string[]; stages: string[] }>; children_total: number; children_verified: number; below_levels: string[]; below_stages: string[]; below_entries: number }
export interface Row {
  id: string; code: string; text: string; level: string; req_type: string | null; owner_role: string | null; must_have: boolean
  measure: string; parents: string[]; element_ids: string[]; entries: Entry[]; offers: Offer[]; rollup: Rollup
  gaps: string[]; complete: boolean; verifiable: boolean | null
}
export interface Summary {
  requirements: number; complete: number; entries: number; defined: number; done: number; waived: number; needs: number; needs_complete: number
  by_method: Record<string, number>; by_level: Record<string, number>; by_stage: Record<string, number>; gaps: Record<string, number>; alarm: number; in_campaign: number
}
export interface Matrix { rows: Row[]; total: number; summary: Summary; campaigns: Record<string, { code: string; name: string; name_fr: string }>; gap_text: Record<string, { en: string; fr: string }>; gap_severity: Record<string, 'alarm' | 'caution' | 'info'> }
export interface Campaign {
  id: string; code: string; name: string; name_fr: string; family: string; kind: string; level: string; stage: VStage; model: string; facility: string
  owner_role: string | null; order: number; depends_on: string[]; plan: { objectives: string; setup: string; success: string; risks: string; duration_wd: number | null }
  reason: { en?: string; fr?: string }; agreements: Record<string, { by: string; at: string }>; origin: string; requirement_codes: string[]; entry_ids: string[]
  agreement: { roles: string[]; agreed: string[]; missing: string[]; complete: boolean; shared: boolean }; order_problems: string[]
}
export interface TestPlan {
  campaigns: Campaign[]; unassigned: string[]; entries: Record<string, Entry>
  plan: { philosophy: string | null; rationale: string; decided_by: string | null; decided_role: string | null; decided_at: string | null }
  problems: Array<{ code: string; first: string; then: string }>; requirements: Record<string, { code: string; text: string; level: string }>
  summary: { campaigns: number; agreed: number; shared: number; entries: number; unassigned: number }
}

async function call<T>(path: string, init?: RequestInit): Promise<T> {
  const r = await fetch(`${API}${path}`, init)
  if (!r.ok) {
    let msg = `${r.status}`
    try { const j = await r.json(); msg = j?.detail?.message ?? (typeof j?.detail === 'string' ? j.detail : msg) } catch { /* not json */ }
    throw new Error(msg)
  }
  return r.json()
}
const json = (method: string, body?: unknown): RequestInit => ({ method, headers: { 'Content-Type': 'application/json' }, body: body === undefined ? undefined : JSON.stringify(body) })

export function useRequirementVerification(rid: string | null) {
  return useQuery<Row>({ queryKey: ['verification-row', rid], queryFn: () => call(`/requirements/${encodeURIComponent(rid!)}/verification`), enabled: !!rid })
}

export function useMatrix(studyId: string | null) {
  return useQuery<Matrix>({ queryKey: ['verification-matrix', studyId], queryFn: () => call(`/studies/${encodeURIComponent(studyId!)}/verification/matrix`), enabled: !!studyId, refetchInterval: 30_000 })
}

export function useVerificationSummary(studyId: string | null) {
  return useQuery<any>({ queryKey: ['verification-summary', studyId], queryFn: () => call(`/studies/${encodeURIComponent(studyId!)}/verification/summary`), enabled: !!studyId, staleTime: 10_000, refetchInterval: 30_000 })
}

export function useTestPlan(studyId: string | null) {
  return useQuery<TestPlan>({ queryKey: ['test-plan', studyId], queryFn: () => call(`/studies/${encodeURIComponent(studyId!)}/test-plan`), enabled: !!studyId })
}

/** Every write refreshes the requirement row, the matrix, the summary and the plan. */
export function useVerificationWrite(studyId: string | null) {
  const qc = useQueryClient()
  const done = () => {
    for (const k of ['verification-row', 'verification-matrix', 'verification-summary', 'test-plan', 'requirements']) qc.invalidateQueries({ queryKey: [k] })
  }
  const m = <A,>(fn: (a: A) => Promise<unknown>) => useMutation({ mutationFn: fn, onSuccess: done })
  const sid = encodeURIComponent(studyId ?? '')
  return {
    add: m((a: { rid: string; body: Record<string, unknown> }) => call(`/requirements/${encodeURIComponent(a.rid)}/verification`, json('POST', a.body))),
    none: m((a: { rid: string; reason: string }) => call(`/requirements/${encodeURIComponent(a.rid)}/verification/none`, json('POST', { reason: a.reason }))),
    decline: m((a: { rid: string; reason?: string }) => call(`/requirements/${encodeURIComponent(a.rid)}/verification/decline`, json('POST', { reason: a.reason ?? '' }))),
    patch: m((a: { id: string; body: Record<string, unknown> }) => call(`/verification-entries/${encodeURIComponent(a.id)}`, json('PATCH', a.body))),
    remove: m((id: string) => call(`/verification-entries/${encodeURIComponent(id)}`, json('DELETE'))),
    propose: m((_: void) => call(`/studies/${sid}/test-plan/propose`, json('POST'))),
    createCampaign: m((body: Record<string, unknown>) => call(`/studies/${sid}/test-plan/campaigns`, json('POST', body))),
    patchCampaign: m((a: { id: string; body: Record<string, unknown> }) => call(`/test-plan/campaigns/${a.id}`, json('PATCH', a.body))),
    deleteCampaign: m((id: string) => call(`/test-plan/campaigns/${id}`, json('DELETE'))),
    move: m((a: { id: string; add?: string[]; remove?: string[] }) => call(`/test-plan/campaigns/${a.id}/entries`, json('POST', { add: a.add ?? [], remove: a.remove ?? [] }))),
    split: m((a: { id: string; entry_ids: string[]; name: string }) => call(`/test-plan/campaigns/${a.id}/split`, json('POST', a))),
    merge: m((a: { ids: string[]; name?: string }) => call(`/studies/${sid}/test-plan/merge`, json('POST', a))),
    agree: m((a: { id: string; role?: string }) => call(`/test-plan/campaigns/${a.id}/agree`, json('POST', { role: a.role }))),
    order: m((ids: string[]) => call(`/studies/${sid}/test-plan/order`, json('PUT', { ids }))),
    philosophy: m((a: { philosophy: string; rationale: string }) => call(`/studies/${sid}/test-plan/philosophy`, json('PUT', a))),
  }
}

export const downloadUrl = {
  matrix: (sid: string, fmt: 'csv' | 'pdf' | 'se_trace', lang: string) => `${API}/studies/${encodeURIComponent(sid)}/verification/export?fmt=${fmt}&lang=${lang}`,
  draft: (sid: string, fmt: 'md' | 'pdf', lang: string) => `${API}/studies/${encodeURIComponent(sid)}/test-plan/draft?fmt=${fmt}&lang=${lang}`,
  handoff: (sid: string, tool: 'ait_kit' | 'mfg') => `${API}/studies/${encodeURIComponent(sid)}/test-plan/handoff?tool=${tool}`,
}

// ─── labels (literal t() calls) ──────────────────────────────────────────────

export const METHODS: Method[] = ['T', 'A', 'R', 'I']
export const LEVELS: VLevel[] = ['unit', 'subsystem', 'spacecraft', 'segment', 'in_orbit']
export const STAGES: VStage[] = ['development', 'qualification', 'acceptance', 'pre_launch', 'in_orbit']
export const TEST_KINDS: TestKind[] = ['unit_test', 'integration_test', 'system_test']

export function methodLabel(t: TFunction, m: string | null | undefined): string {
  switch (m) {
    case 'T': return t('Test')
    case 'A': return t('Analysis')
    case 'R': return t('Review of design')
    case 'I': return t('Inspection')
    default: return t('no method')
  }
}
export function levelLabel(t: TFunction, l: string | null | undefined): string {
  switch (l) {
    case 'unit': return t('unit', { context: 'verification level' })
    case 'subsystem': return t('subsystem', { context: 'verification level' })
    case 'spacecraft': case 'system': return t('spacecraft', { context: 'verification level' })
    case 'segment': return t('system / segment')
    case 'in_orbit': return t('in orbit')
    default: return t('level not set')
  }
}
export function stageLabel(t: TFunction, s: string | null | undefined): string {
  switch (s) {
    case 'development': return t('development', { context: 'verification stage' })
    case 'qualification': return t('qualification', { context: 'verification stage' })
    case 'acceptance': return t('acceptance', { context: 'verification stage' })
    case 'pre_launch': return t('pre-launch')
    case 'in_orbit': return t('in-orbit commissioning')
    default: return t('stage not set')
  }
}
export function testKindLabel(t: TFunction, k: string | null | undefined): string {
  switch (k) {
    case 'unit_test': return t('unit test')
    case 'integration_test': return t('integration test')
    case 'system_test': return t('system test')
    default: return ''
  }
}
export function statusLabel(t: TFunction, s: string): string {
  switch (s) {
    case 'planned': return t('planned', { context: 'verification' })
    case 'defined': return t('defined', { context: 'verification' })
    case 'in_progress': return t('in progress', { context: 'verification' })
    case 'passed': return t('done', { context: 'verification' })
    case 'failed': return t('failed', { context: 'verification' })
    case 'waived': return t('waived', { context: 'verification' })
    default: return s
  }
}
export const STATUS_TONE: Record<string, Status> = { planned: 'neutral', defined: 'info', in_progress: 'info', passed: 'ok', failed: 'alarm', waived: 'caution' }

export function gapLabel(t: TFunction, g: string): string {
  switch (g) {
    case 'none': return t('no verification yet')
    case 'unverifiable': return t('not verifiable as written')
    case 'test_no_criterion': return t('test with no success criterion')
    case 'below_level': return t('verified only below its level')
    case 'must_have_no_path': return t('must-have with no path to acceptance or orbit')
    case 'done_no_evidence': return t('done without evidence')
    case 'waived_no_reason': return t('waived without a reason')
    case 'no_role': return t('entry with no responsible role')
    case 'offer_open': return t('suggestion waiting for an answer')
    default: return g
  }
}
export function gapHelp(t: TFunction, g: string): string {
  switch (g) {
    case 'none': return t('No verification yet: say how this will be checked, or record why it cannot be.')
    case 'unverifiable': return t('Recorded as not verifiable as written: rewrite the requirement so it can be checked.')
    case 'test_no_criterion': return t('A test with no success criterion: write what result passes, from the requirement’s measure.')
    case 'below_level': return t('Verified only below the level where the requirement lives: add a check at its own level or say why the lower check is enough.')
    case 'must_have_no_path': return t('A must-have need or mission requirement with no verification that reaches acceptance or in-orbit commissioning, here or in the requirements under it.')
    case 'done_no_evidence': return t('Marked done with no evidence: name the report, record or run that shows it.')
    case 'waived_no_reason': return t('Waived with no reason: record the reason.')
    case 'no_role': return t('No responsible role on an entry: name the role that produces the evidence.')
    case 'offer_open': return t('A starting suggestion is waiting: accept it, change it or discard it.')
    default: return g
  }
}
export const GAP_TONE: Record<string, Status> = {
  none: 'alarm', unverifiable: 'alarm', must_have_no_path: 'alarm', test_no_criterion: 'caution', below_level: 'caution',
  done_no_evidence: 'caution', waived_no_reason: 'caution', no_role: 'caution', offer_open: 'info',
}

export function philosophyLabel(t: TFunction, p: string | null | undefined): string {
  switch (p) {
    case 'protoflight': return t('Protoflight')
    case 'prototype': return t('Prototype (qualification model, then flight model)')
    case 'hybrid': return t('Hybrid')
    default: return t('Not decided yet')
  }
}

/** One line: "Test (integration test) at spacecraft level, qualification". */
export function describe(t: TFunction, e: { method: string | null; test_kind?: string | null; level: string | null; stage: string | null }): string {
  const kind = e.method === 'T' && e.test_kind ? ` (${testKindLabel(t, e.test_kind)})` : ''
  if (e.level === 'in_orbit') return t('{{method}}{{kind}} in orbit, {{stage}}', { method: methodLabel(t, e.method), kind, stage: stageLabel(t, e.stage) })
  return t('{{method}}{{kind}} at {{level}} level, {{stage}}', { method: methodLabel(t, e.method), kind, level: levelLabel(t, e.level), stage: stageLabel(t, e.stage) })
}
