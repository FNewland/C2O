# FR_c — French translation, Book 2 Chapters 9–14

Translator: FRc. Brief: `FR_BRIEF.md`. Source: `chapters/` (English, authoritative). Target: `fr/chapters/`, same file names.

## Files and word counts

| File | EN words | FR words |
|---|---|---|
| `09_flight_dynamics.md` | 5 756 | 6 342 |
| `10_ground_stations.md` | 5 359 | 5 983 |
| `11_archives_trending.md` | 5 584 | 6 331 |
| `12_phases_readiness.md` | 6 673 | 7 851 |
| `13_preparing_the_team.md` | 4 849 | 5 458 |
| `14_leop.md` | 6 008 | 6 734 |
| **Total** | **34 229** | **38 699** |

(`wc -w`; the French counts are about 13 % higher, which is normal for EN→FR.)

## Checks run

1. **Structure parity** with `sim/tools/i18n/mdparity.py` (EN vs FR, per file). Result: `PARITY OK` for all six. This covers the heading sequence and levels, tables (count and row/column shape), image and link targets, HTML comments, inline code, display and inline math, and every number (decimal comma accepted).
2. **Own count script** (per file, EN vs FR). Matching on all six: heading count and levels; Table and Figure captions (`**Tableau N.M**`, `**Figure N.M**`); image lines; `{{card …}}` directives (Ch 14: LEOP-001, -002, -004, -007, -005, -006, -003, in the original order); table separators; FIG comments; the multiset of § cross-references.
3. **English-residue scan** of the prose for common English function words, leaving out references, Source/URL lines, comments, italic titles and quoted titles. Only false positives came up (French « on », proper names such as Office of Space Commerce).
4. **Typography**, scripted (`/home/claude/frc_tools/frtypo.py`, which wraps `sim/tools/i18n/typo.py` and its protected spans):
   - U+202F before `; : ! ?` and inside « »;
   - U+00A0 between a number and its unit, and before %;
   - U+202F as the thousands separator (18 000, 10 000);
   - decimal comma in prose and tables; decimal point kept in math, identifiers, clause and standard numbers.

   I then checked by script that no plain space or missing space comes before `; : ! ?`, that no number+unit pair is left with a plain space, and that no straight double quotes remain in French prose. One false positive (clause letters "7.5.3 g–h") was reverted by hand.
5. **Partial build**: `python3 build_ops.py --lang fr --only 09,10,11,12,13,14 --out review/FR_c_test.pdf --report review/FR_c_card_report.txt`.
   - No heading-mismatch error. 190 pages. Figures: 7 French, 1 English fallback. All 8 chapter figures have an `_fr.png`, so the fallback is outside these chapters.
   - **The Ch 14 LEOP card spreads fit.** The card report shows no "steps overflow". The build applied its fit rules: tight steps on LEOP-001, -006 and -007; console notes dropped on LEOP-004 and -007. Those rules act on the card YAML, not on the chapter text.
6. **Rendered pages inspected** (PNGs in `review/FR_c_png/`): Ch 9 opener (p. 7), Tableau 12.2 (pp. 96–97), Tableau 14.1 (p. 151) and the LEOP-001 spread (pp. 156–157). Text, guillemets, spacing, tables and the card all render correctly. Two layout points belong to the build, not the text:
   - the caption of Tableau 12.2 is stranded at the foot of p. 96, with the table on p. 97;
   - in the narrow "Fiche" column of Tableau 14.1, card IDs break at the hyphen ("LEOP-/001"). A no-break rule for card IDs in table cells would fix this in both editions.

## Typography decision to harmonise

The brief asks for **U+202F before `:`**, and I followed it. Book 1's French edition (`oer/fr/chapters`) and `sim/tools/i18n/typo.py` / `STYLE_FR.md` use **U+00A0 before `:`**. The other Book 2 translators should do the same as me if the brief governs. Otherwise one replacement (U+202F+":" → U+00A0+":") brings these six files into line with Book 1.

## Terminology choices

Appendix D (FR column) was used first, then `glossary.csv`, then the card French text.

**Console names in prose** come from `glossary.csv` (G1), because Ch 4 Table 4.2a gives English console names only:
- Direction de vol (the person is the directeur de vol)
- FDIR / Systèmes
- Puissance et thermique
- Dynamique du vol (SCAO)
- TT&C
- Opérations charge utile
- Propulsion

**Card call-signs** in Tables 12.2 and 14.1 (captions and cells), and "FD GO" in the Ch 14 summary, are switched to the French set (DV, DYN, CU), as rule 4 requires. Please check this against Table 4.2a once it is translated.

**Choices that are not settled elsewhere, or that I had to make** (each used the same way throughout):

| Domain | English | French |
|---|---|---|
| Rate ladder | rung | **échelon** (`glossary.csv` "rung … not: palier") |
| | rate tier | palier de débit |
| | rate ladder | échelle des débits |
| Power | solar wing | **panneau solaire** (glossary note: « panneau solaire » for one wing; « générateur solaire » for the array) |
| Procedures | health check | **bilan de santé** (glossary; LEOP-002 card title « Bilan de santé initial ») |
| AOCS | magnetorquer | magnétocoupleur (as on the cards) |
| | detumbling | amortissement (des vitesses angulaires) |
| | Sun hold | maintien face au Soleil |
| | Sun-safe mode | mode de survie au Soleil |
| | coarse Sun mode | mode Soleil grossier |
| Ch 14 | boot loader | chargeur d'amorçage |
| | connection test | test de connexion |
| | transmitter hold | maintien de l'émetteur |
| | separation timer | minuterie de séparation |
| | first light | première lumière |
| | rideshare | lancement groupé |
| | silent pass | passage muet |
| | red lines | lignes rouges |
| | power-positive | bilan de puissance positif |
| Conjunctions | screening / screening service | **criblage** / service de criblage |
| | miss distance | distance de passage |
| | manoeuvre commitment point | **point d'engagement de la manœuvre** |
| | collision avoidance manoeuvre | CAM kept as the acronym |
| Manoeuvres | burn | poussée |
| | drag make-up | compensation de traînée |
| | disposal | retrait de service (Appendix D) |
| Polls and staffing | poll | tour de table |
| | round the clock | **jour et nuit** (chosen over « 24 heures sur 24 » so that no extra numbers appear in the parity check) |
| | rota | tableau de service |
| | currency (of skills) | maintien des compétences |
| Stations | onboarding | intégration (au réseau) |
| | booking | réservation |
| | set-up / tear-down | préparation / libération |
| | programme track / autotrack | poursuite sur programme / poursuite automatique |
| | station handover | transfert |
| | ground-station duty | permanence station sol |
| | cross-support | support croisé |
| | Doppler pre-compensation | précompensation Doppler |
| Archive | packet store | mémoire de paquets |
| | store length | durée de mémoire |
| | stored / real-time TM | télémesure enregistrée / temps réel |
| | dump | vidage |
| | "archive minus live" | « archive moins direct » (glossary) |
| Reports and records | pass report | rapport de passage |
| | daily operations report (DOR) | compte rendu quotidien d'exploitation (DOR) |
| | periodic reports | comptes rendus |
| | anomaly investigation report | rapport d'enquête sur anomalie |
| | anomaly report / ticket | fiche d'anomalie / ticket d'anomalie |
| | operations log | journal d'exploitation |
| | personal logbook | cahier personnel |
| | lessons learned | retour d'expérience; a lesson = un enseignement |
| Reviews | readiness review | revue d'aptitude (acronyms ORR, FRR, LRR, CRR, ELR and MCR kept, with the Appendix D French names) |
| | ground segment qualification review | revue de qualification du segment sol |
| | critical operations review | revue des opérations critiques |
| | mission close-out review | revue de clôture de la mission |
| | in-orbit operations reviews | revues des opérations en orbite |
| | flight qualification review | revue de qualification en vol |
| Simulations | simulation officer / supervisor | officier / superviseur de simulation |
| | inject | injection |
| | dress rehearsal | répétition générale |
| | day in the life | journée type |
| | debrief | débriefing |
| | walk-through | déroulé |

**Volume titles.** Every *Concurrent Spacecraft Design* in prose became *Conception concourante d'engins spatiaux*; reference entries keep the English title (rule 7). *Signals from Space* is glossed « (signaux venus de l'espace) » and *Space Situational Awareness Analysis* « (analyse de la surveillance de l'espace) » at first use in each chapter.

**Left untranslated on purpose:**
- **The `<!-- FIG: … -->` author comments** stay in English. They are not rendered, and `mdparity` requires them to be identical.
- **Reference entries** are kept in their original form, including English month names and "Issue", "Recommended Standard" and "Rev". I translated only the connecting words: chapitre(s), article(s), annexe, règles, « article web », « page web », « consultée en novembre 2026 », « Œuvre du gouvernement des États-Unis ».
- **Source lines.** I translated the free text and kept file names and keys as they are.

## English problems found (translated as they stand, not fixed)

1. **Slant range at the 5° mask.** Ch 9 §9.3.1 gives 2133 km on the Svalbard 85° pass. Ch 14 §14.3.7 (Source line) and Ch 16 §16.3.3/§16.3.8 give 2111 km. These may be different geometries, but the two numbers will look inconsistent to a reader. Worth one clarifying word, or a single value.
2. **Acronym clash on MCR.** Ch 12 §12.3.1 and Table 12.3 use MCR for *mission close-out review*, but Appendix D defines MCR as *main control room*.
3. **GSFC rule list.** In Ch 13, the Recommended background lists GSFC rules 1.08, 3.05, 3.10, 3.11 and 3.14. The text (§13.2.2 Source) and reference 2 also cite rule 1.43.
4. **"Rev 14.1".** Ch 14 §14.2.1 writes "Rev 14.1" without the full stop, and "Rev. 14.1" everywhere else. I kept it as it stands.
5. **Phase counter wording.** Ch 12 §12.1.1 says "The first five [values] are advanced by the spacecraft itself". Value 0 (pre-separation) is a starting state, not one the spacecraft advances to. Minor.
6. **Call-signs vs rule 4.** The Table 12.2 and Table 14.1 captions list English call-signs. These are not errors in the English edition; I switched them to the French set as rule 4 asks. Noted so the reviewer knows the French captions differ on purpose.

## Files touched

- `fr/chapters/09_flight_dynamics.md`, `10_ground_stations.md`, `11_archives_trending.md`, `12_phases_readiness.md`, `13_preparing_the_team.md`, `14_leop.md` (new)
- `review/FR_c.md` (this file), `review/FR_c_test.pdf`, `review/FR_c_card_report.txt`, `review/FR_c_png/` (inspection PNGs)
- `book.fr.md` (rewritten by the build, as expected)
- Helper script outside the book: `/home/claude/frc_tools/frtypo.py`
