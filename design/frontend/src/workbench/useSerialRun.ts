/**
 * useSerialRun — one change at a time for a panel whose rows carry versions (UI audit, Dec 2026;
 * the pattern of commit 4ce26f5 in InterfacesPanel, shared by the Electrical, Data and CDR tabs).
 *
 * A change runs only when no other change of the panel is in flight; the panel stays busy until
 * its lists are fetched again, so the next click sends the new version. A refusal is shown in one
 * sentence: a version conflict says the row changed a moment ago; a refusal the seat-aware fetch
 * already showed (toast or review dialog) is not repeated.
 */
import { useRef, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { alreadyShown, type ApiError } from '../seats/api'
import { CONFLICT_CODES, CONFLICT_TEXT } from './apiError'

export function useSerialRun(invalidate: () => Promise<unknown> | void) {
  const { t } = useTranslation()
  const running = useRef(false)
  const [busy, setBusy] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const run = async (key: string, fn: () => Promise<unknown>) => {
    if (running.current) return
    running.current = true
    setBusy(key); setError(null)
    try { await fn() } catch (e) {
      const code = (e as ApiError).code
      if (code && CONFLICT_CODES.has(code)) setError(t(CONFLICT_TEXT))
      else if (!alreadyShown(e)) setError(t('The server refused the change: {{message}}', { message: String((e as Error).message || e) }))
    } finally {
      try { await invalidate() } catch { /* the poll catches up */ }
      running.current = false
      setBusy(null)
    }
  }
  return { busy, error, setError, run }
}
