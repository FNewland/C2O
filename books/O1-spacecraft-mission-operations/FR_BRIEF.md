# French edition brief: *Exploitation des missions spatiales*

The author wants the French edition complete for January 2027, so Moodle can offer both languages.

Source: `chapters/NN_*.md` (English, authoritative). Target: `fr/chapters/NN_*.md`, with the **same file names**. The FR build is `python3 build_ops.py --lang fr`.

## Hard rules (the build enforces the first two)

1. **Heading parity.** Every heading in the English file has exactly one French heading in the same order and at the same level. Do not add, drop, merge or split headings. The build maps heading ids by position and stops on a mismatch.
2. **Structure parity.** The French file keeps everything the English one has, in the same order and with the same numbering:
   - every table, figure, image line, card directive (`{{card ID ...}}`), list and equation;
   - Table N.M and Figure N.M numbers, and cross-references (§N.M, Table N.M, Figure N.M, Chapter N, App X).
   - Copy image lines unchanged: the build switches them to the `_fr.png` figure automatically.
3. **Identifiers stay as they are.** Leave these untouched:
   - card IDs (LEOP-001, CTG-007…), telecommand and parameter names (`SYS_SET_MISSION_PHASE`, `eps.bus_voltage`), TC[s,st] / TM[s,st];
   - file names, mode names in capitals (NOMINAL, SAFE, DETUMBLE, COARSE_SUN, FINE_POINT);
   - units and numbers, including decimals. In running French text use a decimal comma (28,4 V); keep a decimal point inside identifiers and code-like strings.
4. **Card call-signs** follow the build's French set: DV (flight director), EPS/TCS, DYN, TT&C, CU, SYS, PROP. In prose, use the French console names from Table 4.2a in Ch 4.
5. **Terminology.** Use Appendix D (`chapters/23_appendix_d_glossary.md`, FR column) first, then the series glossary `sim/tools/i18n/glossary.csv`, then the card French text in `cards/*.yaml`, so the book matches the cards and figures. If a term is unsettled, choose once, use it everywhere, and list it in your report. Recurring choices already made:
   - card = **fiche** (fiche d'exploitation; fiche de contingence)
   - commissioning = **mise en service**
   - safe mode = **mode survie**
   - voice loop = **boucle vocale**
   - shift = **quart**
   - Flight Director = **directeur de vol**
   - procedure runner = **exécuteur de procédures**
   - ground station = **station sol**
   - pass = **passage**
   - housekeeping telemetry = **télémesure de servitude** (TM de servitude)
   - telecommand = **télécommande**
   - end of life = **fin de vie**
   - contingency = **contingence**
6. **French typography (European French).**
   - Narrow no-break space (U+202F) before `; : ! ?` and inside « guillemets ».
   - No-break space (U+00A0) between a number and its unit, and before %.
   - « » for quotations.
   - Capitalisation follows French rules: titles capitalise the first word only.
7. **References.** Keep reference entries in their original language and form: titles, standard numbers, URLs. Translate only connecting words ("consulté le", "chapitre"). Source lines: "Source :" plus the content translated, with file names and keys kept as they are.
8. **Register.** Clear, professional French as ESA, CNES or CSA publish it, not a word-for-word calque. Short sentences, present tense. Write *Concurrent Spacecraft Design* as *Conception concourante d'engins spatiaux* (the French edition of Book 1). The other volumes keep their English titles, with a French gloss at first use.
9. **No new content.** Translate faithfully. If the English is wrong, translate it as it stands and list the problem in your report; do not fix it silently.

## Check before you finish

For each of your files:
- the heading count and levels match the English;
- the counts of tables, figures, image lines and card directives match;
- no English sentences are left (scan for common English words);
- the typography rules hold (script it).

Run a French build of your chapters only, without touching `build_ops.py`:
- check `python3 build_ops.py --help` for an option to build selected chapters (e.g. `--only NN`);
- if there is one, build with `--lang fr` and that option, writing output only under `review/`;
- if there is not, test the heading parity with a small script that copies the build's own heading-id logic.

Write `review/FR_<ID>.md` covering: files, word counts, the checks run, terminology choices, and English problems found.
