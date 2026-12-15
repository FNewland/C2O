/**
 * Analysis inputs and gating (WP7, winter 2027). Pure: no imports, runs under Node's type
 * stripping (tests/test_guide_logic.py).
 *
 * An analysis states its purpose, the inputs it reads (each with the role that owns it), what
 * it writes and which decision it informs. It may run when every REQUIRED input is defined by a
 * person: someone confirmed the value as the team's, or accepted the default the tool offered
 * (kept in /api/guide/{study} `inputs`, with name, role and time). A value that changed after
 * it was confirmed has to be confirmed again. The check is made in the browser; the server
 * routes still run on defaults (hand-off item 1).
 */

export type Lang2 = { en: string; fr: string }
export type AnalysisId = 'design_loop' | 'mission_simulation' | 'ground_segment' | 'physics' | 'vv' | 'fmeca'
export type InputState = 'missing' | 'unconfirmed' | 'changed' | 'defined' | 'default_accepted'

export interface InputAck { state: 'defined' | 'default_accepted'; value?: unknown; by?: string; role?: string; at?: string | null }

export interface InputDef {
  key: string
  label: Lang2
  /** roles that own the value (seat ids of the catalogue) */
  owners: string[]
  /** where the value is entered: activity tab and, when known, the section inside it */
  where: { level: number; panel: string; section?: string; label: Lang2 }
  /** what the tool uses when the team gives nothing; shown when a default is offered */
  fallback?: Lang2
}

const L = (en: string, fr: string): Lang2 => ({ en, fr })

/** Inputs the analyses read. Values come from readInputValues(). */
export const INPUTS: Record<string, InputDef> = {
  'mission.class': {
    key: 'mission.class', label: L('Spacecraft class', 'Classe du satellite'), owners: ['team_leader', 'systems_engineer'],
    where: { level: 0, panel: 'trace', label: L('Traceability › Mission need', 'Traçabilité › Besoin de mission') },
  },
  'mission.lifetime': {
    key: 'mission.lifetime', label: L('Design life', 'Durée de vie de conception'), owners: ['customer', 'team_leader'],
    where: { level: 0, panel: 'trace', label: L('Traceability › Mission need', 'Traçabilité › Besoin de mission') },
  },
  'mission.mass_limit': {
    key: 'mission.mass_limit', label: L('Mass limit', 'Limite de masse'), owners: ['systems_engineer'],
    where: { level: 0, panel: 'trace', label: L('Traceability › Mission need', 'Traçabilité › Besoin de mission') },
  },
  orbit: {
    key: 'orbit', label: L('Operational orbit (type, altitude, inclination, local time)', 'Orbite opérationnelle (type, altitude, inclinaison, heure locale)'),
    owners: ['mission_analyst'],
    where: { level: 0, panel: 'decide', section: 'orbit-trade', label: L('Decide › Orbit trade study', 'Décider › Étude de compromis d’orbite') },
  },
  'payload.performance': {
    key: 'payload.performance', label: L('Payload performance (resolution, swath, bands, pointing)', 'Performances de la charge utile (résolution, fauchée, bandes, pointage)'),
    owners: ['payload_lead'],
    where: { level: 0, panel: 'trace', label: L('Traceability › Mission need › Payload', 'Traçabilité › Besoin de mission › Charge utile') },
  },
  'payload.resources': {
    key: 'payload.resources', label: L('Payload mass, power, data rate and duty cycle', 'Masse, puissance, débit et cycle d’utilisation de la charge utile'),
    owners: ['payload_lead'],
    where: { level: 0, panel: 'trace', label: L('Traceability › Mission need › Payload', 'Traçabilité › Besoin de mission › Charge utile') },
  },
  link: {
    key: 'link', label: L('Radio link (band, rates, transmit power)', 'Liaison radio (bande, débits, puissance d’émission)'), owners: ['comms_engineer'],
    where: { level: 2, panel: 'analyses', section: 'link_budget', label: L('Analyses › Link budget', 'Analyses › Bilan de liaison') },
    fallback: L('a band and rate typical of the spacecraft class', 'une bande et un débit typiques de la classe du satellite'),
  },
  'ground.stations': {
    key: 'ground.stations', label: L('Ground stations selected', 'Stations sol retenues'), owners: ['mission_analyst', 'comms_engineer'],
    where: { level: 1, panel: 'analyses', section: 'ground_segment', label: L('Analyses › Ground segment › Stations', 'Analyses › Segment sol › Stations') },
    fallback: L('two stations from the catalogue chosen by the tool', 'deux stations du catalogue choisies par l’outil'),
  },
  modes: {
    key: 'modes', label: L('Operating modes with power and data rate', 'Modes de fonctionnement avec puissance et débit'),
    owners: ['mission_analyst', 'power_engineer'],
    where: { level: 0, panel: 'modes', label: L('Modes › Mode machine', 'Modes › Machine de modes') },
    fallback: L('four generic modes (nominal science, downlink, eclipse, safe)', 'quatre modes génériques (science nominale, liaison descendante, éclipse, survie)'),
  },
  'budget.payload': sub('payload', L('Payload', 'Charge utile'), ['payload_lead']),
  'budget.power': sub('power', L('Power', 'Puissance'), ['power_engineer']),
  'budget.aocs': sub('aocs', L('AOCS', 'SCAO'), ['aocs_engineer']),
  'budget.ttc': sub('ttc', L('Communications', 'Communications'), ['comms_engineer']),
  'budget.obc': sub('obc', L('On-board computer', 'Ordinateur de bord'), ['comms_engineer']),
  'budget.thermal': sub('thermal', L('Thermal', 'Thermique'), ['thermal_engineer']),
  'budget.structure': sub('structure', L('Structure', 'Structure'), ['structures_engineer']),
  'budget.propulsion': sub('propulsion', L('Propulsion', 'Propulsion'), ['propulsion_engineer']),
  'requirements.thresholds': {
    key: 'requirements.thresholds', label: L('Requirements with a verification method and a threshold', 'Exigences avec méthode de vérification et seuil'),
    owners: ['systems_engineer'],
    where: { level: 0, panel: 'requirements', label: L('Requirements', 'Exigences') },
  },
  components: {
    key: 'components', label: L('Equipment chosen under the subsystems', 'Équipements choisis sous les sous-systèmes'), owners: ['systems_engineer'],
    where: { level: 3, panel: 'blocks', label: L('Blocks (subsystem level) › Equipment', 'Blocs (niveau sous-système) › Équipements') },
  },
}

function sub(domain: string, name: Lang2, owners: string[]): InputDef {
  return {
    key: `budget.${domain}`,
    label: L(`${name.en}: mass and power estimate`, `${name.fr} : estimation de masse et de puissance`),
    owners,
    where: { level: 2, panel: 'blocks', label: L('Blocks (spacecraft level): mass and power of the subsystem', 'Blocs (niveau satellite) : masse et puissance du sous-système') },
  }
}

export const BUDGET_DOMAINS = ['payload', 'power', 'aocs', 'ttc', 'obc', 'thermal', 'structure', 'propulsion'] as const

export interface AnalysisSpec {
  id: AnalysisId
  purpose: Lang2
  /** required inputs must be defined by a person before Run */
  required: string[]
  /** read when present; shown, never blocking */
  optional: string[]
  outputs: Lang2[]
  informs: Lang2
  decisions: string[]
  book: string
}

export const ANALYSES: Record<AnalysisId, AnalysisSpec> = {
  design_loop: {
    id: 'design_loop',
    purpose: L('Sizes every subsystem from the mission definition and repeats until the mass, power and data budgets agree with each other.',
      'Dimensionne chaque sous-système à partir de la définition de la mission et itère jusqu’à ce que les bilans de masse, de puissance et de données concordent.'),
    required: ['mission.class', 'mission.lifetime', 'mission.mass_limit', 'orbit', 'payload.resources'],
    optional: ['link', 'ground.stations'],
    outputs: [L('first mass, power, data and cost budgets with margins', 'premiers bilans de masse, de puissance, de données et de coût, avec marges'),
      L('about 150 sizing parameters per subsystem', 'environ 150 paramètres de dimensionnement par sous-système')],
    informs: L('how the mass and power limits are shared between subsystems', 'la répartition des limites de masse et de puissance entre sous-systèmes'),
    decisions: ['D-2.4-MASS', 'D-2.4-POWER'], book: '§8.4, §12.5',
  },
  mission_simulation: {
    id: 'mission_simulation',
    purpose: L('Flies the mode sequence over 15 orbits and follows the battery charge and the data waiting on board.',
      'Déroule la séquence de modes sur 15 orbites et suit la charge de la batterie et les données en attente à bord.'),
    required: ['orbit', 'modes', 'budget.power'],
    optional: ['payload.resources', 'ground.stations'],
    outputs: [L('lowest battery state of charge and where it occurs', 'état de charge minimal de la batterie et le moment où il survient'),
      L('energy balance per orbit', 'bilan d’énergie par orbite'), L('data backlog at the end of the day', 'données en attente à la fin de la journée')],
    informs: L('the modes and duty cycles, and the battery and array sizes', 'les modes et cycles d’utilisation, et la taille de la batterie et des panneaux'),
    decisions: ['D-5.2-MODES', 'D-2.4-POWER', 'D-3.1-BATTERY', 'D-3.1-ARRAY'], book: '§9.2, §9.3, §18.2',
  },
  ground_segment: {
    id: 'ground_segment',
    purpose: L('Counts contact time with the chosen stations and compares the data returned with the data generated.',
      'Compte le temps de contact avec les stations retenues et compare les données rapatriées aux données produites.'),
    required: ['orbit', 'ground.stations', 'payload.resources'],
    optional: ['link'],
    outputs: [L('contact minutes and passes per day, per station', 'minutes de contact et passages par jour, par station'),
      L('data returned against data generated per day', 'données rapatriées et données produites par jour'), L('lowest link margin', 'marge de liaison minimale')],
    informs: L('the station network and how the data budget closes', 'le réseau de stations et la fermeture du bilan de données'),
    decisions: ['D-5.1-GROUND', 'D-3.3-DATA'], book: '§17.2, §11.9',
  },
  physics: {
    id: 'physics',
    purpose: L('Adds up mass properties, estimates disturbance torques against the wheels, and the hot and cold temperatures of each unit.',
      'Calcule les propriétés de masse, estime les couples perturbateurs face aux roues, et les températures chaude et froide de chaque unité.'),
    required: ['orbit', ...BUDGET_DOMAINS.map(d => `budget.${d}`)],
    optional: ['payload.performance', 'components'],
    outputs: [L('total mass, centre of mass, inertia', 'masse totale, centre de masse, inertie'),
      L('disturbance torques and wheel momentum margin', 'couples perturbateurs et marge de moment cinétique des roues'),
      L('worst thermal margin per unit', 'marge thermique la plus faible par unité')],
    informs: L('the configuration, the wheels and the thermal approach', 'la configuration, les roues et l’approche thermique'),
    decisions: ['D-3.4-FORMFACTOR', 'D-3.2-WHEELS', 'D-3.1-THERMAL'], book: '§10.2, §10.3, §9.4, §12.1',
  },
  vv: {
    id: 'vv',
    purpose: L('Compares each requirement that carries a threshold with the latest analysis results.',
      'Compare chaque exigence dotée d’un seuil aux derniers résultats d’analyse.'),
    required: ['requirements.thresholds'],
    optional: [],
    outputs: [L('share of verification items closed', 'part des éléments de vérification clos'), L('items passed and failed', 'éléments réussis et échoués')],
    informs: L('the verification method of each key requirement', 'la méthode de vérification de chaque exigence clé'),
    decisions: ['D-4.2-METHODS'], book: '§5.5, §14.4',
  },
  fmeca: {
    id: 'fmeca',
    purpose: L('Lists the failure modes of each unit and finds the single points of failure on critical functions.',
      'Recense les modes de défaillance de chaque unité et repère les points de défaillance uniques sur les fonctions critiques.'),
    required: ['components'],
    optional: [],
    outputs: [L('failure modes with severity and risk priority number', 'modes de défaillance avec gravité et indice de priorité du risque'),
      L('single points of failure', 'points de défaillance uniques')],
    informs: L('which single points the team accepts and which it removes with redundancy', 'les points uniques acceptés par l’équipe et ceux supprimés par redondance'),
    decisions: ['D-4.3-SPF'], book: '§15.4',
  },
}

// ─── current values, from the API objects ────────────────────────────────────

function num(v: unknown): number | null {
  return typeof v === 'number' && Number.isFinite(v) ? Math.round(v * 1000) / 1000 : null
}
function clean<T extends Record<string, unknown>>(o: T): T | null {
  const out: Record<string, unknown> = {}
  for (const [k, v] of Object.entries(o)) if (v !== null && v !== undefined && v !== '' && !(Array.isArray(v) && v.length === 0)) out[k] = v
  return Object.keys(out).length ? (out as T) : null
}

export interface RawModel {
  study?: any
  elements?: any[]
  modes?: any[]
  stationsSelected?: string[]
  reqsWithThreshold?: number
}

/** The value of every input as the model holds it now (null = nothing there). */
export function readInputValues(raw: RawModel): Record<string, unknown> {
  const req = raw.study?.requirements ?? {}
  const o = req.orbit ?? {}
  const p0 = Array.isArray(req.payloads) ? req.payloads : []
  const link = req.link ?? {}
  const els = Array.isArray(raw.elements) ? raw.elements.filter(e => e && !e.deleted_at && e.in_scope !== false) : []
  const v: Record<string, unknown> = {
    'mission.class': req.spacecraft_class || null,
    'mission.lifetime': num(req.design_lifetime_years),
    'mission.mass_limit': num(req.target_mass_kg),
    orbit: clean({ type: o.orbit_type || null, altitude_km: num(o.altitude_km), inclination_deg: num(o.inclination_deg), ltan: o.ltan || null }),
    'payload.performance': p0.length ? clean({ n: p0.length, perf: p0.map((p: any) => clean({ name: p.name, gsd_m: num(p.gsd_m), swath_km: num(p.swath_km), bands: p.wavelengths_nm, pointing_deg: num(p.pointing_accuracy_deg) })) }) : null,
    'payload.resources': p0.length ? clean({ n: p0.length, res: p0.map((p: any) => clean({ name: p.name, mass_kg: num(p.mass_kg), power_w: num(p.power_w), rate_mbps: num(p.data_rate_mbps), duty_pct: num(p.duty_cycle_percent) })) }) : null,
    link: clean({ band: link.band || null, down_bps: num(link.downlink_rate_bps), up_bps: num(link.uplink_rate_bps), tx_w: num(link.tx_power_w) }),
    'ground.stations': raw.stationsSelected && raw.stationsSelected.length ? [...raw.stationsSelected].sort() : null,
    modes: raw.modes && raw.modes.length ? raw.modes.map((m: any) => String(m.name ?? m.id)).sort() : null,
    'requirements.thresholds': raw.reqsWithThreshold ? raw.reqsWithThreshold : null,
  }
  for (const d of BUDGET_DOMAINS) {
    const el = els.find(e => e.element_type === 'subsystem' && domainOf(e) === d)
    v[`budget.${d}`] = el ? clean({ mass_kg: num(el.mass_kg), power_w: num(el.power_avg_w) }) : null
  }
  const comps = els.filter(e => ['equipment', 'component', 'unit', 'assembly'].includes(e.element_type))
  v.components = comps.length ? comps.length : null
  return v
}

/** One name per domain (the model uses power/eps, ttc/comms/link, obc/obdh/data …). */
export function domainOf(el: { subsystem_domain?: string | null } | null | undefined): string {
  const d = String(el?.subsystem_domain ?? '').toLowerCase()
  if (['power', 'eps'].includes(d)) return 'power'
  if (['aocs', 'adcs'].includes(d)) return 'aocs'
  if (['ttc', 'comms', 'communications', 'link'].includes(d)) return 'ttc'
  if (['obc', 'obdh', 'data', 'cdh'].includes(d)) return 'obc'
  if (['structure', 'structures', 'mass'].includes(d)) return 'structure'
  return d
}

// ─── gate ────────────────────────────────────────────────────────────────────

/** Order-independent text of a value, for "did it change since it was confirmed". */
export function fingerprint(v: unknown): string {
  if (v === null || v === undefined) return ''
  if (Array.isArray(v)) return `[${v.map(fingerprint).join(',')}]`
  if (typeof v === 'object') {
    const o = v as Record<string, unknown>
    return `{${Object.keys(o).sort().map(k => `${k}:${fingerprint(o[k])}`).join(',')}}`
  }
  if (typeof v === 'number') return String(Math.round(v * 1000) / 1000)
  return String(v)
}

export function inputState(key: string, values: Record<string, unknown>, acks: Record<string, InputAck | undefined>): InputState {
  const def = INPUTS[key]
  const value = values[key]
  const ack = acks[key]
  const has = value !== null && value !== undefined && fingerprint(value) !== ''
  if (!has) {
    // nothing in the model: only an accepted, offered default counts
    return ack && ack.state === 'default_accepted' && def?.fallback ? 'default_accepted' : 'missing'
  }
  if (!ack) return 'unconfirmed'
  if (fingerprint(ack.value) !== fingerprint(value)) return 'changed'
  return ack.state
}

export interface GateLine { key: string; def: InputDef; state: InputState; required: boolean; ack?: InputAck; value: unknown; canOfferDefault: boolean }
export interface Gate {
  analysis: AnalysisId; lines: GateLine[]; canRun: boolean; blocking: GateLine[]; changed: GateLine[]
  /** every blocking input was confirmed once and has changed since: the last result is stale, not withheld */
  changedOnly: boolean
}

/** May the analysis run, and what does each input still need? */
export function analysisGate(id: AnalysisId, values: Record<string, unknown>, acks: Record<string, InputAck | undefined>): Gate {
  const spec = ANALYSES[id]
  const line = (key: string, required: boolean): GateLine => {
    const def = INPUTS[key]
    const state = inputState(key, values, acks)
    const has = fingerprint(values[key]) !== ''
    return { key, def, state, required, ack: acks[key], value: values[key] ?? null,
      // a default can be offered for a value that is there but unconfirmed, or for a missing one the tool can supply
      canOfferDefault: (state === 'unconfirmed' || state === 'changed') ? has : state === 'missing' ? !!def.fallback : false }
  }
  const lines = [...spec.required.map(k => line(k, true)), ...spec.optional.map(k => line(k, false))]
  const ok = (s: InputState) => s === 'defined' || s === 'default_accepted'
  const blocking = lines.filter(l => l.required && !ok(l.state))
  return { analysis: id, lines, canRun: blocking.length === 0, blocking, changed: lines.filter(l => l.state === 'changed'),
    changedOnly: blocking.length > 0 && blocking.every(l => l.state === 'changed') }
}

/**
 * Results of a run are shown when the gate is open now (no numbers from undefined inputs), and
 * also when the only thing in the way is an input that was confirmed and has changed since: the
 * last result then stays on screen marked stale, as it does for an analysis whose inputs changed
 * without a confirmation step (UI audit L3, owner ruling 2026-12-14: one behaviour). Running
 * again still waits for the changed input to be confirmed.
 */
export function showResults(gate: Gate): boolean {
  return gate.canRun || gate.changedOnly
}

/** Short text of a value for the card ("SSO, 590 km, 97.75°"). */
export function valueText(key: string, value: unknown): string {
  if (value === null || value === undefined) return ''
  const v: any = value
  if (key === 'orbit') return [String(v.type ?? '').toUpperCase(), v.altitude_km != null ? `${v.altitude_km} km` : '', v.inclination_deg != null ? `${v.inclination_deg}°` : '', v.ltan ? `LTAN ${v.ltan}` : ''].filter(Boolean).join(', ')
  if (key === 'mission.lifetime') return `${v} yr`
  if (key === 'mission.mass_limit') return `${v} kg`
  if (key.startsWith('budget.')) return [v.mass_kg != null ? `${v.mass_kg} kg` : '', v.power_w != null ? `${v.power_w} W` : ''].filter(Boolean).join(', ')
  if (key === 'payload.resources') return (v.res ?? []).map((p: any) => [p?.name, p?.mass_kg != null ? `${p.mass_kg} kg` : '', p?.power_w != null ? `${p.power_w} W` : '', p?.rate_mbps != null ? `${p.rate_mbps} Mbit/s` : '', p?.duty_pct != null ? `${p.duty_pct} %` : ''].filter(Boolean).join(' ')).join('; ')
  if (key === 'payload.performance') return (v.perf ?? []).map((p: any) => [p?.name, p?.gsd_m != null ? `GSD ${p.gsd_m} m` : '', p?.swath_km != null ? `${p.swath_km} km` : '', p?.pointing_deg != null ? `${p.pointing_deg}°` : ''].filter(Boolean).join(' ')).join('; ')
  if (key === 'link') return [v.band, v.down_bps != null ? `${v.down_bps} bit/s` : '', v.tx_w != null ? `${v.tx_w} W` : ''].filter(Boolean).join(', ')
  if (Array.isArray(v)) return v.join(', ')
  return String(v)
}
