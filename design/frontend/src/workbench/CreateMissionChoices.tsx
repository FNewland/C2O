/**
 * The three choices of the "Create mission & start design" page (WP6, winter 2027): spacecraft
 * type, orbit type and launch option. Everything else (altitude and inclination, payload, link,
 * lifetime, mass, disposal) is chosen later in the flow, where the analyses that need it are.
 *
 * Options and supporting material come from the server (GET /api/mission-choices,
 * configs/mission_choices.yaml): a short explanation, what the choice affects later, the textbook
 * section, the video, and where it can be changed again. The values are stored on the study
 * (study.requirements) and every later change is logged as a decision with the person and role.
 */
import { useTranslation } from 'react-i18next'

import { launchMismatch, type ChoiceReasons, type ChoiceValues, type ChoicesDoc } from './missionChoices'

export function CreateMissionChoices({ doc, value, onChange, reasons, onReason }: {
  doc: ChoicesDoc | null; value: ChoiceValues; onChange: (v: ChoiceValues) => void
  reasons: ChoiceReasons; onReason: (r: ChoiceReasons) => void
}) {
  const { t, i18n } = useTranslation()
  const lang: 'en' | 'fr' = i18n.language.startsWith('fr') ? 'fr' : 'en'
  if (!doc) return <p className="t-12 c-2" role="status">{t('Loading the choices…')}</p>
  return (
    <div className="stack gap-3" data-testid="create-mission-choices">
      {doc.choices.map(c => (
        <fieldset key={c.key} className="c2o-wfield c2o-choiceblock" data-choice={c.key}>
          <legend className="c2o-wfield__label">{c.label[lang]}</legend>
          <p className="t-13 m-0">{c.question[lang]}</p>
          <div className="c2o-choiceblock__opts" role="radiogroup" aria-label={c.label[lang]}>
            {c.options.map(o => (
              <label key={o.value} className="c2o-choice-card c2o-choiceblock__opt">
                <input type="radio" name={`choice-${c.key}`} value={o.value} checked={value[c.key] === o.value}
                  onChange={() => onChange({ ...value, [c.key]: o.value })} />
                <span className="w-600">{o.label[lang]}</span>
                {o.note?.[lang] && <span className="t-12 c-2">{o.note[lang]}</span>}
              </label>
            ))}
          </div>
          <details className="c2o-choiceblock__help">
            <summary>{t('What this choice means and what it affects')}</summary>
            <p className="t-13">{c.explain[lang]}</p>
            <p className="t-12 w-600 m-0">{t('What it affects later')}</p>
            <ul className="t-12 m-0">{c.affects[lang].map(a => <li key={a}>{a}</li>)}</ul>
            <p className="t-12"><span className="w-600">{t('You can change it later')}</span>{' '}{c.change_later[lang]}</p>
            <ul className="list-reset t-12 stack gap-1">
              {c.book.map(b => (
                <li key={b.section}>
                  <a href={b.url[lang]} target="_blank" rel="noopener noreferrer">{b.cite[lang]} ({b.title[lang]})</a>
                </li>
              ))}
              {c.videos.map(vd => (
                <li key={vd.id}>
                  <a href={vd.url[lang]} target="_blank" rel="noopener noreferrer">{t('Video')} {vd.id} ({vd.title[lang]})</a>
                </li>
              ))}
            </ul>
          </details>
          <label className="c2o-wfield mt-1">
            <span className="c2o-wfield__label t-12">{t('Why this choice (goes into your decision log)')}</span>
            <textarea className="c2o-textarea" rows={2} value={reasons[c.key] ?? ''}
              onChange={e => onReason({ ...reasons, [c.key]: e.target.value })} />
          </label>
        </fieldset>
      ))}
      {launchMismatch(doc, value) && (
        <p className="t-12 c-caution m-0" role="status">{t('This launch option does not usually reach that orbit type. You can keep it and settle it in the mission-level trades.')}</p>
      )}
      <div className="t-12 c-2">
        <p className="w-600 m-0">{t('Chosen later in the design')}</p>
        <ul className="m-0">{doc.later.map(l => <li key={l.key}>{l.label[lang]} ({l.where[lang]})</li>)}</ul>
      </div>
    </div>
  )
}
