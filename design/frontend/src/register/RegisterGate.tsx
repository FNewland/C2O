/**
 * After a study's first saved baseline, a change of a registered value made in the mission
 * definition editor, the orbit trade or the link budget is refused by the server (409,
 * `register_request_required`; services/parameter_register.py `direct_edit_block`). This dialog
 * shows what the edit would have changed and raises the register request(s) in its place.
 *
 *   const gate = registerGateOf(detail); if (gate) { openRegisterGate(studyId, gate); return }
 *
 * <RegisterGateHost /> is mounted once in App.
 */
import { useState, useSyncExternalStore } from 'react'
import { useTranslation } from 'react-i18next'
import { useQueryClient } from '@tanstack/react-query'
import { Dialog } from '../components/ui/Dialog'
import { pick, post, useSeatStore, type Lang2 } from '../seats/api'

export interface RegisterGate {
  code: 'register_request_required'
  baseline: { gate: string; baseline_id?: string; at?: string }
  parameters: { key: string; name: Lang2; unit: string; from: number | string | null; to: number | string | null }[]
  message: Lang2
}

export function registerGateOf(detail: unknown): RegisterGate | null {
  const d = detail as RegisterGate | null
  return d && typeof d === 'object' && d.code === 'register_request_required' && Array.isArray(d.parameters) ? d : null
}

let current: { studyId: string; gate: RegisterGate } | null = null
const listeners = new Set<() => void>()
const emit = () => listeners.forEach(l => l())
export function openRegisterGate(studyId: string, gate: RegisterGate) { current = { studyId, gate }; emit() }
const close = () => { current = null; emit() }

const show = (v: number | string | null, unit: string) => (v == null || v === '' ? '?' : `${v}${unit ? ` ${unit}` : ''}`)

export function RegisterGateHost() {
  const state = useSyncExternalStore(cb => { listeners.add(cb); return () => listeners.delete(cb) }, () => current)
  if (!state) return null
  return <GateDialog key={state.gate.parameters.map(p => p.key).join(',')} studyId={state.studyId} gate={state.gate} />
}

function GateDialog({ studyId, gate }: { studyId: string; gate: RegisterGate }) {
  const { t } = useTranslation()
  const qc = useQueryClient()
  const setRegister = useSeatStore(s => s.setRegister)
  const [reason, setReason] = useState('')
  const [chosen, setChosen] = useState<Record<string, boolean>>(() => Object.fromEntries(gate.parameters.map(p => [p.key, true])))
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [raised, setRaised] = useState<string[] | null>(null)
  const picked = gate.parameters.filter(p => chosen[p.key])

  const raise = async () => {
    setBusy(true); setError(null)
    const done: string[] = []
    try {
      for (const p of picked) {
        await post(`/api/studies/${encodeURIComponent(studyId)}/team/register/requests`, { key: p.key, value: p.to, reason: reason.trim() })
        done.push(pick(p.name))
      }
      setRaised(done)
      for (const k of ['register', 'register-requests', 'team']) qc.invalidateQueries({ queryKey: [k] })
    } catch (e) {
      setError(`${done.length ? t('Raised: {{names}}.', { names: done.join(', ') }) + ' ' : ''}${(e as Error).message}`)
    } finally { setBusy(false) }
  }

  return (
    <Dialog open title={t('This change needs a register request')} onClose={close} width={620}
      actions={raised ? (
        <>
          <button type="button" className="c2o-btn" onClick={close}>{t('Close')}</button>
          <button type="button" className="c2o-btn c2o-btn--primary" onClick={() => { close(); setRegister(true) }}>{t('Open the parameter register')}</button>
        </>
      ) : (
        <>
          <button type="button" className="c2o-btn" onClick={close}>{t('Cancel')}</button>
          <button type="button" className="c2o-btn c2o-btn--primary" disabled={busy || !reason.trim() || picked.length === 0} onClick={raise} data-testid="register-gate-raise">
            {picked.length > 1 ? t('Raise {{count}} requests', { count: picked.length }) : t('Raise the request')}
          </button>
        </>
      )}>
      <p>{pick(gate.message)}</p>
      {raised ? (
        <p role="status">{t('Request raised for: {{names}}. The owning seat agrees and Systems decides; the value changes when the request is approved.', { names: raised.join(', ') })}</p>
      ) : (
        <>
          <table className="c2o-table" data-testid="register-gate-table">
            <thead><tr><th scope="col">{t('Request')}</th><th scope="col">{t('Parameter')}</th><th scope="col">{t('Now')}</th><th scope="col">{t('Asked')}</th></tr></thead>
            <tbody>
              {gate.parameters.map(p => (
                <tr key={p.key}>
                  <td><input type="checkbox" checked={!!chosen[p.key]} onChange={e => setChosen({ ...chosen, [p.key]: e.target.checked })}
                    aria-label={t('Raise a request for {{name}}', { name: pick(p.name) })} /></td>
                  <th scope="row">{pick(p.name)}</th>
                  <td className="mono">{show(p.from, p.unit)}</td>
                  <td className="mono">{show(p.to, p.unit)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {gate.parameters.length > 1 && <p className="c-2 t-12">{t('A value that follows another (the Sun-synchronous inclination follows the altitude) changes with it when the first request is approved: untick it to raise one request only.')}</p>}
          <label className="c2o-wfield">
            <span className="c2o-wfield__label">{t('Reason (the team reads it before deciding)')}</span>
            <textarea className="c2o-input" rows={3} value={reason} onChange={e => setReason(e.target.value)} data-testid="register-gate-reason" />
          </label>
          {error && <p className="c-danger" role="alert">{error}</p>}
        </>
      )}
    </Dialog>
  )
}
