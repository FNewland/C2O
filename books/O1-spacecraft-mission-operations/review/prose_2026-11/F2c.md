# F2c: French prose pass for Book 2 Ch 14–19, App B–D and three cards (29 Nov 2026)

Agent F2c, working to `design/docs/style/PROSE_REWRITE_BRIEF.md` ("French pass") and `ops_book/FR_BRIEF.md`. I applied every BEFORE/AFTER entry in the P2c logs (`14`–`19`, `21`, `22`, `cards.log.md`) to the matching French sentences. I wrote the French to carry the new English meaning; I did not translate the log word for word. Then I swept `fr/chapters/14`–`19`, `21`, `22` and `23` for French tics that had no log entry. Nothing is committed.

## Files changed

- `fr/chapters/14_leop.md`, `15_commissioning.md`, `16_routine_operations.md`, `17_handling_anomalies.md`, `18_contingency_cards.md`, `19_emergencies_eol.md`, `21_appendix_b_tm_fdir.md`, `22_appendix_c_simulator.md`. `23_appendix_d_glossary.md` has no log, and the sweep found nothing to change.
- `fr:` fields in three cards:
  - `cards/CTG-028.yaml` background: the « n'est pas … mais … » frame now reads « l'objectif de la reprise est donc de savoir … plutôt que de réparer le propulseur »;
  - `cards/CTG-012.yaml` end_state[0]: « — ou ligne laissée coupée » became « ; ou ligne laissée coupée »;
  - `cards/EOL-003.yaml` entry_state: the dash became a colon, and the value is now quoted in YAML because it contains « : ».
- No other files were edited by hand. `fr_typo.py` changed only the files above, and the build rewrote `book.fr.md`.

## Logged changes: how they were handled

Each logged change was applied (Ch 14: 24, Ch 15: 26, Ch 16: 43, Ch 17: 24, Ch 18: 9, Ch 19: 12, App B: 1, App C: 10). Points to note:
- **Ch 16 §16.1.1:** the five list items now use the « **Terme.** Texte » form, the same as the English.
- **Summary-table cells:**
  - Ch 14 « Commander ou observer »: « le sol attend les séquences automatiques et les vérifie »;
  - Ch 17 « Cascades »: « Trouver le premier événement, qui peut précéder la première alarme »;
  - Ch 18 « Déclencheurs »: « … dans les termes de l'opérateur plutôt que sous le nom que le concepteur donne à la panne ».
- **Ch 19 §19.1.2:** the paragraph « Trois caractéristiques du jeu méritent d'être relevées. » was deleted, as in the English.
- **Ch 16 §16.3.9:** the clause « pour qu'un déchargement ne puisse jamais prendre le pas sur une acquisition » stays in rule 1. It was removed from §16.4.2, as in the English.
- **Contrasts kept:** where the English kept a contrast with "rather than", the French uses « plutôt que » once, plainly.
- **Headings are unchanged.** That includes « 17.2.6 Six principes », which the English also keeps.

## Unlogged French tics removed in the sweep

- Ch 14 §14.3.1: « sur la puissance du générateur et non sur la batterie » became « plutôt que sur la batterie » (the English has "rather than").
- Ch 14 §14.3.7: « leur ordre en est le point essentiel » became « le point principal », because « essentiel » was filler.
- Ch 15 §15.5.2: « par rapport aux valeurs de référence et non par rapport aux limites » became « plutôt que par rapport aux limites ».
- App C §C.4: the situation-strip item had six dashes used as parentheses. It now reads « … (Can I see it?) pour l'arrivée de la télémesure et sa fraîcheur, … ».

Kept after review:
- Ch 17 « réchauffeurs essentiels » and « charges non essentielles » are literal (essential heaters, non-essential loads).
- The glossary entry « non mesurée à bord » is a defining contrast, as in the English.
- In Ch 16 and Ch 18, « réellement » renders "actually".
- The Ch 19 dash is inside the ISO 24113 title in the reading box.

## Measures (prose words, prose em dashes, rate per 1000)

The count excludes headings, captions, table rows, source lines, references and HTML comments.

| File | Words after | Dashes after | Rate |
|---|---|---|---|
| 14_leop.md | 5534 | 0 | 0.00 |
| 15_commissioning.md | 4621 | 0 | 0.00 |
| 16_routine_operations.md | 8191 | 0 (28 before) | 0.00 |
| 17_handling_anomalies.md | 9124 | 0 | 0.00 |
| 18_contingency_cards.md | 3420 | 0 | 0.00 |
| 19_emergencies_eol.md | 5329 | 1 (ISO title) | 0.19 |
| 21_appendix_b_tm_fdir.md | 212 | 0 | 0.00 |
| 22_appendix_c_simulator.md | 3102 | 0 (11 before) | 0.00 |
| 23_appendix_d_glossary.md | 211 | 0 | 0.00 |

After the pass, these patterns are gone from Ch 14–19, 21, 22 and 23:
- « et non » used for emphasis;
- « non pas … mais »;
- « il ne s'agit pas de … mais »;
- « La leçon »;
- « C'est pourquoi ».

Card arrow and label dashes (« Bus < 27,7 V — CTG-005 ») are unchanged, as in the English.

## Checks

- `python3 scripts/fr_typo.py`, then `--check`: 0 lines would change (rc 0).
- `python3 -m tools.i18n.mdparity <en> <fr>`: PARITY OK for all nine pairs (14–19, 21, 22, 23).
- `python3 build_ops.py --lang fr --only 14,15,16,17,18,19,21,22,23 --out review/F2c_test.pdf --report review/F2c_card_report.txt` built without error. The report shows no overflow:
  - CTG-012: quick card, 3.17 in of 3.81 in;
  - CTG-028: quick card, 2.86 in of 3.62 in;
  - EOL-003: verso p. 352, steps p. 353.

## Terminology

No new terms were needed. « plutôt que » is used for every contrast that the English kept with "rather than". « sans avertissement » renders "without notice" (Ch 17 §17.3.2). « corrigé automatiquement » renders "corrected automatically" (App C step 6).

## English problems found

None.
