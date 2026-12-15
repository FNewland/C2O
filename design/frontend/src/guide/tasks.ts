/**
 * Task flow per role and week (WP7, winter 2027). Pure: no imports, runs under Node's type
 * stripping (tests/test_guide_logic.py). The texts are in content.ts, keyed by task id.
 *
 * The list is derived from the study's state (GuideFacts), the roles a person holds and the week
 * the instructor set. A task is:
 *   later    its week has not been opened (shown as an outline line only)
 *   waiting  its week is open but something it needs does not exist yet (the list says what,
 *            and which role provides it)
 *   ready    it can be worked on
 *   done     the model shows its result, or a role closed it by hand
 *   recheck  it was done, then something it rests on changed ("the orbit changed after the
 *            power sizing: check it again")
 * The first recheck, else the first ready task, is the current one. Nothing is forbidden: a
 * person may open any task; the order is advice the tool gives, and the iteration it causes
 * comes back as recheck tasks.
 *
 * A task says what must be decided and what to weigh. It never holds the answer.
 */

export type Week = 1 | 2 | 3 | 4 | 5
export type Level = 'mission' | 'segment' | 'system' | 'subsystem' | 'unit'
export type TaskStatus = 'later' | 'waiting' | 'ready' | 'done' | 'recheck'
/** routine: entering or reading; judgement: one role weighs a trade; collaborative: several roles at once */
export type TaskKind = 'routine' | 'judgement' | 'collaborative'
export type InputStateLite = 'missing' | 'unconfirmed' | 'changed' | 'defined' | 'default_accepted'

export interface SubsystemFacts {
  id: string; name: string
  hasNumbers: boolean; children: number; childrenSized: number
  /** elements the subteam marked sized, decided, or open with an owner and a date (week 4) */
  childrenCovered: number; childrenOpen: number
  requirements: number; interfaces: number; interfacesSuggested: number; conflictsOpen: number
  /** winter 2027: requirements of the subsystem that say how they are verified (an entry or a recorded reason) */
  requirementsVerified?: number
}
/** Verification planning (winter 2027): /api/studies/{id}/verification/summary. */
export interface VVFacts {
  requirements: number; complete: number; needs: number; needsComplete: number; mission: number; missionComplete: number
  regulatory: number; regulatoryComplete: number; alarm: number; entries: number; inCampaign: number
  campaigns: number; campaignsAgreed: number; philosophy: boolean
}
export const EMPTY_VV: VVFacts = { requirements: 0, complete: 0, needs: 0, needsComplete: 0, mission: 0, missionComplete: 0,
  regulatory: 0, regulatoryComplete: 0, alarm: 0, entries: 0, inCampaign: 0, campaigns: 0, campaignsAgreed: 0, philosophy: false }
export interface TradeFacts { id: string; title: string; level: string; seat: string; tool: string; decided: boolean; rationale: boolean; options: number }

export interface GuideFacts {
  studyExists: boolean
  problem: boolean; objectives: number; alternativeChosen: boolean
  stakeholders: number; stakeholdersWithNeeds: number; needs: number; needsNoMeasure: number; needsCovered: number
  missionReqs: number; missionReqsNoMethod: number
  segments: number; segmentsDescribed: number; nonSpaceSegments: number; nonSpaceSegmentsDefined: number
  modes: number
  stationsSelected: number
  /** design options beside the baseline */
  options: number
  trades: TradeFacts[]
  /** state of each analysis input (gating.ts inputState) */
  inputs: Record<string, InputStateLite>
  analyses: Record<string, { status: string; stale: boolean; gateOpen: boolean } | undefined>
  /** keyed by domain: payload, power, aocs, ttc, obc, thermal, structure, propulsion */
  subsystems: Record<string, SubsystemFacts | undefined>
  conflictsOpen: number
  negotiations: { total: number; agreed: number }
  ledger: { lines: number; agreed: number }
  pendingForMe: number
  pdrMustFail: number | null
  /** catalogue decision ids this person has recorded in the logbook */
  decisionsRecorded: string[]
  logbook: { count: number; unsaved: number }
  /** tasks closed by hand: id → who */
  doneMarks: Record<string, { by?: string; role?: string; at?: string | null } | undefined>
  /** verification planning (absent before the facts are read) */
  vv?: VVFacts
}

export interface Need {
  /** an input that must be defined (gating.ts key) */
  input?: string
  /** a task that must be done first */
  task?: string
  /** roles that provide it */
  from: string[]
}

export interface OpenTarget { level: number; panel: string; section?: string; domain?: string; segment?: string }

export interface TaskDef {
  id: string
  /** content.ts key (several role tasks share one template) */
  content: string
  week: Week
  /** who sees it: role ids, 'all' (everyone but observers) or 'design' (everyone but customers and observers) */
  roles: string[] | 'all' | 'design'
  /** other roles to do it with */
  with: string[]
  level: Level
  kind: TaskKind
  open: OpenTarget
  /** activity tabs the task uses (everything else is hidden in focus mode) */
  tabs: string[]
  /** sections of the Decide and Analyses tabs the task uses (empty = all) */
  sections: string[]
  needs: Need[]
  /** inputs the result rests on: a change in one of them after the task is done asks for a recheck */
  uses: string[]
  /** catalogue decisions to record (logbook) */
  decisions: string[]
  analysis?: string
  /** domain of a subsystem task */
  domain?: string
  /** closed by hand: the model cannot show completion */
  manual: boolean
  /** [done so far, of]; done when the two are equal and of > 0 */
  progress: (f: GuideFacts) => [number, number]
}

export interface TaskState {
  def: TaskDef
  status: TaskStatus
  current: boolean
  progress: [number, number]
  /** unmet needs (status waiting) */
  missing: Need[]
  /** inputs that changed (status recheck) and whether the analysis is stale */
  changed: string[]
  stale: boolean
  closedBy?: { by?: string; role?: string; at?: string | null }
  /** done, with decisions listed, none of them recorded by this person */
  decisionOpen: boolean
}

// ─── roles ───────────────────────────────────────────────────────────────────

export interface DomainRole {
  role: string
  domains: string[]
  /** the analysis that sizes the subsystem */
  analysis: string
  /** extra tabs the role's sizing uses */
  tabs: string[]
  arch: string[]
  size: string[]
  uses: string[]
}

/** The subsystem roles of weeks 3 and 4, with the catalogue decisions each one owns. */
export const DOMAIN_ROLES: DomainRole[] = [
  { role: 'payload_lead', domains: ['payload'], analysis: 'ground_segment', tabs: ['modes', 'tmtc'], arch: ['D-1.4-PAYLOAD'], size: ['D-2.3-PAYLOAD'], uses: ['orbit', 'payload.performance'] },
  { role: 'power_engineer', domains: ['power'], analysis: 'mission_simulation', tabs: ['modes', 'electrical'], arch: ['D-3.1-EPS'], size: ['D-3.1-ARRAY', 'D-3.1-BATTERY'], uses: ['orbit', 'modes'] },
  { role: 'aocs_engineer', domains: ['aocs'], analysis: 'physics', tabs: ['aocs'], arch: ['D-3.2-AOCS'], size: ['D-3.2-WHEELS', 'D-3.2-POINTING'], uses: ['orbit', 'payload.performance'] },
  { role: 'comms_engineer', domains: ['ttc', 'obc'], analysis: 'ground_segment', tabs: ['data', 'tmtc', 'licensing'], arch: ['D-3.3-BAND'], size: ['D-3.3-LINK', 'D-3.3-DATA'], uses: ['orbit', 'ground.stations', 'payload.resources'] },
  { role: 'thermal_engineer', domains: ['thermal'], analysis: 'physics', tabs: ['modes'], arch: ['D-3.1-THERMAL'], size: [], uses: ['orbit', 'modes'] },
  { role: 'structures_engineer', domains: ['structure'], analysis: 'physics', tabs: ['spacecraft'], arch: ['D-3.4-FORMFACTOR'], size: ['D-1.3-FOS'], uses: ['mission.mass_limit'] },
  { role: 'propulsion_engineer', domains: ['propulsion'], analysis: 'physics', tabs: ['licensing'], arch: ['D-3.4-PROPULSION'], size: ['D-2.3-DEBRIS'], uses: ['orbit', 'mission.lifetime'] },
]
export const DOMAIN_ROLE_IDS = DOMAIN_ROLES.map(r => r.role)
const NOT_DESIGN = ['customer', 'observer']

/** "team_leader+systems_engineer" (a merged role of the 4- and 6-role rooms) → its parts. */
export function splitRoles(roles: Array<string | null | undefined>): string[] {
  const out: string[] = []
  for (const r of roles) for (const p of String(r ?? '').split('+')) if (p && !out.includes(p)) out.push(p)
  return out
}

function sees(def: TaskDef, roles: string[]): boolean {
  if (roles.includes('instructor')) return true
  if (def.roles === 'all') return roles.some(r => r !== 'observer')
  if (def.roles === 'design') return roles.some(r => !NOT_DESIGN.includes(r))
  return def.roles.some(r => roles.includes(r))
}

// ─── task definitions ────────────────────────────────────────────────────────

const yes = (b: boolean): [number, number] => [b ? 1 : 0, 1]
const marked = (id: string) => (f: GuideFacts): [number, number] => yes(!!f.doneMarks[id])
const sub = (f: GuideFacts, domains: string[]) => domains.map(d => f.subsystems[d]).filter((s): s is SubsystemFacts => !!s)
const defined = (f: GuideFacts, key: string) => f.inputs[key] === 'defined' || f.inputs[key] === 'default_accepted'
const decidedTrade = (f: GuideFacts, test: (t: TradeFacts) => boolean) => f.trades.some(t => t.decided && t.rationale && test(t))
const isOrbitTrade = (t: TradeFacts) => t.tool === 'orbit' || /orbit|orbite/i.test(t.title)
const vv = (f: GuideFacts): VVFacts => f.vv ?? EMPTY_VV

function task(d: Partial<TaskDef> & Pick<TaskDef, 'id' | 'week' | 'roles' | 'level' | 'kind' | 'open' | 'progress'>): TaskDef {
  return { content: d.id, with: [], tabs: [d.open.panel], sections: [], needs: [], uses: [], decisions: [], manual: false, ...d }
}

const WEEK1: TaskDef[] = [
  task({ id: 'w1.need', week: 1, roles: 'all', level: 'mission', kind: 'collaborative', open: { level: 0, panel: 'trace' },
    decisions: ['D-1.4-PROBLEM', 'D-1.4-STAKEHOLDERS', 'D-1.4-OBJECTIVES'],
    progress: f => [(f.problem ? 1 : 0) + (f.stakeholders > 0 ? 1 : 0) + (f.objectives >= 2 ? 1 : 0), 3] }),
  task({ id: 'w1.alternatives', week: 1, roles: 'all', level: 'mission', kind: 'judgement', open: { level: 0, panel: 'decide', section: 'mission-trade' },
    sections: ['mission-trade'], decisions: ['D-1.4-SPACE'], needs: [{ task: 'w1.need', from: ['team_leader'] }],
    progress: f => yes(f.alternativeChosen) }),
  task({ id: 'w1.create', week: 1, roles: 'all', level: 'mission', kind: 'judgement', open: { level: 0, panel: 'blocks' },
    decisions: ['D-1.4-ARCHITECTURE'], needs: [{ task: 'w1.alternatives', from: ['team_leader'] }],
    progress: f => yes(f.studyExists && f.segments > 0) }),
]

const WEEK2: TaskDef[] = [
  task({ id: 'w2.needs', week: 2, roles: ['customer'], level: 'mission', kind: 'collaborative', open: { level: 0, panel: 'requirements', section: 'stakeholder' },
    tabs: ['requirements', 'trace'], decisions: ['D-1.4-STAKEHOLDERS'],
    progress: f => [Math.min(f.stakeholdersWithNeeds, f.stakeholders) + (f.needs > 0 && f.needsNoMeasure === 0 ? 1 : 0), Math.max(f.stakeholders, 1) + 1] }),
  task({ id: 'w2.needs.review', week: 2, roles: ['customer', 'team_leader'], with: ['systems_engineer'], level: 'mission', kind: 'collaborative',
    open: { level: 0, panel: 'requirements', section: 'stakeholder' }, tabs: ['requirements', 'trace'], manual: true,
    decisions: ['D-1.4-OBJECTIVES'], needs: [{ task: 'w2.needs', from: ['customer'] }], progress: marked('w2.needs.review') }),
  task({ id: 'w2.blocks', week: 2, roles: 'design', level: 'segment', kind: 'collaborative', open: { level: 0, panel: 'blocks' },
    tabs: ['blocks', 'functions'], decisions: ['D-1.4-ARCHITECTURE'], needs: [{ task: 'w2.needs.review', from: ['customer', 'team_leader'] }],
    progress: f => [f.segmentsDescribed, Math.max(f.segments, 1)] }),
  task({ id: 'w2.payload', week: 2, roles: ['payload_lead'], with: ['customer'], level: 'mission', kind: 'judgement', open: { level: 0, panel: 'trace' },
    tabs: ['trace', 'requirements', 'analyses'], sections: ['physics', 'design_loop'], decisions: ['D-1.4-PAYLOAD'], needs: [{ task: 'w2.needs.review', from: ['customer', 'team_leader'] }],
    progress: f => yes(defined(f, 'payload.performance')) }),
  task({ id: 'w2.modes', week: 2, roles: ['mission_analyst'], with: ['power_engineer', 'payload_lead', 'comms_engineer'], level: 'mission', kind: 'collaborative',
    // P7: the Modes tab is offered from the space segment down, so the task opens on the spacecraft
    open: { level: 2, panel: 'modes' }, tabs: ['modes', 'analyses'], sections: ['mission_simulation'], decisions: ['D-1.4-CONOPS'], needs: [{ task: 'w2.needs.review', from: ['customer', 'team_leader'] }],
    progress: f => [(f.modes >= 3 ? 1 : 0) + (defined(f, 'modes') ? 1 : 0), 2] }),
  task({ id: 'w2.requirements', week: 2, roles: ['systems_engineer', 'team_leader', 'customer'], level: 'mission', kind: 'collaborative',
    open: { level: 0, panel: 'requirements', section: 'mission' }, tabs: ['requirements', 'trace', 'analyses'], sections: ['design_loop'], decisions: ['D-2.1-BASELINE'],
    needs: [{ task: 'w2.needs.review', from: ['customer', 'team_leader'] }],
    progress: f => [Math.min(f.needsCovered, f.needs) + (f.missionReqs > 0 && f.missionReqsNoMethod === 0 ? 1 : 0)
      + (defined(f, 'mission.lifetime') ? 1 : 0) + (defined(f, 'mission.mass_limit') ? 1 : 0), Math.max(f.needs, 1) + 3] }),
  task({ id: 'w2.verify', week: 2, roles: ['customer', 'systems_engineer', 'team_leader'], level: 'mission', kind: 'collaborative',
    open: { level: 0, panel: 'requirements', section: 'stakeholder' }, tabs: ['requirements', 'trace'], decisions: ['D-4.2-METHODS'],
    needs: [{ task: 'w2.needs', from: ['customer'] }],
    progress: f => [vv(f).needsComplete + vv(f).missionComplete, Math.max(vv(f).needs + vv(f).mission, 1)] }),
  task({ id: 'w2.orbit', week: 2, roles: ['mission_analyst'], with: ['payload_lead', 'power_engineer', 'comms_engineer'], level: 'mission', kind: 'collaborative',
    open: { level: 0, panel: 'decide', section: 'orbit-trade' }, tabs: ['decide', 'analyses'], sections: ['orbit-trade', 'trades'],
    decisions: ['D-2.3-ORBIT'], uses: ['payload.performance', 'mission.lifetime'],
    needs: [{ input: 'payload.performance', from: ['payload_lead'] }, { input: 'mission.lifetime', from: ['customer', 'team_leader'] }],
    progress: f => [(decidedTrade(f, isOrbitTrade) ? 1 : 0) + (defined(f, 'orbit') ? 1 : 0), 2] }),
  task({ id: 'w2.trade', week: 2, roles: ['team_leader', 'systems_engineer', 'payload_lead', 'power_engineer', 'aocs_engineer', 'comms_engineer', 'thermal_engineer', 'structures_engineer', 'propulsion_engineer', 'cost_engineer'],
    level: 'mission', kind: 'judgement', open: { level: 0, panel: 'decide', section: 'trades' }, tabs: ['decide'], sections: ['trades'],
    needs: [{ task: 'w2.requirements', from: ['systems_engineer'] }],
    progress: f => yes(decidedTrade(f, t => !isOrbitTrade(t))) }),
  task({ id: 'w2.ground', week: 2, roles: ['mission_analyst', 'comms_engineer'], with: ['customer', 'team_leader'], level: 'segment', kind: 'collaborative',
    open: { level: 1, panel: 'analyses', section: 'ground_segment', segment: 'ground' }, tabs: ['analyses', 'decide', 'blocks'], sections: ['ground_segment', 'ground-trade', 'contacts'],
    decisions: ['D-5.1-GROUND'], uses: ['orbit'], needs: [{ input: 'orbit', from: ['mission_analyst'] }],
    progress: f => [(f.stationsSelected > 0 ? 1 : 0) + (defined(f, 'ground.stations') ? 1 : 0), 2] }),
  task({ id: 'w2.segments', week: 2, roles: ['team_leader', 'systems_engineer', 'customer'], with: ['mission_analyst'], level: 'segment', kind: 'collaborative',
    open: { level: 0, panel: 'blocks' }, tabs: ['blocks', 'requirements'], needs: [{ task: 'w2.blocks', from: ['systems_engineer'] }],
    progress: f => [f.nonSpaceSegmentsDefined, Math.max(f.nonSpaceSegments, 1)] }),
  task({ id: 'w2.log', content: 'log', week: 2, roles: 'all', level: 'mission', kind: 'routine', open: { level: 0, panel: 'blocks' }, tabs: [],
    progress: f => yes(f.logbook.count > 0 && f.logbook.unsaved === 0) }),
]

function domainTasks(r: DomainRole): TaskDef[] {
  const d0 = r.domains[0]
  const base = { roles: [r.role], domain: d0 }
  const ss = (f: GuideFacts) => sub(f, r.domains)
  const all = (f: GuideFacts, n: (s: SubsystemFacts) => boolean): [number, number] => { const s = ss(f); return [s.filter(n).length, Math.max(s.length, 1)] }
  return [
    task({ ...base, id: `w3.read:${r.role}`, content: 'w3.read', week: 3, level: 'subsystem', kind: 'routine',
      open: { level: 3, panel: 'requirements', domain: d0 }, tabs: ['requirements', 'blocks', 'functions'], with: ['systems_engineer'],
      progress: f => all(f, s => s.requirements > 0) }),
    task({ ...base, id: `w3.numbers:${r.role}`, content: 'w3.numbers', week: 3, level: 'subsystem', kind: 'judgement',
      open: { level: 2, panel: 'blocks' }, tabs: ['blocks', 'budget', 'modes', 'analyses'], sections: [r.analysis, 'physics'],
      needs: [{ task: `w3.read:${r.role}`, from: [r.role] }],
      progress: f => { const k = r.domains.map(d => `budget.${d}`); return [k.filter(x => defined(f, x)).length, k.length] } }),
    task({ ...base, id: `w3.arch:${r.role}`, content: `w3.arch:${r.role}`, week: 3, level: 'subsystem', kind: 'judgement',
      open: { level: 3, panel: 'decide', section: 'trades', domain: d0 }, tabs: ['decide', 'blocks', ...r.tabs], sections: ['arch-trades', 'trades'],
      decisions: r.arch, uses: r.uses, needs: [{ task: `w3.read:${r.role}`, from: [r.role] }, ...r.uses.map(u => ({ input: u, from: ownersOf(u) }))],
      progress: f => yes(decidedTrade(f, t => t.seat === r.role) || r.arch.some(x => f.decisionsRecorded.includes(x))) }),
    task({ ...base, id: `w3.size:${r.role}`, content: `w3.size:${r.role}`, week: 3, level: 'subsystem', kind: 'judgement', analysis: r.analysis,
      open: { level: 2, panel: 'analyses', section: r.analysis, domain: d0 }, tabs: ['analyses', 'budget', ...r.tabs], sections: [r.analysis, 'link_budget'],
      decisions: r.size, uses: r.uses, needs: [{ task: `w3.numbers:${r.role}`, from: [r.role] }],
      progress: f => { const a = f.analyses[r.analysis]; return [(a && a.status === 'ok' && a.gateOpen ? 1 : 0) + (f.options > 0 ? 1 : 0), 2] } }),
    task({ ...base, id: `w3.verify:${r.role}`, content: 'w3.verify', week: 3, level: 'subsystem', kind: 'judgement',
      open: { level: 3, panel: 'requirements', domain: d0 }, tabs: ['requirements', 'blocks'], with: ['systems_engineer'],
      decisions: ['D-4.2-METHODS'], needs: [{ task: `w3.read:${r.role}`, from: [r.role] }],
      progress: f => { const s = ss(f); const n = s.reduce((a, x) => a + x.requirements, 0); return [Math.min(s.reduce((a, x) => a + (x.requirementsVerified ?? 0), 0), n), Math.max(n, 1)] } }),
    task({ ...base, id: `w4.equipment:${r.role}`, content: 'w4.equipment', week: 4, level: 'unit', kind: 'judgement',
      open: { level: 3, panel: 'blocks', domain: d0 }, tabs: ['blocks', 'spacecraft', 'decide'], sections: ['trades'],
      decisions: ['D-3.4-EQUIPMENT'], needs: [{ task: `w3.arch:${r.role}`, from: [r.role] }],
      progress: f => all(f, s => s.children > 0) }),
    task({ ...base, id: `w4.parts:${r.role}`, content: 'w4.parts', week: 4, level: 'unit', kind: 'judgement',
      open: { level: 3, panel: 'blocks', domain: d0 }, tabs: ['blocks', 'spacecraft', 'modes', 'fdir', ...r.tabs],
      needs: [{ task: `w4.equipment:${r.role}`, from: [r.role] }],
      progress: f => { const s = ss(f); return [s.reduce((n, x) => n + x.childrenCovered, 0), Math.max(s.reduce((n, x) => n + x.children, 0), 1)] } }),
    task({ ...base, id: `w4.interfaces:${r.role}`, content: 'w4.interfaces', week: 4, level: 'subsystem', kind: 'collaborative',
      open: { level: 2, panel: 'interfaces', domain: d0 }, tabs: ['interfaces', 'icd', 'electrical', 'data'], with: ['systems_engineer'],
      decisions: ['D-2.4-INTERFACES'], needs: [{ task: `w4.equipment:${r.role}`, from: [r.role] }],
      progress: f => all(f, s => s.interfaces > 0 && s.interfacesSuggested === 0) }),
    task({ ...base, id: `w4.asks:${r.role}`, content: 'w4.asks', week: 4, level: 'subsystem', kind: 'collaborative', manual: true,
      open: { level: 2, panel: 'decide', section: 'negotiations', domain: d0 }, tabs: ['decide', 'budget'], sections: ['negotiations', 'open-items', 'changes'],
      needs: [{ task: `w3.size:${r.role}`, from: [r.role] }], progress: marked(`w4.asks:${r.role}`) }),
  ]
}

const INPUT_OWNERS: Record<string, string[]> = {
  orbit: ['mission_analyst'], modes: ['mission_analyst', 'power_engineer'], 'payload.performance': ['payload_lead'], 'payload.resources': ['payload_lead'],
  'ground.stations': ['mission_analyst', 'comms_engineer'], 'mission.lifetime': ['customer', 'team_leader'], 'mission.mass_limit': ['systems_engineer'],
  'mission.class': ['team_leader', 'systems_engineer'], link: ['comms_engineer'],
}
export function ownersOf(input: string): string[] {
  if (INPUT_OWNERS[input]) return INPUT_OWNERS[input]
  const m = /^budget\.(.+)$/.exec(input)
  if (m) { const r = DOMAIN_ROLES.find(x => x.domains.includes(m[1])); return r ? [r.role] : ['systems_engineer'] }
  return ['systems_engineer']
}

const allDomains = DOMAIN_ROLES.flatMap(r => r.domains)

const WEEK34_SYSTEM: TaskDef[] = [
  task({ id: 'w3.se.flowdown', week: 3, roles: ['systems_engineer'], with: DOMAIN_ROLE_IDS, level: 'system', kind: 'collaborative',
    open: { level: 2, panel: 'requirements' }, tabs: ['requirements', 'trace', 'functions'], decisions: ['D-2.1-FLOWDOWN'],
    progress: f => { const s = sub(f, allDomains); return [s.filter(x => x.requirements > 0).length, Math.max(s.length, 1)] } }),
  task({ id: 'w3.se.budgets', week: 3, roles: ['systems_engineer'], with: DOMAIN_ROLE_IDS, level: 'system', kind: 'collaborative',
    open: { level: 2, panel: 'budget' }, tabs: ['budget', 'analyses'], sections: ['design_loop'], decisions: ['D-2.4-MASS'], uses: ['mission.mass_limit'],
    needs: [{ input: 'mission.mass_limit', from: ['systems_engineer'] }],
    progress: f => [(f.ledger.lines > 0 ? 1 : 0) + allDomains.filter(d => defined(f, `budget.${d}`)).length, allDomains.length + 1] }),
  task({ id: 'w3.ma.energy', week: 3, roles: ['mission_analyst'], with: ['power_engineer', 'thermal_engineer'], level: 'system', kind: 'collaborative',
    open: { level: 2, panel: 'modes', section: 'energy' }, tabs: ['modes', 'analyses', 'ops'], sections: ['mission_simulation'], decisions: ['D-5.2-MODES'],
    uses: ['orbit'], needs: [{ input: 'orbit', from: ['mission_analyst'] }, { input: 'modes', from: ['mission_analyst', 'power_engineer'] }],
    progress: f => { const a = f.analyses.mission_simulation; return yes(!!a && a.status === 'ok' && a.gateOpen) } }),
  task({ id: 'w3.tl.plan', week: 3, roles: ['team_leader'], with: ['systems_engineer'], level: 'system', kind: 'judgement', manual: true,
    open: { level: 2, panel: 'blocks' }, tabs: ['blocks', 'budget', 'requirements', 'decide'], sections: ['open-items'], decisions: ['D-4.3-RISKS'],
    progress: marked('w3.tl.plan') }),
  task({ id: 'w3.customer', week: 3, roles: ['customer'], with: ['systems_engineer'], level: 'mission', kind: 'collaborative', manual: true,
    open: { level: 0, panel: 'requirements' }, tabs: ['requirements', 'trace'], progress: marked('w3.customer') }),
  task({ id: 'w3.cost', week: 3, roles: ['cost_engineer'], with: ['team_leader'], level: 'system', kind: 'judgement',
    open: { level: 2, panel: 'budget', section: 'cost' }, tabs: ['budget', 'analyses'], sections: ['fmeca'], decisions: ['D-4.4-COST'],
    progress: f => yes(f.decisionsRecorded.includes('D-4.4-COST')) }),
  // ── regulation and licensing (winter 2027): each obligation gives requirements with their verification
  task({ id: 'w3.lic.spectrum', week: 3, roles: ['comms_engineer'], with: ['team_leader', 'mission_analyst'], level: 'mission', kind: 'judgement',
    manual: true, open: { level: 0, panel: 'licensing' }, tabs: ['licensing', 'requirements'], decisions: ['D-1.2-SPECTRUM'],
    progress: marked('w3.lic.spectrum') }),
  // P9 (owner ruling 2026-12-14): the licensing record is written by the Team leader and Comms
  // (Propulsion for the disposal part). A role the server refuses is in `with`: it takes part, the
  // owning role writes.
  task({ id: 'w3.lic.remote', week: 3, roles: ['team_leader'], with: ['payload_lead', 'comms_engineer'], level: 'mission', kind: 'judgement',
    manual: true, open: { level: 0, panel: 'licensing' }, tabs: ['licensing', 'requirements'], decisions: ['D-1.2-RSSSA'],
    progress: marked('w3.lic.remote') }),
  task({ id: 'w3.answers', content: 'answers', week: 3, roles: 'design', level: 'system', kind: 'collaborative',
    open: { level: 2, panel: 'blocks', section: 'review' }, tabs: [], progress: f => yes(f.pendingForMe === 0) }),
  task({ id: 'w3.log', content: 'log', week: 3, roles: 'all', level: 'mission', kind: 'routine', open: { level: 0, panel: 'blocks' }, tabs: [],
    progress: f => yes(f.logbook.count > 0 && f.logbook.unsaved === 0) }),
  task({ id: 'w4.ma.ops', week: 4, roles: ['mission_analyst'], with: ['comms_engineer', 'team_leader'], level: 'system', kind: 'collaborative',
    // P7: Modes is a spacecraft tab; on the ground segment the task uses Analyses and Operations
    open: { level: 1, panel: 'analyses', section: 'ground_segment', segment: 'ground' }, tabs: ['analyses', 'ops'], sections: ['ground_segment'],
    analysis: 'ground_segment', decisions: ['D-5.1-LEOP'], uses: ['orbit', 'ground.stations'],
    needs: [{ input: 'ground.stations', from: ['mission_analyst', 'comms_engineer'] }],
    progress: f => { const a = f.analyses.ground_segment; return yes(!!a && a.status === 'ok' && a.gateOpen) } }),
  task({ id: 'w4.se.interfaces', week: 4, roles: ['systems_engineer'], with: DOMAIN_ROLE_IDS, level: 'system', kind: 'collaborative',
    open: { level: 2, panel: 'interfaces' }, tabs: ['interfaces', 'icd', 'electrical', 'data'], decisions: ['D-2.4-INTERFACES'],
    progress: f => { const s = sub(f, allDomains); return [s.filter(x => x.interfaces > 0 && x.interfacesSuggested === 0).length, Math.max(s.length, 1)] } }),
  task({ id: 'w4.tl.coverage', week: 4, roles: ['team_leader'], with: DOMAIN_ROLE_IDS, level: 'system', kind: 'collaborative',
    open: { level: 2, panel: 'blocks' }, tabs: ['blocks', 'budget', 'spacecraft'],
    progress: f => { const s = sub(f, allDomains); return [s.filter(x => x.children > 0 && x.childrenCovered === x.children).length, Math.max(s.length, 1)] } }),
  task({ id: 'w4.lic.debris', week: 4, roles: ['propulsion_engineer'], with: ['mission_analyst', 'team_leader'], level: 'mission', kind: 'judgement',
    manual: true, open: { level: 0, panel: 'licensing' }, tabs: ['licensing', 'requirements', 'analyses'], decisions: ['D-2.3-DEBRIS'],
    progress: marked('w4.lic.debris') }),
  task({ id: 'w4.lic.launch', week: 4, roles: ['team_leader'], with: ['structures_engineer', 'systems_engineer', 'mission_analyst'], level: 'mission', kind: 'collaborative',
    manual: true, open: { level: 0, panel: 'licensing' }, tabs: ['licensing', 'requirements'], progress: marked('w4.lic.launch') }),
  task({ id: 'w4.lic.export', week: 4, roles: ['team_leader'], with: ['systems_engineer', 'payload_lead', 'comms_engineer', 'propulsion_engineer'], level: 'system', kind: 'collaborative',
    manual: true, open: { level: 0, panel: 'licensing' }, tabs: ['licensing', 'requirements', 'blocks'], decisions: ['D-4.1-EXPORT'],
    progress: marked('w4.lic.export') }),
  task({ id: 'w4.lic.verify', week: 4, roles: ['team_leader', 'comms_engineer', 'payload_lead', 'propulsion_engineer'], with: ['systems_engineer'], level: 'mission', kind: 'collaborative',
    open: { level: 0, panel: 'requirements', section: 'mission' }, tabs: ['requirements', 'licensing'], decisions: ['D-4.2-METHODS'],
    progress: f => [vv(f).regulatoryComplete, Math.max(vv(f).regulatory, 1)] }),
  task({ id: 'w4.answers', content: 'answers', week: 4, roles: 'design', level: 'system', kind: 'collaborative',
    open: { level: 2, panel: 'blocks', section: 'review' }, tabs: [], progress: f => yes(f.pendingForMe === 0) }),
  task({ id: 'w4.log', content: 'log', week: 4, roles: 'all', level: 'mission', kind: 'routine', open: { level: 0, panel: 'blocks' }, tabs: [],
    progress: f => yes(f.logbook.count > 0 && f.logbook.unsaved === 0) }),
]

const WEEK5: TaskDef[] = [
  task({ id: 'w5.conflicts', week: 5, roles: 'design', level: 'system', kind: 'collaborative',
    open: { level: 2, panel: 'analyses', section: 'conflicts' }, tabs: ['analyses', 'budget', 'decide'], sections: ['conflicts', 'negotiations'],
    decisions: ['D-2.4-CONFLICT'], progress: f => yes(f.conflictsOpen === 0 && Object.values(f.analyses).some(a => a && a.status === 'ok')) }),
  task({ id: 'w5.negotiate', week: 5, roles: 'design', level: 'system', kind: 'collaborative',
    open: { level: 2, panel: 'decide', section: 'negotiations' }, tabs: ['decide', 'budget', 'modes'], sections: ['negotiations', 'changes', 'open-items'],
    decisions: ['D-2.4-TIGHTEST'], progress: f => [f.negotiations.agreed + (f.pendingForMe === 0 ? 1 : 0), f.negotiations.total + 1] }),
  task({ id: 'w5.budgets', week: 5, roles: 'design', level: 'system', kind: 'collaborative',
    open: { level: 2, panel: 'budget' }, tabs: ['budget'], decisions: ['D-2.4-MASS', 'D-2.4-POWER'],
    needs: [{ task: 'w5.conflicts', from: ['systems_engineer'] }],
    progress: f => [f.ledger.agreed, Math.max(f.ledger.lines, 1)] }),
  task({ id: 'w5.testplan', week: 5, roles: ['systems_engineer', 'team_leader', 'structures_engineer', 'thermal_engineer', 'comms_engineer'],
    with: DOMAIN_ROLE_IDS, level: 'system', kind: 'collaborative', open: { level: 4, panel: 'blocks', section: 'testplan' }, tabs: [],
    decisions: ['D-4.2-TESTS'],
    progress: f => [(vv(f).philosophy ? 1 : 0) + (vv(f).entries > 0 && vv(f).inCampaign >= vv(f).entries ? 1 : 0) + vv(f).campaignsAgreed, 2 + Math.max(vv(f).campaigns, 1)] }),
  task({ id: 'w5.vgaps', week: 5, roles: 'design', level: 'system', kind: 'collaborative', open: { level: 4, panel: 'blocks', section: 'matrix' }, tabs: [],
    decisions: ['D-4.2-WAIVERS'], needs: [{ task: 'w5.testplan', from: ['systems_engineer'] }],
    progress: f => [vv(f).requirements - vv(f).alarm, Math.max(vv(f).requirements, 1)] }),
  task({ id: 'w5.pdr', week: 5, roles: 'all', level: 'system', kind: 'collaborative', manual: true,
    open: { level: 4, panel: 'blocks', section: 'gates' }, tabs: [], decisions: ['D-GATE-PDR'],
    needs: [{ task: 'w5.budgets', from: ['systems_engineer'] }],
    progress: f => yes(f.pdrMustFail === 0 || !!f.doneMarks['w5.pdr']) }),
  task({ id: 'w5.export', week: 5, roles: 'all', level: 'system', kind: 'routine', manual: true,
    open: { level: 2, panel: 'blocks', section: 'export' }, tabs: [], needs: [{ task: 'w5.pdr', from: ['team_leader'] }],
    progress: marked('w5.export') }),
  task({ id: 'w5.log', content: 'log', week: 5, roles: 'all', level: 'mission', kind: 'routine', open: { level: 0, panel: 'blocks' }, tabs: [],
    progress: f => yes(f.logbook.count > 0 && f.logbook.unsaved === 0) }),
]

/** Tasks that close a session: after the role's own work. */
const CLOSING = ['answers', 'log']

/** Every task, in the order the course works. */
export const TASKS: TaskDef[] = [
  ...WEEK1, ...WEEK2,
  ...WEEK34_SYSTEM.filter(t => t.week === 3 && !CLOSING.includes(t.content)),
  ...DOMAIN_ROLES.flatMap(r => domainTasks(r).filter(t => t.week === 3)),
  ...WEEK34_SYSTEM.filter(t => t.week === 3 && CLOSING.includes(t.content)),
  ...DOMAIN_ROLES.flatMap(r => domainTasks(r).filter(t => t.week === 4)),
  ...WEEK34_SYSTEM.filter(t => t.week === 4),
  ...WEEK5,
]
export const TASK_BY_ID: Record<string, TaskDef> = Object.fromEntries(TASKS.map(t => [t.id, t]))

// ─── derivation ──────────────────────────────────────────────────────────────

export interface Who { roles: string[]; week: number; unlocked?: number[]; instructor?: boolean }

function isDone(def: TaskDef, f: GuideFacts): boolean {
  const [n, of] = def.progress(f)
  return (of > 0 && n >= of) || (def.manual && !!f.doneMarks[def.id])
}

/** The task list of a person: tasks of their roles, each with its state; one is current. */
export function deriveTasks(f: GuideFacts, who: Who): TaskState[] {
  const roles = splitRoles(who.instructor ? [...who.roles, 'instructor'] : who.roles)
  const open = (w: number) => w <= who.week || (who.unlocked ?? []).includes(w)
  const doneById: Record<string, boolean> = {}
  for (const t of TASKS) doneById[t.id] = isDone(t, f)
  const out: TaskState[] = []
  for (const def of TASKS) {
    if (!sees(def, roles)) continue
    const progress = def.progress(f)
    const done = doneById[def.id]
    const changed = def.uses.filter(k => f.inputs[k] === 'changed')
    const a = def.analysis ? f.analyses[def.analysis] : undefined
    const stale = !!a && a.stale && a.status === 'ok'
    const missing = def.needs.filter(n => (n.task ? !doneById[n.task] : false) || (n.input ? !(f.inputs[n.input] === 'defined' || f.inputs[n.input] === 'default_accepted') : false))
    let status: TaskStatus
    if (!open(def.week)) status = 'later'
    else if (done && (changed.length || stale)) status = 'recheck'
    else if (done) status = 'done'
    else if (missing.length) status = 'waiting'
    else status = 'ready'
    // a result that used to be there and now rests on a changed input is a recheck too
    if (status !== 'later' && !done && (changed.length || stale) && progress[0] > 0 && !missing.some(m => m.task)) status = 'recheck'
    out.push({ def, status, current: false, progress, missing: status === 'waiting' ? missing : [], changed: status === 'recheck' ? changed : [],
      stale: status === 'recheck' && stale, closedBy: f.doneMarks[def.id],
      decisionOpen: status === 'done' && def.decisions.length > 0 && !def.decisions.some(d => f.decisionsRecorded.includes(d)) })
  }
  // Current: a recheck first; then work of the week the class is on; then earlier work still
  // open; the session-closing tasks (answer proposals, download the log) last.
  const ready = out.filter(t => t.status === 'ready')
  const work = ready.filter(t => !CLOSING.includes(t.def.content))
  const cur = out.find(t => t.status === 'recheck')
    ?? work.find(t => t.def.week === who.week) ?? work[0]
    // nothing workable: show what the person is waiting for, and from whom
    ?? out.find(t => t.status === 'waiting' && t.def.week === who.week)
    ?? ready.find(t => t.def.content === 'answers' && t.def.week === who.week) ?? ready[0]
  if (cur) cur.current = true
  return out
}

/** The task a person is on: the one they picked if it is still workable, else the derived one. */
export function currentTask(list: TaskState[], pickedId?: string | null): TaskState | undefined {
  const picked = pickedId ? list.find(t => t.def.id === pickedId && t.status !== 'later') : undefined
  return picked ?? list.find(t => t.current)
}

/** Activity tabs to show for a task ('' = no filtering). */
export function focusTabs(t: TaskState | undefined): string[] {
  return t ? t.def.tabs : []
}

export function emptyFacts(): GuideFacts {
  return {
    studyExists: false, problem: false, objectives: 0, alternativeChosen: false,
    stakeholders: 0, stakeholdersWithNeeds: 0, needs: 0, needsNoMeasure: 0, needsCovered: 0, missionReqs: 0, missionReqsNoMethod: 0,
    segments: 0, segmentsDescribed: 0, nonSpaceSegments: 0, nonSpaceSegmentsDefined: 0, modes: 0, stationsSelected: 0, options: 0,
    trades: [], inputs: {}, analyses: {}, subsystems: {}, conflictsOpen: 0, negotiations: { total: 0, agreed: 0 },
    ledger: { lines: 0, agreed: 0 }, pendingForMe: 0, pdrMustFail: null, decisionsRecorded: [], logbook: { count: 0, unsaved: 0 }, doneMarks: {},
    vv: EMPTY_VV,
  }
}

/** Week summary for the outline: [done, total] of a person's tasks in a week. */
export function weekProgress(list: TaskState[], week: number): [number, number] {
  const w = list.filter(t => t.def.week === week)
  return [w.filter(t => t.status === 'done').length, w.length]
}
