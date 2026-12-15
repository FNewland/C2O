/**
 * apiError — the words a student sees when the server refuses a request (UI audit, Dec 2026).
 *
 * The panels used to show the server's `detail` as JSON (`{"error":"version_conflict",
 * "your_version":1,...}`). This turns any refusal into one sentence: a version conflict says the
 * row changed a moment ago, a seat refusal says why in the UI language (the caller passes
 * `seatText`), a validation error lists the fields, a plain `detail` string is shown as it is.
 *
 * Pure (no imports): `t` and `seatText` are passed in, so this runs under plain Node in tests.
 */

export type Translate = (key: string, opts?: Record<string, unknown>) => string

/** Codes that mean "your copy was older than the server's". */
export const CONFLICT_CODES = new Set(['version_conflict', 'stale'])

// English text is the i18n key
export const CONFLICT_TEXT = 'This was changed a moment ago, by you or by someone else. The list is now up to date: check it and try again.'

/** The server could not write to its database (503 `database_write_failed`, db/errors.py). */
export const WRITE_FAILED_CODE = 'database_write_failed'
// English text is the i18n key
export const WRITE_FAILED_TEXT = 'Your change was not saved: the server could not write to its database. Nothing was changed. Wait a moment and try again; if it happens again, tell your instructor.'

/** `{en, fr}` from the server, in the UI language (`t('__ui_lang__')` is "fr" in the French catalogue). */
function pickMessage(m: unknown, t: Translate): string | null {
  if (typeof m === 'string') return m.trim() ? m : null
  if (m && typeof m === 'object' && !Array.isArray(m)) {
    const o = m as Record<string, unknown>
    const lang = t('__ui_lang__') === 'fr' ? 'fr' : 'en'
    const v = o[lang] ?? o.en
    return typeof v === 'string' && v.trim() ? v : null
  }
  return null
}

/** The error code of a FastAPI body (`detail.error` or `detail.code`), if any. */
export function errorCode(body: unknown): string | undefined {
  const d = detailOf(body)
  if (d && typeof d === 'object' && !Array.isArray(d)) {
    const o = d as Record<string, unknown>
    const c = o.error ?? o.code
    return typeof c === 'string' ? c : undefined
  }
  return undefined
}

function detailOf(body: unknown): unknown {
  if (body && typeof body === 'object' && !Array.isArray(body) && 'detail' in (body as Record<string, unknown>)) {
    return (body as Record<string, unknown>).detail
  }
  return body
}

/** One sentence for a refused request. Never JSON. */
export function apiErrorText(status: number, body: unknown, t: Translate,
  seatText?: (detail: Record<string, unknown>) => string | null): string {
  const d = detailOf(body)
  const code = errorCode(body)
  if (code && CONFLICT_CODES.has(code)) return t(CONFLICT_TEXT)
  if (code === WRITE_FAILED_CODE) return t(WRITE_FAILED_TEXT)
  if (d && typeof d === 'object' && !Array.isArray(d) && seatText) {
    const s = seatText(d as Record<string, unknown>)
    if (s) return s
  }
  if (typeof d === 'string' && d.trim()) return d
  if (Array.isArray(d)) {
    // FastAPI validation: [{loc: [...], msg: '...'}]
    const parts = d.map(x => {
      if (!x || typeof x !== 'object') return String(x)
      const o = x as Record<string, unknown>
      const loc = Array.isArray(o.loc) ? o.loc.filter(p => p !== 'body').join('.') : ''
      return loc ? `${loc}: ${String(o.msg ?? '')}` : String(o.msg ?? '')
    }).filter(Boolean)
    if (parts.length) return t('Check the values: {{list}}', { list: parts.join('; ') })
  }
  if (d && typeof d === 'object' && !Array.isArray(d)) {
    const m = pickMessage((d as Record<string, unknown>).message, t)
    if (m) return m
  }
  return t('Request failed ({{status}})', { status })
}
