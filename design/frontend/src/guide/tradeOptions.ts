/**
 * One option list for a trade and its decision (WP7, winter 2027). Pure: no imports.
 *
 * Before: the orbit tool built the decision record's options from the first five candidates and
 * the trade's options from the first eight, in two places, and the team could not choose which
 * to carry (docs/plan_2027-01/SPACECDF_WALKTHROUGH.md §4.1). Now the team ticks the candidates it
 * wants to compare; that one selection, lettered A, B, C … in table order, feeds "Compare these
 * in a trade" and "Record". Once a trade exists, the decision record takes the trade's options.
 */

export const MIN_OPTIONS = 2
/** the server keeps at most 12 options in a trade (services/trades.py MAX_OPTIONS) */
export const MAX_OPTIONS = 12

export interface CandidateRow {
  /** stable key of the row in this result: k0, k1 … */
  key: string
  label: string
  /** the candidate as the tool returned it */
  cand: any
  score: number
  /** key of an earlier row that is the same orbit (the "current orbit" row often is) */
  duplicateOf: string | null
  metrics: Record<string, number | string | null>
  summary: string
}
export interface ChosenOption extends CandidateRow { id: string }

// English text is the i18n key
export const METRIC = {
  gsd: 'GSD (m)', revisit: 'Revisit (days)', lifetime: 'Natural lifetime (yr)', eclipse: 'Eclipse (% of orbit)',
  contact: 'Contact (min/day)', cost: 'Annual cost (kEUR)',
}

function r1(v: unknown): number | null {
  return typeof v === 'number' && Number.isFinite(v) ? Math.round(v * 10) / 10 : null
}

export function orbitLabel(c: any): string {
  const name = String(c?.name || `${String(c?.orbit_type || '').toUpperCase()} ${c?.altitude_km} km`)
  // names such as "Polar non-SSO (500 km, 90°)" already carry the inclination
  return name.includes('°') || c?.inclination_deg == null ? name : `${name}, ${Number(c.inclination_deg).toFixed(1)}°`
}

function sameOrbit(a: any, b: any): boolean {
  return r1(a?.altitude_km) === r1(b?.altitude_km) && r1(a?.inclination_deg) === r1(b?.inclination_deg)
    && String(a?.ltan ?? '') === String(b?.ltan ?? '') && r1(a?.eccentricity ?? 0) === r1(b?.eccentricity ?? 0)
}

/** The orbit tool's candidates as rows: label, metrics (English keys; translate at display), duplicates marked. */
export function orbitRows(candidates: any[]): CandidateRow[] {
  const rows: CandidateRow[] = []
  ;(candidates || []).forEach((c, i) => {
    const earlier = rows.find(r => sameOrbit(r.cand, c))
    rows.push({
      key: `k${i}`, label: orbitLabel(c), cand: c, score: Number(c?.total_score || c?.weighted_score || c?.score || 0),
      duplicateOf: earlier ? earlier.key : null, summary: '',
      metrics: {
        [METRIC.gsd]: r1(c?.achievable_gsd_m), [METRIC.revisit]: r1(c?.revisit_days),
        [METRIC.lifetime]: r1(c?.natural_lifetime_years),
        [METRIC.eclipse]: c?.eclipse_fraction != null ? Math.round(Number(c.eclipse_fraction) * 100) : null,
      },
    })
  })
  return rows
}

/** The ground tool's alternatives as rows. */
export function groundRows(alternatives: any[]): CandidateRow[] {
  return (alternatives || []).map((a, i) => ({
    key: `k${i}`, label: String(a?.name ?? `#${i + 1}`), cand: a, score: Number(a?.score || 0), duplicateOf: null,
    summary: String(a?.stations?.join(', ') || a?.description || '').slice(0, 200),
    metrics: {
      [METRIC.contact]: a?.contact_minutes_per_day != null ? Math.round(a.contact_minutes_per_day) : null,
      [METRIC.cost]: a?.annual_cost_keur ?? null,
    },
  }))
}

/** Nothing is ticked for the team: choosing what to compare is part of the trade. */
export function defaultSelection(_rows: CandidateRow[]): string[] {
  return []
}

export function selectionProblem(rows: CandidateRow[], keys: string[]): 'few' | 'many' | null {
  const n = rows.filter(r => keys.includes(r.key)).length
  return n < MIN_OPTIONS ? 'few' : n > Math.min(MAX_OPTIONS, 8) ? 'many' : null
}

/** The chosen rows in table order, lettered A, B, C … */
export function chosenOptions(rows: CandidateRow[], keys: string[]): ChosenOption[] {
  return rows.filter(r => keys.includes(r.key)).map((r, i) => ({ ...r, id: String.fromCharCode(65 + i) }))
}

/** Body of POST /studies/{id}/trades/from-tool `options`. */
export function tradePayload(chosen: ChosenOption[], tr: (s: string) => string = s => s): Array<{ id: string; label: string; metrics: Record<string, number | string> }> {
  return chosen.map(o => ({
    id: o.id, label: o.label,
    metrics: Object.fromEntries(Object.entries(o.metrics).filter(([, v]) => v !== null && v !== undefined).map(([k, v]) => [tr(k), v as number | string])),
  }))
}

/** Options of the logbook decision record: the same list, the picked one marked. */
export function decisionOptions(chosen: ChosenOption[], pickedKey: string | null, tr: (s: string) => string = s => s):
  Array<{ name: string; summary?: string; values: Record<string, number | string>; score: number; chosen?: boolean }> {
  return chosen.map(o => ({
    name: `${o.id} · ${o.label}`,
    ...(o.summary ? { summary: o.summary } : {}),
    values: Object.fromEntries(Object.entries(o.metrics).filter(([, v]) => v !== null && v !== undefined).map(([k, v]) => [tr(k), v as number | string])),
    score: o.score,
    ...(o.key === pickedKey ? { chosen: true } : {}),
  }))
}

/** When a trade exists, its options are the decision's options. */
export function decisionOptionsFromTrade(state: any): Array<{ name: string; values: Record<string, number | string>; score: number; chosen?: boolean }> {
  const ids: string[] = Array.isArray(state?.options) ? state.options : []
  const labels: Record<string, string> = state?.option_labels || {}
  const sel = state?.decision?.selected
  return ids.map(id => ({
    name: labels[id] && labels[id] !== id ? `${id} · ${labels[id]}` : String(id), values: {}, score: 0,
    ...(sel === id ? { chosen: true } : {}),
  }))
}

/** The trade made from a tool, if any (the note the server writes names the tool). */
export function tradeFromTool(items: Array<{ id: string; state: any }>, tool: string): { id: string; state: any } | undefined {
  return [...(items || [])].reverse().find(it => String(it?.state?.note || '').includes(`from the ${tool} tool`))
}
