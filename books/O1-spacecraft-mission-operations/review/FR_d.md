# FR_d — French translation report (Book 2, Chapters 15–19)

Translator: FRd. Brief: `FR_BRIEF.md`. Date: 2026-11-29.

## 1. Files

| File | EN words | FR words |
|---|---|---|
| `fr/chapters/15_commissioning.md` | 5 049 | 5 752 |
| `fr/chapters/16_routine_operations.md` | 8 878 | 9 687 |
| `fr/chapters/17_handling_anomalies.md` | 11 058 | 12 221 |
| `fr/chapters/18_contingency_cards.md` | 4 092 | 4 470 |
| `fr/chapters/19_emergencies_eol.md` | 7 005 | 7 768 |
| **Total** | **36 082** | **39 898** |

Chapter titles: *Mise en service*; *Opérations de routine*; *Traitement des anomalies*; *Fiches de contingence*; *Urgences, fin de vie et retrait de service*. Standard headings as in Book 1 FR and the other Book 2 FR chapters: « Objectifs d'apprentissage », « Synthèse », « Exercices », « Références ».

## 2. Checks run

- **Heading parity**: count, level and order identical for all five files (scripted against the English).
- **Structure parity** (scripted): identical counts of table captions (Table → Tableau, same numbers), figure captions, image lines (copied unchanged), card directives (same IDs, same `quick` flags, same order), table rows, list items, display equations and inline math; identical multisets of §-references, Table/Figure references, card IDs and inline code spans; chapter references per number identical.
- **English left**: scan for common English function words outside code, italics, references and file names. The only hits are English titles of standards and reports (kept, rule 7) and the `<!-- FIG: … -->` author comments, which I left in English (they are not rendered and are figure briefs, not book text).
- **Typography** (scripted, applied outside code spans, math and URLs): U+202F before `; : ! ?` and inside « »; U+00A0 between a number and its unit and before %; U+202F as thousands separator where the English groups digits (16 384, 18 000). Decimal comma in running text and tables; decimal point kept inside identifiers, code, file keys and equations (see §5). After the pass, the only `;`/`:` without U+202F are inside the English FIG comments.
- **Partial build**: `python3 build_ops.py --lang fr --only 15,16,17,18,19 --out review/FR_d_test.pdf --report review/FR_d_card_report.txt` — OK on the first run, 314 pages, 66 cards, no heading-mismatch error, no "French text missing" line, figures: 7 French, 40 English fallback.
- **Card fit** (`review/FR_d_card_report.txt`): every card fits; no `**` problem line. The build's fit rules applied automatically:
  - console notes dropped: COM-003, COM-005, COM-011, COM-013, NOM-007, NOM-010, CTG-009, CTG-008, CTG-010, CTG-021, EMG-003;
  - console notes dropped + tight steps: COM-006, CTG-011;
  - tight steps: COM-004, NOM-003, NOM-006, CTG-001, CTG-005, CTG-007, EMG-002, NOM-014;
  - tight brief: EMG-001.
  - Closest quick card: NOM-012, 3.60 in of 3.62 in (fits). No card still overflows.
- **Pages inspected** (rendered at 60–70 dpi): p. 9 (Ch 15 text, bullets), pp. 22–23 (COM-004 spread, tight steps), p. 84 (Table 16.4 with equation), p. 173 (Table 17.6), p. 220 (CTG-004 / CTG-012 quick cards), p. 266 (EMG-001 brief, tight), p. 285 (Figure 19.1, French figure). All render correctly; French call-signs (DV, DYN, CU) appear on the cards. Cosmetic: in Table 17.6 the narrow "Seuil" column hyphenates « Ten-sion du bus » — same column layout as the English, left as is.

## 3. Conventions applied

- **Call-signs**: tables and captions use the French card set (DV, SYS, EPS/TCS, DYN, TT&C, CU, PROP). The captions of Tables 15.1, 16.8, 18.1 and 19.1, which in English list the English call-signs (FD, FDYN, PAY), list the French ones in French (rule 4); Table 18.1 and 19.1 "Lead" headed « Resp. » as in the App A catalogue.
- **Console names in prose**: as Table 4.2a FR — console Systèmes (FDIR / Systèmes), console Puissance (Puissance et thermique), console d'attitude / Dynamique du vol (SCAO), console TT&C, Opérations charge utile. Flight Director → *directeur de vol*, abbreviated **DV** in prose wherever the English writes FD (as Ch 0–14 FR do).
- **Card titles** in Table 18.1, §18.8 and §19.9 are the `title.fr` of the card YAML files, so the book matches the printed cards (e.g. CTG-001 « Délestage sur sous-tension », EOL-002 « Arrêt définitif des émetteurs »). Formats: « Double page / Rapide / Renvoi », as the build's App A strings.
- ***Concurrent Spacecraft Design*** → *Conception concourante d'engins spatiaux* in text and source lines; in the reference lists the entry is kept in its English form (rule 7). ***Signals from Space*** keeps its English title with the gloss (*Signaux venus de l'espace*) at first use (Ch 16).
- **References**: titles, standard numbers, URLs and dates kept as published; only connecting words translated (« et », « chapitres », « manuel ouvert », « rapport intermédiaire », « reproduit sous la cote ONU », « Œuvre du gouvernement des États-Unis »). Double quotes around article titles rendered as « ».
- **Canadian instruments**: ISED → ISDE (App D); Remote Sensing Space Systems Act → *Loi sur les systèmes de télédétection spatiale*; Regulations → *Règlement sur les systèmes de télédétection spatiale* in prose and Table 19.2 (source lines keep "Remote Sensing Space Systems Regulations (SOR/2007-66)" as the cited English document); Radio Regulations → *Règlement des radiocommunications*; Registration Convention → *Convention sur l'immatriculation des objets lancés dans l'espace extra-atmosphérique*.

## 4. Terminology choices (beyond the brief's fixed list)

| English | French used | Note |
|---|---|---|
| baseline (measured reference values) | valeur(s) de référence | Glossary gives *référentiel* for SE baselines; for measured values « valeur de référence » is clearer. "configuration baseline" → configuration de référence; "the book's baseline" → configuration de référence du livre |
| rate ladder; rung | échelle de débits; échelon | Glossary; rung names BEACON/LOW/HIGH untouched |
| escalation ladder / power ladder | échelle d'escalade (de puissance) | glossary « escalation ladder » |
| load-shed stage; latch | niveau de délestage; verrou (verrouiller) | glossary « load shed stage » (FRe used « palier » in App B — to harmonise) |
| make safe / recover / close out | mettre en sécurité / rétablir / clore | the five steps: détecter, mettre en sécurité, diagnostiquer, rétablir, clore |
| recovery (card titles, FDIR) | reprise | per App D and card titles |
| severity (green…red) | gravité (vert, jaune, orange, rouge) | |
| trigger box; abort box | case déclencheur; case d'interruption | card label « Abandon » kept on cards |
| spread; quick card; pointer | double page; fiche rapide; renvoi | build strings |
| poll (GO/NO-GO); readiness poll | tour de table; tour de table d'aptitude | |
| worked pass; silent pass | passage suivi; passage muet | |
| burn; Δv | poussée; incrément de vitesse | glossary « burn » |
| disposal; disposal burns | retrait (de service); poussées de retrait | App D « disposal » |
| momentum dump; data dump | déchargement du moment cinétique; vidage | glossary |
| gyro; star tracker; blinded | gyromètre; senseur stellaire; aveuglé | cards |
| solar array; string; panel | générateur solaire; chaîne de cellules solaires; panneau | cards |
| standby; set-point; cooler | (mode) attente; consigne; refroidisseur | |
| dark frame; flat field | image d'obscurité; champ plat | glossary |
| backroom (engineers) | (ingénieurs / équipe) d'appui | |
| Mission Manager | chef de mission | |
| number log | journal des valeurs | as Ch 0–14 FR |
| time to damage / to next contact | délai avant dommage / jusqu'au prochain contact | |
| command-loss timer | minuterie de perte de commande | |
| first light | première lumière | glossary |
| on-board schedule (time-tagged) | plan bord (daté) | App D |

## 5. Points to note

1. **Equations kept as in English** (decimal points, e.g. `22.9 \times 0.587`, `\lambda = 22.79^\circ`), except the word `\text{orbits}` → `\text{orbites}` in the Ch 16 saturation equation. Inline math in prose likewise keeps its decimal points (`$5.2 \times 10^{-5}$`). If the author wants decimal commas in maths, they need `{,}` throughout; I did not do that to keep the equations identical.
2. **Translated quotations from licences.** Ch 19 §19.4.1 quotes ISED Decision D10 ("de-orbit their satellites as soon as practicable") and the licence condition §15 ("must undergo controlled re-entry as soon as practicable"). I translated them in « » (« désorbitent leurs satellites dès que cela est réalisable », « doit faire l'objet d'une rentrée contrôlée dès que cela est réalisable »). ISDE publishes official French versions; the author should replace my wording with ISDE's French text before publication.
3. Two reference entries mix languages where the English carries a descriptive phrase (Ch 17 ref. 5 « page d'état révisée le 25 October 2016 »; Ch 19 ref. 8 « table de l'atmosphère exponentielle »). Dates were left as in the English entry.

## 6. Problems found in the English (translated as they stand, not fixed)

1. **Cooler time to set-point inconsistent.** Ch 15 §15.4.2: the cooler reaches the set-point "in about six and a half minutes from the uncooled state"; Ch 16 §16.4.2: it "needs about ten minutes to bring the focal plane to its set-point" (the NOM-002 card says "≥ 10 min before the window", which may be a lead margin rather than the cool-down time).
2. **EMG-001 battery-temperature trigger differs from the card.** Ch 19 Table 19.1 says "battery temperature outside −10 to +45 °C"; card EMG-001 (EN and FR) says "out of 0–45 °C", and its revision note records that "−10 to +45 °C" was replaced by the MCS limits. The table should probably read 0 to 45 °C.
3. **Ch 19 §19.5.2, "The margin is about 20 %"**: 4.2 years against 5.0 years is 16 % below the limit (or 19 % relative to 4.2 years). Approximately right; the basis could be stated.
4. **Ch 17 §17.1.3** says Table 17.1 gives the scale "with the card families that go with each level", but the table has no card-family column (families appear only inside "Typical response").
5. **Ch 19 Figure 19.2 FIG comment** speaks of "three cases" but lists two (natural decay and the disposal orbit). Comment only; not rendered.
6. **Captions naming English call-signs** (Tables 15.1, 16.8, 18.1, 19.1): fine in English; noted only because the French captions necessarily differ (rule 4).
7. **Ch 18 Table 18.1 title of CTG-007** in English "(includes a stuck wheel)" is not in the card title; I translated the table text as it stands (« y compris roue bloquée »), appended to the card's French title.

## 7. Files touched

Only the five chapter files above and this report. Build side effects: `book.fr.md` (rewritten by the build), `review/FR_d_test.pdf`, `review/FR_d_card_report.txt`. Helper scripts (typography pass, parity checker) were kept in `/tmp/frd/`, outside the repository.
