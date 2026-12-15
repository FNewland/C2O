/**
 * Where a spacecraft resource (mass, power, volume) has a meaning in the product tree.
 * Mirrors services/budget_levels.py on the server: the space segment and the levels below it.
 * The mission level and the ground, launch, user and operations segments hold none.
 */
type El = { id: string; parent_id?: string | null; element_type?: string; segment?: string | null; name?: string; deleted_at?: string | null; spacecraft_resources?: boolean }

/** The element's segment, inherited from the nearest ancestor that sets a non-space one. */
export function effectiveSegment(el: El, all: El[]): string {
  const byId = new Map(all.map(e => [e.id, e]))
  let cur: El | undefined = el
  for (let i = 0; cur && i < 50; i++) {
    if (cur.segment && cur.segment !== 'space') return cur.segment
    if (cur.element_type === 'segment' && (cur.name || '').toLowerCase().startsWith('ground')) return 'ground'
    cur = cur.parent_id ? byId.get(cur.parent_id) : undefined
  }
  return el.segment || 'space'
}

/** A mission root, or a parentless element that holds segments (older studies). */
export function isMissionLevel(el: El, all: El[]): boolean {
  if (el.element_type === 'mission') return true
  if (el.parent_id) return false
  return all.some(c => c.parent_id === el.id && c.element_type === 'segment' && !c.deleted_at)
}

/**
 * True where mass, power and volume are spacecraft resources: not at mission level, space segment only.
 * The server says so on every element of GET /studies/{id}/elements (`spacecraft_resources`,
 * services/budget_levels.py); that answer is used when present. The rule below is the fallback for a
 * server that does not send the field yet.
 */
export function carriesSpacecraftResources(el: El, all: El[]): boolean {
  if (typeof el.spacecraft_resources === 'boolean') return el.spacecraft_resources
  return !isMissionLevel(el, all) && effectiveSegment(el, all) === 'space'
}
