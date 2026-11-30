# French prose pass F2a: Book 2, Chapters 0–5 (29 Nov 2026)

Files edited: `fr/chapters/00_front_matter.md` to `fr/chapters/05_voice_loops.md` only. Each logged English change (P2a logs) was carried into the matching French sentence, rewritten in French rather than translated from the log. No headings, tables, captions, card directives, image lines, references, identifiers or numbers were changed. Nothing was committed.

## Logged changes applied

| Chapter | Log entries | Applied |
|---|---|---|
| 00 Front matter | 2 | 2 |
| 01 Design to operations | 9 | 9 |
| 02 Flight example | 14 | 14 |
| 03 Packets and services | 21 | 21 |
| 04 Operations centre | 42 | 42 |
| 05 Voice loops | 34 | 34 |
| **Total** | **122** | **122** |

Notes:
- Ch 4 §4.3.3 run-ins became sentences, as in the English: "**Le directeur de vol** protège le processus de décision.", "**La console FDIR / Systèmes** protège …", "**La console Puissance et thermique** protège …", and the same for Dynamique du vol (SCAO), TT&C, Opérations charge utile and Propulsion. "La console …" keeps the feminine pronouns of the following sentences correct.
- Ch 5: quoted voice calls keep the "Flight, Power — message" notation, as in the English. The poll sentence is now « Chaque no-go du tour de table renvoie donc à une fiche désignée. » « robuste » (non-technical) became « fiable ».

## Extra French fixes (no log entry)

- Ch 3 §3.4.5 (events): « …lorsqu'il se passe quelque chose, et non selon un calendrier » → « plutôt que selon un calendrier » (matches the English "rather than").
- Ch 3 §3.4.6: « porte l'essentiel de la commande » → « porte la plus grande partie de la commande ».
- Ch 4 §4.1.2: « Les bons centres d'opérations sont conçus comme un tout. C'est pourquoi l'ECSS-E-ST-70C traite… » → « …conçus comme un tout, et l'ECSS-E-ST-70C traite donc… ». The English had already been changed ("ECSS-E-ST-70C accordingly…"), but the change was missing from the log.
- Ch 4: « la valeur essentielle des boucles vocales » → « la valeur principale »; « fait l'essentiel de son travail » and « L'essentiel de l'attention » → « la plus grande partie ».
- Ch 2 and Ch 4: wording inside logged sentences was chosen to avoid « l'essentiel » / « pour l'essentiel » as filler.

Kept on purpose:
- Ch 3: « corrigée en UTC (§3.6), et non à l'heure de son arrivée » and « perdues sur la liaison, et non à bord ». These are the two contrasts P2a kept in English.
- Ch 3 summary table: « ce sont les verrouillages, non les séquences, qui protègent le satellite ». The English table row is unchanged.
- Literal uses: Ch 1 « l'essentiel de l'effort » ("most of the effort") and « données essentielles » (the defined D1 level); Ch 2 « de la charge la moins essentielle à la plus essentielle » and « charges non essentielles / réchauffeurs essentiels ».
- A sweep for « il ne s'agit pas de … mais », « non pas … mais », « La leçon : », « Notez / Remarquez » and « C'est pourquoi » closers finds nothing left in Chapters 0–5.

## Em dashes in French prose

The count leaves out headings, captions, tables, YAML and image lines.

| Chapter | Prose words before → after | Dashes before → after | Rate per 1000 before → after | Dashes left |
|---|---|---|---|---|
| 00 | 1486 → 1485 | 5 → 5 | 3.36 → 3.37 | 5 in the bold Part labels (part titles, left unchanged as in the English) |
| 01 | 5025 → 5032 | 3 → 3 | 0.60 → 0.60 | 3 in reference titles |
| 02 | 7866 → 7861 | 2 → 2 | 0.25 → 0.25 | 2 in reference titles |
| 03 | 8805 → 8785 | 6 → 6 | 0.68 → 0.68 | 4 in reference titles, 2 in the quoted card step of Problem 3 (as in the English) |
| 04 | 9222 → 9211 | 50 → 3 | 5.42 → 0.33 | 3 in reference titles |
| 05 | 7330 → 7268 | 35 → 15 | 4.77 → 2.06 | 15, all in quoted voice calls ("Flight, Power — …") |

After this pass, the running prose of all six chapters has no em dashes. The ones left are part labels, reference titles, quoted card steps and voice-call notation.

## Checks

- `python3 scripts/fr_typo.py`: run. It works on the whole French book, so besides 01–05 it also normalised 12 lines of typography in `fr/chapters/06_mission_control_system.md`; those changes were spacing only.
- `python3 scripts/fr_typo.py --check fr/chapters/0[0-5]*.md`: 0 lines would change. The whole-book `--check` reports 6 lines in `14_leop.md`, a file another agent is editing at the same time.
- `python3 -m tools.i18n.mdparity <en> <fr>`: PARITY OK for all six pairs.
- `python3 build_ops.py --lang fr --only 00,01,02,03,04,05 --out review/F2a_test.pdf --report review/F2a_card_report.txt`: built, 234 pages, 15 French figures, no English fallback.
