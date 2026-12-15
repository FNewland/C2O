/**
 * What this person just changed in the model (WP7): the logbook's "Now" view offers to record
 * why, with the change already written. A thin observer over window.fetch; it reads the method,
 * the path and the names of the fields sent, never the response.
 */
import { useGuideView } from './api'
import { useUIStore } from '../stores/uiStore'

export interface ChangeNote { kind: string; fields: string[] }

const SKIP = /^\/api\/(logbook|guide|seats|instructor|whoami)|\/team(\/|$)|\/analyses\/|\/design\/|\/export|\/trades\/from-tool|\/options/

/** Kind of change from the request (English text is the i18n key, translated at display). */
export function classify(method: string, path: string, body: unknown): ChangeNote | null {
  if (method === 'GET' || SKIP.test(path) || !path.startsWith('/api/')) return null
  // a dry run (the interface rules' preview, polled by the Interfaces tab) is a read, not a change
  if (isDryRun(body)) return null
  const keys = body && typeof body === 'object' ? Object.keys(body as object).filter(k => !['version', 'study_id', 'id', 'seat'].includes(k)) : []
  if (/\/studies\/[^/]+\/mission$/.test(path)) {
    const b = (body ?? {}) as Record<string, unknown>
    const inner = Object.entries(b).flatMap(([k, v]) => (v && typeof v === 'object' && !Array.isArray(v) ? Object.keys(v as object).map(x => `${k}.${x}`) : [k]))
    return { kind: b.orbit ? 'The mission orbit' : 'The mission definition', fields: inner }
  }
  if (/\/trades\/[^/]+\/decision$/.test(path)) return { kind: 'A trade decision', fields: [String((body as any)?.selected ?? '')].filter(Boolean) }
  if (/\/trades(\/|$)/.test(path)) return null                      // scoring a trade is work in progress
  if (/^\/api\/elements\/[^/]+$/.test(path)) return method === 'DELETE' ? { kind: 'A block was removed', fields: [] } : { kind: 'A block', fields: keys }
  if (/^\/api\/elements\/?$/.test(path) || /\/elements$/.test(path)) return { kind: 'A new block', fields: [String((body as any)?.name ?? '')].filter(Boolean) }
  if (/^\/api\/requirements/.test(path)) return { kind: method === 'POST' ? 'A new requirement' : method === 'DELETE' ? 'A requirement was removed' : 'A requirement', fields: [String((body as any)?.code ?? '')].filter(Boolean) }
  if (/\/ground-stations/.test(path)) return { kind: 'The ground stations', fields: [] }
  if (/\/modes|\/mode-transitions/.test(path)) return { kind: 'The modes', fields: keys.slice(0, 4) }
  if (/^\/api\/interfaces|\/interfaces/.test(path)) return { kind: 'An interface', fields: keys.slice(0, 4) }
  if (/\/allocation-ledger/.test(path)) return { kind: 'A budget allocation', fields: [] }
  if (/\/negotiations/.test(path)) return { kind: 'A negotiation', fields: [] }
  return null
}

/** True when the server says the write changed nothing (a repeat of what was already so). */
export function isUnchanged(res: { headers?: { get(name: string): string | null } } | null | undefined): boolean {
  try { return res?.headers?.get('X-C2O-Unchanged') === '1' } catch { return false }
}

export function isDryRun(body: unknown): boolean {
  return !!body && typeof body === 'object' && (body as Record<string, unknown>).dry_run === true
}

// English text is the i18n key
export const CHANGE_KINDS = ['The mission orbit', 'The mission definition', 'A trade decision', 'A block was removed', 'A block', 'A new block',
  'A new requirement', 'A requirement was removed', 'A requirement', 'The ground stations', 'The modes', 'An interface', 'A budget allocation', 'A negotiation']

let installed = false
let onWrite: (() => void) | null = null

/** Called after every successful write to the study (the task list refreshes). */
export function setOnWrite(fn: (() => void) | null): void { onWrite = fn }

export function installChangeObserver(): void {
  if (installed || typeof window === 'undefined') return
  installed = true
  const prev = window.fetch.bind(window)
  window.fetch = async (input: RequestInfo | URL, init?: RequestInit): Promise<Response> => {
    const res = await prev(input, init)
    try {
      const method = (init?.method || 'GET').toUpperCase()
      // a stale repeat of what is already so answers 200 and changes nothing: the server marks it
      // (X-C2O-Unchanged, routers/_locking.py) and it is not noted as a change
      if (method !== 'GET' && res.ok && res.status !== 202 && !(input instanceof Request) && !isUnchanged(res)) {
        const url = new URL(typeof input === 'string' ? input : (input as URL).href, window.location.href)
        if (url.origin === window.location.origin && url.pathname.startsWith('/api/')) {
          let body: unknown = null
          if (typeof init?.body === 'string') { try { body = JSON.parse(init.body) } catch { body = null } }
          // only while a study is open: the wizard's own writes at creation are not the person's changes
          const note = useUIStore.getState().studyId ? classify(method, url.pathname, body) : null
          if (note) useGuideView.getState().noteChange({ at: Date.now(), what: note.kind, detail: note.fields.join(', ') })
          if (!/^\/api\/(logbook|guide)/.test(url.pathname) && !isDryRun(body)) onWrite?.()
        }
      }
    } catch { /* never in the way of the request */ }
    return res
  }
}
