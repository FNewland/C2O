# F2b: French prose pass, Book 2 chapters 6 to 13

Agent F2b, 29 Nov 2026, following `design/docs/style/PROSE_REWRITE_BRIEF.md` (French pass) and `ops_book/FR_BRIEF.md`. Only `fr/chapters/06`–`13` were edited. Nothing was committed. A backup of the French files as they were before this pass was kept in `/tmp/f2b_bak/` for the comparisons below.

## Logged changes mirrored, per chapter

Every BEFORE/AFTER entry in the eight `.log.md` files was applied to the matching French sentence. The French was rewritten to carry the new English meaning; it was not translated from the log word for word.

| Chapter | Log entries | Applied | Notes |
|---|---|---|---|
| 06 | 44 | 44 | Dash pairs in 6.2.2, 6.2.4, 6.4.1–6.4.3, 6.5, 6.6.2–6.6.5, 6.7.3, 6.7.6, 6.7.7, 6.8.4 and 6.9.1 became parentheses, colons or commas, as in the English |
| 07 | 21 | 21 | §7.2.3 now opens "En règle de conception, …" (the "Deux règles … en découlent" opener is gone); the « C'est pourquoi » closer there was removed with it |
| 08 | 21 | 21 | Bold slogan « **Réserver toute la séquence, pas seulement le temps fort.** » is now a plain sentence; « **La limite thermique s'impose la première** » is no longer bold |
| 09 | 10 | 10 | Both « C'est pourquoi » closers (§9.3.3, §9.6.5) folded into the sentence before them |
| 10 | 16 | 16 | §10.5: only the opening question was rewritten; the sentence on agency experience stays, as it does in the current English |
| 11 | 17 | 17 | |
| 12 | 19 | 19 | Bold label now « **Chaque phase se clôt par une étape de fiche.** » |
| 13 | 16 | 16 | Bold labels now « **Certifier chaque personne pour plusieurs fonctions.** » and « **Les pannes éprouvent l'équipe mais lui laissent une issue.** »; the Table 13.3 line 1 dash pair is now in parentheses, as in the English |

The disclaimer is now written the same way in all the chapters that carry it (06, 07, 08, 09, 10, 11): « Les produits … sont cités dans ce chapitre à titre d'exemples (représentatifs), sans aucune recommandation. »

## Additional French fixes (no log entry)

- **Ch 6:** « La règle essentielle est … » became « La règle de base est … » (§6.7.2). « des éléments essentiels de la conception des alarmes » became « des éléments centraux » (§6.7.6). Table 6.4 cells « Détail, pas vue d'ensemble » and « Prévision, pas mesure » are now « Détaillé, sans vue d'ensemble » and « Donne une prévision ; aucune mesure ». The cell « un écart se voit comme une forme, il ne se lit pas comme un nombre » is now « un écart se voit à la forme, sans qu'il faille lire un nombre ». In Table 6.5, principle 8 is now « Les mots de l'opérateur plutôt que des identifiants ». Summary: the Staleness cell reads « … plutôt qu'une enquête sur la liaison »; the Commanding cell reads « une commande « terminée » n'a pas forcément eu l'effet voulu »; the Critical commands cell reads « l'équipe fournit le GO du DV entre les deux temps », to match the body.
- **Ch 7:** Summary « des noms, pas des codes » is now « des noms plutôt que des codes ».
- **Ch 8:** « La même leçon s'applique au vidage » is now « Il en va de même pour le vidage ». Summary « C'est la liaison descendante, et non le stockage, qui limite » is now « La liaison descendante limite davantage que le stockage ».
- **Ch 9:** Summary « c'est le temps, et non l'ergol, qui limite » is now « le temps limite davantage que l'ergol ».
- **Ch 10:** Table 10.5 « jugée par rapport au profil prédit, et non à un plancher fixe » is now « … plutôt qu'à un plancher fixe ».
- **Ch 11:** Ticket-field table « décrit le symptôme et non la cause présumée » is now « … plutôt que la cause présumée ».

Kept on purpose:
- The Table 12.2 caption « Les durées sont des valeurs de planification, non des valeurs de configuration »: the English keeps this caption as a real distinction.
- « Regrouper, ne pas omettre » (Ch 12, §12.3.5), which mirrors the English label.
- « Pas de contact, pas de données » (Ch 8), a list label that mirrors the English.

None of the English Summary or table cells had changed when I checked them against `/tmp/p2b_orig` at the end of the pass, except the Table 13.3 line already mirrored above. If the English agents change table cells later, the French cells listed above are already plain and may only need rewording to match.

A sweep for « il ne s'agit pas de … mais de … », « non pas … mais … », « n'est pas X ; c'est Y », « La leçon : », « C'est pourquoi », « crucial » and « essentiel » used as filler, « Autrement dit » and « en silence » found nothing left beyond the literal uses (« l'essentiel de son temps », « réellement allumé »).

## Em dashes in prose, per 1,000 words (headings, tables, captions' house dash, comments, source lines and references excluded)

| Chapter | Before | After | Dashes left |
|---|---|---|---|
| 06 | 37 (4.13) | 2 (0.22) | The XTCE document titles in the §6.3.3 list |
| 07 | 1 (0.15) | 1 (0.15) | The quoted card text « ATTENTE — le DV interroge … » |
| 08 | 0 | 0 | |
| 09 | 0 | 0 | |
| 10 | 2 (0.45) | 2 (0.45) | ISO/SLE titles in the source lines (outside prose) |
| 11 | 0 | 0 | |
| 12 | 8 (1.49) | 0 | |
| 13 | 8 (1.97) | 0 | |

## Checks

- `python3 scripts/fr_typo.py <the eight files>`: it made typography fixes on the lines I edited (1–8 lines per file). `--check` on the eight files then reported 0 lines to change. I passed the file list explicitly, so the cards, the build strings and the other chapters were not touched.
- `python3 -m tools.i18n.mdparity <en> <fr>`: PARITY OK for all eight pairs.
- Integrity against the pre-pass backup: the counts of card directives, §, Tableau/Figure N.M, chapitre N, card IDs, TC/TM, inline code, image lines and numbers are unchanged in every file. The one difference is a dropped "EOSAT-1" in §11.2.2, which mirrors the English rewrite ("The images themselves …"). Word count changed by −0.2 % to +0.1 % per file.
- `python3 build_ops.py --lang fr --only 06,07,08,09,10,11,12,13 --out review/F2b_test.pdf --report review/F2b_card_report.txt`: succeeded with 264 pages, 19 French figures and 0 English fallbacks. These chapters render no cards, so the card report is empty.
