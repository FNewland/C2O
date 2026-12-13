/**
 * Create-mission choices (WP6): types, the server catalogue hook and the pure helpers used by
 * CreateMissionChoices.tsx and the proposal form (GET /api/mission-choices).
 */
import { useEffect, useState } from 'react'

type L2 = { en: string; fr: string }
type L2List = { en: string[]; fr: string[] }
export interface ChoiceOption { value: string; label: L2; note?: L2; orbit?: Record<string, unknown>; orbits?: string[]; vehicle?: string }
export interface MissionChoice {
  key: 'spacecraft_class' | 'orbit_type' | 'launch_option'
  label: L2; question: L2; explain: L2; affects: L2List; change_later: L2
  book: { volume: string; section: string; title: L2; url: L2; cite: L2 }[]
  videos: { id: string; title: L2; url: L2 }[]
  default: string; options: ChoiceOption[]
}
export interface ChoicesDoc { choices: MissionChoice[]; later: { key: string; label: L2; where: L2 }[] }

export type ChoiceValues = Record<MissionChoice['key'], string>
export type ChoiceReasons = Partial<Record<MissionChoice['key'], string>>

export function useMissionChoices(): ChoicesDoc | null {
  const [doc, setDoc] = useState<ChoicesDoc | null>(null)
  useEffect(() => {
    let live = true
    fetch('/api/mission-choices').then(r => (r.ok ? r.json() : null)).then(d => { if (live) setDoc(d) }).catch(() => { /* offline */ })
    return () => { live = false }
  }, [])
  return doc
}

export function defaultChoices(doc: ChoicesDoc | null): ChoiceValues {
  const out = { spacecraft_class: 'nano', orbit_type: 'sso', launch_option: 'rideshare_sso' } as ChoiceValues
  for (const c of doc?.choices ?? []) out[c.key] = c.default
  return out
}

/** The `requirements` fields for POST /api/studies/ from the three choices. */
export function choicesToRequirements(doc: ChoicesDoc | null, v: ChoiceValues): Record<string, unknown> {
  const orbitOpt = doc?.choices.find(c => c.key === 'orbit_type')?.options.find(o => o.value === v.orbit_type)
  const orbit: Record<string, unknown> = { orbit_type: v.orbit_type, ...(orbitOpt?.orbit ?? {}) }
  if (v.orbit_type === 'sso' && typeof orbit.altitude_km === 'number') {
    // the server recomputes the sun-synchronous inclination; send a close value
    orbit.inclination_deg = 97.4
  }
  return { spacecraft_class: v.spacecraft_class, launch_option: v.launch_option, orbit }
}

/** Launch options that do not usually reach the chosen orbit type (a plain warning). */
export function launchMismatch(doc: ChoicesDoc | null, v: ChoiceValues): boolean {
  const o = doc?.choices.find(c => c.key === 'launch_option')?.options.find(x => x.value === v.launch_option)
  return !!o?.orbits?.length && !o.orbits.includes(v.orbit_type)
}

