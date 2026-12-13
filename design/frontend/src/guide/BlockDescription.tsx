/**
 * What a block does, in a sentence (WP7): shown under the block's name in the Blocks tab and
 * edited in place. Week 2 asks for it on the mission and each segment; the task list reads it.
 */
import { useEffect, useRef, useState } from 'react'
import { useTranslation } from 'react-i18next'

export function BlockDescription({ value, name, onCommit, readOnly }: { value: string; name: string; onCommit: (v: string) => void; readOnly?: boolean }) {
  const { t } = useTranslation()
  const [editing, setEditing] = useState(false)
  const [draft, setDraft] = useState(value)
  const ref = useRef<HTMLTextAreaElement>(null)
  useEffect(() => { if (editing) ref.current?.focus() }, [editing])
  if (!editing) {
    if (readOnly && !value) return null
    return (
      <button type="button" className={value ? 'c2o-blockdesc' : 'c2o-blockdesc c2o-blockdesc--empty'} disabled={readOnly}
        aria-label={value ? t('What {{name}} does: {{value}}. Click to edit', { name, value }) : `${t('Say what it does')}: ${name}`}
        onClick={() => { setDraft(value); setEditing(true) }} data-testid="block-desc">
        {value || t('Say what it does')}
      </button>
    )
  }
  const commit = () => { setEditing(false); if (draft.trim() !== value.trim()) onCommit(draft.trim()) }
  return (
    <textarea ref={ref} className="c2o-textarea c2o-blockdesc__input" rows={2} maxLength={600} value={draft}
      aria-label={t('What {{name}} does', { name })}
      onChange={e => setDraft(e.target.value)} onBlur={commit}
      onKeyDown={e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); commit() } else if (e.key === 'Escape') setEditing(false) }} />
  )
}
