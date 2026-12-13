/**
 * From the API objects to the facts the task list reads (WP7). Pure: type-only imports, runs
 * under Node's type stripping (tests/test_guide_logic.py).
 *
 * Hand-off item 5: a server route returning GuideFacts would replace the eleven GETs the browser
 * makes for this (useFacts.ts).
 */
import type { GuideFacts, SubsystemFacts, TradeFacts, InputStateLite, VVFacts } from './tasks'

export interface RawFacts {
  study?: any
  elements?: any[]
  requirements?: any[]
  stakeholders?: { items?: any[] }
  modes?: { modes?: any[] }
  stations?: { selected?: any[] }
  trades?: { items?: Array<{ id: string; state: any }> }
  runs?: any[]
  conflicts?: { design?: any[]; analysis?: any[] }
  negotiations?: { counts?: { total?: number; agreed?: number } }
  ledger?: { counts?: { lines?: number; by_status?: { agreed?: number } } }
  interfaces?: any[]
  options?: any[]
  pending?: any[]
  decisions?: Array<{ id: string; status: string }>
  logbook?: { count?: number; unsaved?: number }
  done?: Record<string, any>
  /** week 4 coverage marks: element id → {state, owner, due} */
  parts?: Record<string, { state?: string } | undefined>
  myRoles?: string[]
  /** verification planning: GET /studies/{id}/verification/summary (winter 2027) */
  verification?: { summary?: { entries?: number; in_campaign?: number; alarm?: number }; complete_ids?: string[]; alarm_ids?: string[];
    campaigns?: number; campaigns_agreed?: number; philosophy?: string | null }
}

const DOMAINS: Record<string, string> = {
  power: 'power', eps: 'power', aocs: 'aocs', adcs: 'aocs', ttc: 'ttc', comms: 'ttc', communications: 'ttc', link: 'ttc',
  obc: 'obc', obdh: 'obc', data: 'obc', cdh: 'obc', structure: 'structure', structures: 'structure', mass: 'structure',
}
const dom = (e: any) => { const d = String(e?.subsystem_domain ?? '').toLowerCase(); return DOMAINS[d] ?? d }
const text = (v: unknown) => String(v ?? '').trim()
const UNIT_TYPES = ['equipment', 'component', 'unit', 'assembly']

/** Requirements with a method and a threshold (the V&V analysis reads these). */
export function reqsWithThreshold(requirements: any[] | undefined): number {
  return (requirements ?? []).filter(r => r?.threshold_param_path && (r.verification_method || (r.verification_methods ?? []).length)).length
}

export function buildFacts(raw: RawFacts, inputs: Record<string, InputStateLite>, gateOpen: Record<string, boolean>): GuideFacts {
  const need = raw.study?.mission_need ?? {}
  const els = (raw.elements ?? []).filter(e => e && !e.deleted_at)
  const reqs = (raw.requirements ?? []).filter(Boolean)
  const kids = (id: string) => els.filter(e => e.parent_id === id)
  const stakeholders: any[] = raw.stakeholders?.items ?? need.stakeholders ?? []

  // needs: requirements at the stakeholder level
  const needs = reqs.filter(r => r.level === 'stakeholder')
  const hay = (r: any) => `${text(r.source_ref)} ${text(r.category)} ${text(r.rationale)} ${text(r.text)}`.toLowerCase()
  const named = stakeholders.filter(s => text(s.name) && needs.some(n => hay(n).includes(text(s.name).toLowerCase()))).length
  // teams that do not name the group in the need: count needs against groups
  const withNeeds = named > 0 ? named : Math.min(needs.length, stakeholders.length)
  const parentsOf = (r: any): string[] => [r.parent_id, r.derived_from_requirement_id, ...(r.parent_ids ?? [])].filter(Boolean)
  const covered = needs.filter(n => reqs.some(r => r.level === 'mission' && parentsOf(r).includes(n.id))).length
  const mission = reqs.filter(r => r.level === 'mission')
  // winter 2027: a requirement says how it is checked when it has a verification entry (or a recorded
  // reason); without the verification summary, the record's method field is read as before
  const ver = raw.verification
  const done = new Set(ver?.complete_ids ?? [])
  const hasMethod = (r: any) => (ver ? done.has(r.id) : (!!r.verification_method || (r.verification_methods ?? []).length > 0))

  // segments
  const segs = els.filter(e => e.element_type === 'segment')
  const described = (e: any) => text(e.description).length >= 10
  const nonSpace = segs.filter(e => e.segment !== 'space')
  const hasContent = (e: any) => kids(e.id).length > 0 || reqs.some(r => r.element_id === e.id)

  // subsystems by domain
  const ifs = (raw.interfaces ?? []).filter(i => i && !i.deleted_at)
  const subsystems: Record<string, SubsystemFacts> = {}
  for (const s of els.filter(e => e.element_type === 'subsystem')) {
    const d = dom(s)
    if (!d || subsystems[d]) continue
    const ch = kids(s.id).filter(c => UNIT_TYPES.includes(c.element_type) || !c.element_type)
    const ids = new Set([s.id, ...ch.map(c => c.id)])
    const mine = ifs.filter(i => ids.has(i.from_element_id) || ids.has(i.to_element_id))
    subsystems[d] = {
      id: s.id, name: s.name, hasNumbers: s.mass_kg != null && s.power_avg_w != null,
      children: ch.length, childrenSized: ch.filter(c => c.mass_kg != null && c.power_avg_w != null).length,
      childrenCovered: ch.filter(c => !!raw.parts?.[c.id]?.state).length, childrenOpen: ch.filter(c => raw.parts?.[c.id]?.state === 'open').length,
      requirements: reqs.filter(r => ids.has(r.element_id)).length,
      requirementsVerified: reqs.filter(r => ids.has(r.element_id) && done.has(r.id)).length,
      interfaces: mine.length, interfacesSuggested: mine.filter(i => i.status === 'suggested').length, conflictsOpen: 0,
    }
  }

  const trades: TradeFacts[] = (raw.trades?.items ?? []).map(it => {
    const st = it.state ?? {}
    const note = text(st.note)
    return {
      id: it.id, title: text(st.title), level: text(st.level), seat: text(st.seat),
      tool: note.includes('from the orbit tool') ? 'orbit' : note.includes('from the ground tool') ? 'ground' : '',
      decided: st.status === 'decided' && !!st.decision?.selected, rationale: text(st.decision?.rationale).length > 0,
      options: Array.isArray(st.options) ? st.options.length : 0,
    }
  })

  // latest run per analysis (the list is newest first or not: compare times)
  const analyses: GuideFacts['analyses'] = {}
  const latest: Record<string, any> = {}
  for (const r of raw.runs ?? []) {
    const cur = latest[r.analysis]
    if (!cur || String(r.finished_at || r.started_at) > String(cur.finished_at || cur.started_at)) latest[r.analysis] = r
  }
  for (const [k, r] of Object.entries(latest)) analyses[k] = { status: r.status, stale: !!r.stale, gateOpen: !!gateOpen[k] }

  const openConflicts = [...(raw.conflicts?.design ?? []), ...(raw.conflicts?.analysis ?? [])].filter(c => !c.resolved)
  const roles = raw.myRoles ?? []

  return {
    studyExists: !!raw.study,
    problem: text(need.problem_statement).length > 0,
    objectives: (need.objectives ?? []).length,
    alternativeChosen: !!need.selected_alternative_id && text(need.selection_rationale).length > 0,
    stakeholders: stakeholders.length, stakeholdersWithNeeds: withNeeds, needs: needs.length,
    needsNoMeasure: needs.filter(n => !text(n.rationale) && n.threshold_value == null).length, needsCovered: covered,
    missionReqs: mission.length, missionReqsNoMethod: mission.filter(r => !hasMethod(r)).length,
    segments: segs.length, segmentsDescribed: segs.filter(described).length,
    nonSpaceSegments: nonSpace.length, nonSpaceSegmentsDefined: nonSpace.filter(e => described(e) && hasContent(e)).length,
    modes: (raw.modes?.modes ?? []).length,
    stationsSelected: (raw.stations?.selected ?? []).length,
    options: (raw.options ?? []).filter(o => o && !o.is_baseline && !o.deleted_at).length,
    trades, inputs, analyses, subsystems,
    conflictsOpen: openConflicts.length,
    negotiations: { total: raw.negotiations?.counts?.total ?? 0, agreed: raw.negotiations?.counts?.agreed ?? 0 },
    ledger: { lines: raw.ledger?.counts?.lines ?? 0, agreed: raw.ledger?.counts?.by_status?.agreed ?? 0 },
    pendingForMe: (raw.pending ?? []).filter(p => p.status === 'pending' && roles.includes(p.owner_seat)).length,
    pdrMustFail: null,
    decisionsRecorded: (raw.decisions ?? []).filter(d => d.status === 'recorded').map(d => d.id),
    logbook: { count: raw.logbook?.count ?? 0, unsaved: raw.logbook?.unsaved ?? 0 },
    doneMarks: raw.done ?? {},
    vv: vvFacts(reqs, ver, done),
  }
}

function vvFacts(reqs: any[], ver: RawFacts['verification'], done: Set<string>): VVFacts {
  const live = reqs.filter(r => r.status !== 'retired')
  const of = (pred: (r: any) => boolean): [number, number] => { const xs = live.filter(pred); return [xs.length, xs.filter(r => done.has(r.id)).length] }
  const [needs, needsComplete] = of(r => r.level === 'stakeholder')
  const [mission, missionComplete] = of(r => r.level === 'mission' && !String(r.code ?? '').startsWith('OBJ-'))
  const [regulatory, regulatoryComplete] = of(r => r.req_type === 'regulatory' || r.category === 'regulatory')
  const alarm = (ver?.alarm_ids ?? []).length
  return {
    requirements: live.length, complete: done.size, needs, needsComplete, mission, missionComplete, regulatory, regulatoryComplete,
    alarm: ver ? alarm : live.length, entries: ver?.summary?.entries ?? 0, inCampaign: ver?.summary?.in_campaign ?? 0,
    campaigns: ver?.campaigns ?? 0, campaignsAgreed: ver?.campaigns_agreed ?? 0, philosophy: !!ver?.philosophy,
  }
}
