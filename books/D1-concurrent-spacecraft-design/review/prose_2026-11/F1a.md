# French prose pass F1a: Book 1, front matter and Chapters 1–8

Agent F1a, 29 Nov 2026, following `design/docs/style/PROSE_REWRITE_BRIEF.md` ("French pass"). Files edited: `design/docs/oer/fr/chapters/00_front_matter.md` to `08_architecture_interfaces_budgets.md`, nothing else. Every BEFORE/AFTER entry in `00…08_*.log.md` (P1a) was carried into the French and rewritten in European French; the French was not translated from the log word for word. No build was run and nothing was committed.

Tools used: `design/tools/i18n/STYLE_FR.md` (style guide) and `design/tools/i18n/typo.py` (French typography; identical to the `sim/tools/i18n/` copies). Parity: `sim/tools/i18n/mdparity.py`.

## Changes per chapter

| File | Log entries | French edits | Extra French fixes (no log entry) |
|------|------------:|-------------:|-----------------------------------|
| 00_front_matter | 7 | 10 | none |
| 01_concurrent_design | 23 | 25 | 2 |
| 02_canadian_ecosystem | 13 | 13 | none |
| 03_international_standards | 14 | 16 | Problem 6(b) quotation (lead's request) |
| 04_mission_needs_conops | 30 | 31 | none |
| 05_requirements | 22 | 22 | none |
| 06_functional_decomposition | 12 | 13 | 1 |
| 07_orbit_and_environment | 19 | 21 | 3 |
| 08_architecture_interfaces_budgets | 12 | 12 | none |

There are more edits than log entries where one English sentence spans two separate French passages (for example, a dash pair that the French had split across a clause).

Main patterns, as in P1a:
- « Matière à réflexion. » (Ch 1 §1.1.4, Ch 4 §4.1.4, Ch 6 §6.3.2), « L'idée essentielle est… » / « **Idée essentielle :** » (Ch 1), « L'idée centrale : » (Ch 1), « La leçon : » (Ch 2 Kepler, Ch 3 MCO), « **Principe clé :** » and « **Justification :** » (Ch 5), « **Leçon clé :** » (Ch 4 §4.9) and « **Idée essentielle sur l'architecture :** » (Ch 8 §8.5) are now ordinary sentences.
- Reversal frames were rewritten to say what the thing is: « n'est pas technique — c'est… », « Ce n'est pas un calendrier de projet — c'est… », « ne sont pas une charge bureaucratique — elles sont critiques », « Ce n'est pas facultatif — », « non par optimisation, mais pour des raisons d'accès », « non des recommandations » (now « ne valent pas recommandation »), « un accord d'interface négocié, et non un choix de conception unilatéral ».
- Closers: « c'est pourquoi » (Ch 2 §2.7.4, Ch 6 §6.5, Ch 7 §7.4), « Cela élimine… », « On évite ainsi… », « C'est l'un des luxes… », « Trois enseignements en découlent. D'abord… Ensuite… Enfin… ».
- One-off labels: « **Exemple — BON/MAUVAIS :** » became « **Bon exemple :** » and « **Mauvais exemple :** »; « **Exemple réel (Planet SuperDove) :** », « **Exemple réel (Astrocast, IoT) :** », « **Exemple (« Transmettre… ») :** », « **Corollaire : …** », « **Vérification : …** », « **Exemple (constellation SuperDove) :** », « **Exemple (500 km, …) :** » and « **Matrice N², considérablement réduite :** ». Following P1a, « **Exemple résolu — …** », « **Étape N — …** » and « **Équation(s) clé(s) — …** » were kept.
- Em dashes in running prose became commas, parentheses, colons or semicolons, including the « **Terme** — explication » list items (Ch 1 §1.1.1, Ch 3 §3.1.1, Ch 5 §5.3.1) and the table cells P1a logged (mass-margin rows in Ch 8, summary rows).

## Ch 3 Problem 6(b)

The lead's edit had not been applied. The quotation now reads (« environ 9 mois, entre 3 mois et 2 ans environ selon le cycle solaire »), which matches the new English and the French §3.6.4. The non-breaking spaces are correct: U+202F inside the guillemets and U+00A0 between each number and its unit.

## Extra French fixes (no log entry)

- Ch 1 §1.1.1: « des justifications de conception essentielles » became « importantes » (filler).
- Ch 1 §1.3.5: « Une propriété essentielle des 17 processus est qu'ils s'appliquent… » became « Les 17 processus s'appliquent… ».
- Ch 6 §6.3.1: « et, point essentiel, fait apparaître » became « et, surtout, fait apparaître ».
- Ch 7 §7.1: « les paramètres de conception essentiels » became « les principaux paramètres de conception ».
- Ch 7 §7.5: « une donnée d'entrée essentielle du dimensionnement » became « une donnée d'entrée directe du dimensionnement ».
- Ch 7, summary row « Transfert de Hohmann »: « donnée d'entrée essentielle pour la propulsion » became « donnée d'entrée du dimensionnement de la propulsion ».

These were left on purpose:
- « CE QUI … et non COMMENT » (Ch 4 §4.1.4 and summary). This is the WHAT/HOW distinction the chapter teaches, and the English keeps it.
- The French gloss of the quoted NASA checklist « WHAT is needed, NOT HOW » (Ch 4 §4.1).
- « responsabilité essentielle » (Ch 2 §2.1). This is the CSA's official term for "core responsibility".
- « essentielles » in the French gloss of the NASA SEH "crucial" quotation (Ch 8 §8.3).
- « c'est pourquoi » in mid-sentence, used as reasoning rather than as a closer (Ch 8 §8.3).
- Factual contrasts: « traités comme de la structure et non comme un sous-système » (Ch 8 table) and « et non résultat publié par l'ESA » (Ch 3 caveat).
- « Omission d'un critère essentiel » (Ch 4 table). The English row was not changed.
- Table dashes that the English also keeps (Ch 4 §4.1.2 table, Ch 8 §8.5 interface table, empty cells « — »), the dashes in document titles in reference entries, and the dash before the URL in the Ch 1 prior-reading line, which matches the English.

## Em-dash rate, running prose (per 1000 words)

The counting basis matches P1a. Excluded: headings, tables, YAML, image lines, SVG, captions (« **Figure/Tableau N.M** — »), « **Partie N — …** », source lines, the box labels kept above, maths, and document titles in italics.

| File | Before | After |
|------|--------|-------|
| 00_front_matter | 9 (7.69) | 0 (0.00) |
| 01_concurrent_design | 22 (6.20) | 1 (0.28) |
| 02_canadian_ecosystem | 11 (3.27) | 0 (0.00) |
| 03_international_standards | 18 (4.98) | 0 (0.00) |
| 04_mission_needs_conops | 31 (6.98) | 0 (0.00) |
| 05_requirements | 18 (6.69) | 1 (0.37) |
| 06_functional_decomposition | 6 (2.96) | 0 (0.00) |
| 07_orbit_and_environment | 11 (2.74) | 0 (0.00) |
| 08_architecture_interfaces_budgets | 7 (2.51) | 0 (0.00) |

Two dashes remain. In Ch 1 it is the « §1–§3 — [URL] » prior-reading line (the English has the same dash). In Ch 5 it is « annexe C — *How to Write a Good Requirement* » in the prior-reading line, which is a document title and also in the English.

## Checks

- **Typography.** `typo.fix` from `design/tools/i18n/typo.py` was run on every line this pass changed, and only on those lines. Run over whole files, the tool would also rewrite unchanged lines, mostly the English-language reference titles (« Engineering : The New SMAD », « What is ESA ? ») and a few « Source : » lines. I left those alone because they are outside this pass. Number-and-unit pairs in the edited lines use U+00A0 (house style).
- **Line counts.** These are unchanged in all nine files, so no paragraphs were added or removed.
- **mdparity** (`cd sim && python3 -m tools.i18n.mdparity <en> <fr>`):
  - PARITY OK: 00, 04, 05, 06, 07.
  - 01, 02, 03 and 08 report only number or link mismatches that were there before this pass. I confirmed this by running the tool against my pre-edit copies:
    - 02: years in the French; 03: the `{TU}` link placeholder and reference numbers; 08: 148/244 against 110/320.
    - 01 improved: the pre-edit copy was missing `2`, `40` and `133`, and now only `40` is missing.
    - In 03 the multiset changed only because the old « 1–3 ans » quotation was replaced; the new quotation's numbers (9, 3, 2) match the English.
  - No heading, image, code or structure mismatches in any file.
- Identifiers, numbers, equations, image lines, cross-references and references are unchanged. The only number changes are the Problem 6(b) quotation and the 1U limits that P1a introduced (1,33 kg, about 2 W, just over a litre).
