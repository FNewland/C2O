# French prose pass F1c: Book 1, Chapters 13–19 and 21–24

Agent F1c, 29 Nov 2026, following `design/docs/style/PROSE_REWRITE_BRIEF.md` ("French pass"). Files edited: `design/docs/oer/fr/chapters/13_equipment_and_bom.md` to `19_operations_rehearsal.md` and `21_position_reference.md` to `24_back_matter.md`. No other file was touched. No build was run and nothing was committed.

## Method

- Each `<chapter>.log.md` entry from P1c was applied to the matching French sentence. The French was rewritten to carry the new English meaning, and the log was not translated word for word.
- The lead's content fix that is not in the logs is mirrored. Ch 18 §18.6 now reads « la réinitialisation par chien de garde et le nettoyage EDAC sont les mesures de réduction consignées pour le risque R-03 » (it said « les deux dernières »).
- The same paragraphs were then swept for French tics that have no log entry. Fixes outside the logs:
  - Ch 13 §13.2.2: « C'est pourquoi un TRL ≥ 6 » became « Un TRL ≥ 6 … est donc ».
  - Ch 14 §14.1.2: « C'est pourquoi l'analyse des parties prenantes » (mirrors the log).
  - Ch 15 §15.4.1: « l'un des résultats essentiels » became « l'un des principaux résultats ».
  - Ch 16 §16.4.1: « C'est pourquoi le NASA CEH » became « Pour cette raison ». In §16.6, « L'indépendance est essentielle » follows the log.
  - Ch 17 §17.3.2: « C'est l'identifiant de canal virtuel qui permet » became « L'identifiant de canal virtuel permet ». In §17.3, « n'est pas obligatoire, mais c'est grâce à eux » follows the log.
  - Ch 18 §18.1.2: « L'enseignement est que » was removed. In §18.5.4, « *Enseignement :* » became plain prose (it is the French "*Lesson:*"). In §18.3.2, « c'est pourquoi » follows the log.
  - Ch 19 §19.3: « et c'est pourquoi ». In §19.6.1, « Il ne s'agit pas d'entraîner … mais de vérifier » follows the log.
  - Ch 23 §A.2: « c'est la raison pour laquelle » became « il permet à … de converger ». In §A.3, « n'est pas qu'une réunion » follows the log.
- Bold list labels: « **X** — » became « **X** : », or « **X**. » where the English uses a full stop (Ch 15 §15.1.1). This covers the about 95 labels in Ch 21 and the numbered lists in Ch 13, 15, 18 and 24.
- *Lesson* lines and **Think about it.** blocks became plain prose:
  - « *Leçon :* » in Ch 13 (twice) and Ch 15;
  - « *Enseignement :* » in Ch 18;
  - « **Matière à réflexion.** » in Ch 13 and Ch 15.
- The vendor disclaimer now reads « …sont des exemples représentatifs, et les citer ne vaut pas recommandation » (Ch 13, 15, 16, 17, 18). Ch 24 uses « …exemples représentatifs ; les citer ne vaut pas recommandation, et leurs marques… ».
- Ch 24 AI acknowledgement. The substance is kept and the new wording is mirrored:
  - « L'IA est un outil. Elle ne détient ni la qualité d'auteur ni de droit d'auteur… »;
  - the untraced-citation sentence is split in two;
  - the Peters (2023) attribution dashes became parentheses;
  - the closing line is « Le recours à l'IA n'est pas attendu, mais toute utilisation devrait être déclarée. ».

  The author may want to read these lines himself.
- Headings, heading levels, identifiers, numbers, equations, image lines, captions, source lines and reference lists are unchanged. The one table edit is the one the English made: Ch 14 « Essai de vibrations, aucun dommage ».
- No line was added or removed, and every file keeps its line count.

Contrasts kept on purpose, as in the English:
- TRL as a maturity scale (§13.2.2);
- « Un constat porte sur la conception, non sur l'équipe » (§19.2.4);
- « et non sur les chiffres de la phase A » (Ch 21, debris compliance; the English keeps "and not on the Phase A numbers");
- the « QUOI et non du COMMENT » test name (Ch 21).

Headings with « essentiel(le) » (§14.1.1, §18.3.1, §18.3.5) were left alone to keep heading parity with the English headings.

## Counts

| File | Log entries | Prose em dashes before → after | Rate /1000 prose words |
|------|-----:|------:|------|
| 13 | 21 | 12 → 0 | 3.75 → 0.00 |
| 14 | 11 | 8 → 0 | 2.11 → 0.00 |
| 15 | 18 | 17 → 0 | 5.67 → 0.00 |
| 16 | 24 | 21 → 0 | 4.41 → 0.00 |
| 17 | 22 | 28 → 0 | 6.59 → 0.00 |
| 18 | 44 | 46 → 1 | 10.77 → 0.23 |
| 19 | 41 | 54 → 1 | 6.40 → 0.12 |
| 21 | 152 | 147 → 0 | 18.25 → 0.00 |
| 22 | 23 | 23 → 1 | 4.21 → 0.18 |
| 23 | 5 | 6 → 0 | 5.75 → 0.00 |
| 24 | 13 | 16 → 1 | 8.60 → 0.54 |

The filter (`/tmp/f1c/scripts/dash.py`) excludes headings, tables, image, source and equation lines, reference lists, and the first dash of « **Figure/Tableau N.M** — » and « **Équation clé —** ». The dashes that remain are:
- the bold table title « **Tableau 18.1 — …** » (Ch 18);
- the quoted Table 18.1 cell « —, magnétocoupleurs seuls », where the dash stands for an empty value (Ch 19 §19.5.1);
- a reference title in the source list (Ch 22);
- the section name « Déclaration — IA générative » quoted from its heading (Ch 24).

## Typography and parity

- Style guide: `sim/tools/i18n/STYLE_FR.md` (a copy is in `design/tools/i18n/`). Typography tool: `python3 -m tools.i18n typo FILE [--fix]` (`sim/tools/i18n/typo.py`).
- `typo --fix` was used for the spacing on the new text: U+00A0 before « : », U+202F before « ; ? ! » and inside « ». A no-break space is also used between a number and its unit in the new text.
- Run over a whole file, `typo --fix` also changes English reference titles (« MarCO: Flight » → « MarCO : Flight », « *Space Mission Engineering: The New SMAD* », « Liftoff! »). It also changes some untouched lines. So every spacing-only change on lines I did not rewrite was reverted (36 lines). After this pass the `typo` check flags the same pre-existing lines as before, or fewer, and these are mostly English titles. Book 1 French has never been run through a full `typo --fix`, and that choice is left to the lead.
- `cd sim && python3 -m tools.i18n.mdparity <en> <fr>` returns PARITY OK for 13, 14, 15, 16, 17, 18, 22 and 23. Three files fail exactly as they did before this pass, and none of the failures comes from these edits:
  - 19: numbers (« 24 h/24 » for "24/7" and similar);
  - 21: links and numbers (French ISED and Justice URLs, `{TU}`, and a missing ECSS-S-ST-00-02C draft link with its date);
  - 24: localised French CC and Peters URLs.

  Heading lists match in all eleven pairs.
