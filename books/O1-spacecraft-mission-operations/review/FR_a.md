# FR_a — Traducteur FRa, Livre 2 : chapitres 00–04

Translator FRa, *Spacecraft Mission Operations* → *Exploitation des missions spatiales*. Brief: `FR_BRIEF.md`, plus the lead's harmonisation rulings (1)–(8), received mid-task and applied to every file below.

## Files and word counts

| File (`fr/chapters/`) | EN words | FR words |
|---|---|---|
| 00_front_matter.md | 1321 | 1479 |
| 01_design_to_operations.md | 6554 | 7561 |
| 02_flight_example.md | 9680 | 10709 |
| 03_packets_services.md | 9755 | 10718 |
| 04_operations_centre.md | 11200 | 12763 |
| **Total** | **38510** | **≈43 200** |

Scripts are in `review/FR_a_scratch/`:
- `typo_fr.py`: the typography pass. Running it a second time changes nothing.
- `check_fr.py`: the parity and typography checker.
- `rulings.py` and `sat.py`: one-off scripts that applied the lead's rulings.

The untranslated drafts, kept for comparison, are in `review/FR_a_scratch/before/`.

## Checks run

1. **Partial build.** `python3 build_ops.py --lang fr --only 00,01,02,03,04 --out review/FR_a_test.pdf --report review/FR_a_card_report.txt` builds with no heading-mismatch error (190 pages, 11 French figures). I rendered and inspected these pages:
   - the table of contents (p. 5);
   - Tableau 1.1 (p. 21);
   - Tableau 4.2 (p. 156);
   - Tableau 4.2a (p. 159).

   Headings, captions (`Tableau N.M` is picked up by the caption regex, including `4.2a`), tables, NNBSP/NBSP spacing and the French running heads all render correctly. The PNGs are in `review/FR_a_png/`.
2. **`check_fr.py`.** It compares each EN chapter with its FR file and finds no mismatch in:
   - heading count and level sequence;
   - Table/Figure caption numbers and their order;
   - image lines (copied unchanged);
   - `{{…}}` directives (`{{card-key}}` in 00);
   - HTML comments (FIG/PHOTO comments copied verbatim, in English, as STYLE_FR §11 requires);
   - `$$` maths;
   - inline-code spans (identical sets);
   - table-row count and list-item count;
   - card IDs, TC/TM tuples, § references and mnemonics (as multisets);
   - URLs.
3. **Series parity checker.** `python3 -m tools.i18n.mdparity EN FR --quiet` (from `sim/`) passes for all five files. It first caught extra digits from « 24 h sur 24 » / « 7 jours sur 7 ». These now read « jour et nuit », and the two places where the English has "24/7" keep « 24/7 ».
4. **Typography (scripted).**
   - U+202F before ; ! ? and inside « ».
   - U+00A0 before : (lead ruling 1).
   - U+00A0 between a number and its unit and before %.
   - U+202F as the thousands separator (20 000 Mo, 65 536, 849 600 042,375 s).
   - Decimal comma in prose and in reading tables. The decimal point stays in identifiers, config key=value pairs (`clock_drift_ppm_nominal 12.0`), section, clause and standard numbers, and maths.
   - No "..." and no ASCII " quotation marks.
   - Accented capitals (one « A la charge » corrected to « À la charge »).
5. **Leftover-English scan.** The only English left is: reference titles (rule 7), standard titles in the background boxes, number-log group names and file keys in Source lines (kept as keys), *Signals from Space* / *Space Situational Awareness Analysis*, and voice call signs and procedure words.

## Terminology choices

**Glossary sources.** I followed Appendix D, the series glossary, the card French titles, and the build's French labels, in that order of priority. On top of the brief's fixed list, these are the choices I made:

**Lead rulings, applied:**
- colon with U+00A0 (overrides FR_BRIEF rule 6);
- rate tier = **palier** (SAFE / LOW / HIGH stay as identifiers; the ladder itself = « échelle de débits », as in the glossary);
- ABORT = **abandon** (« critères d'abandon », « encadré d'abandon »; on-board burn abort = « abandon de la poussée »);
- routine operations = **exploitation courante** (also « phase d'exploitation courante »);
- EOSAT-1 = **le satellite**, with « engin spatial » kept for the generic notion (most of Ch 1 and Ch 4, plus generic sentences in Ch 2–3);
- *Signals from Space* (« Les signaux venus de l'espace ») at first use in each chapter where it appears.

**Voice calls (lead ruling 6).** Call signs and procedure words stay in English (« Flight », « Power and thermal, go »). The rest is translated:
- « hold, capture en cours, trente secondes »;
- « station prête », « station non prête », « porteuse perdue côté sol ».

I kept « FDIR active » as it stands.

**Console names in prose (rule 4; Table 4.2a FR):** Direction de vol, FDIR / Systèmes, Puissance et thermique, **Dynamique du vol (SCAO)**, TT&C, Opérations charge utile, Propulsion.
- In prose, "FD" = **DV**; in full = directeur de vol.
- Table 4.2a's header gives the call-sign columns as « Indicatif de fiche (édition anglaise) » / « (édition française) ».

**Other terms:**
- operations team = **équipe des opérations**; operations engineering = ingénierie des opérations; operations phase = phase d'exploitation; operations centre = centre d'opérations.
- design-to-ops hand-over = **transfert** (« passation de consignes » is kept for the shift handover).
- walk-through = **parcours (opérationnel)**, as in the Book 1 FR text; finding = **constat**.
- operability = opérabilité; observability / commandability / testability / deactivation = observabilité / commandabilité / testabilité / désactivation.
- recovery = reprise (noun); « rétablir » used as the verb.
- PUS: request = **requête**, report = rapport, acknowledgement flags = indicateurs d'acquittement.
- time-based scheduling / on-board schedule = **programmation temporelle / plan bord**.
- packet store = **magasin de paquets**; dump = vidage; playback = relecture.
- gate (rate/phase gate) = **condition**; interlock = verrouillage; criticality « normale / à précaution / critique ».
- spacecraft mode word = **mot de mode engin**; boot loader = chargeur d'amorçage; time-tagged command = télécommande datée.
- **Units:** rpm → tr/min; MB → Mo.
- clause (ECSS) = **article**; Source lines = « Source : » with file names and keys unchanged.
- generic "slew" = **basculement d'attitude**.
- Recommended background = « Lectures préalables conseillées »; Summary / Problems / References = Synthèse / Exercices / Références; Key takeaway = Point clé.
- **Card labels:** the reading rules in Ch 00 quote the French card labels **SINON**, **ATTENTE**, **SI**, « précondition GO » and **RETOUR → fiche interrompue**.
- **Card titles** in Tables 2.4 and 2.6 are the cards' own French titles (`cards/*.yaml`).

**Quotations:** the ESA quote "for his malice and craftiness" is translated (« pour sa malice et sa ruse »), and so is NASA's "dozens more experts".

**Gender note:** the epicene sentence on position titles (STYLE_FR §6) is added once, in 00 Conventions. It is not in the English source; remove it if the lead prefers strict no-new-content.

## Inconsistencies for the lead

- **Appendix D** (written by other translators) gives abort = « interruption (ABORT) » and routine operations = « opérations de routine ». Both conflict with lead rulings 3 and 4.
- **FR_BRIEF rule 6** (U+202F before :) conflicts with lead ruling 1. I followed the lead.
- **Card COM-013's French title** says « Clôture de la recette du SCAO », but the brief says commissioning = « mise en service ».
- **Cards CTG-003/CTG-029** use « Rétablissement… » while the other recovery cards use « Reprise… ».

## English problems found (translated as written, not fixed)

1. **00 Conventions:** "The book uses SI units and UK spelling" makes no sense in French. I rendered it as « et, dans son édition anglaise, l'orthographe britannique ». Please confirm or drop.
2. **Ch 3 §3.5.4 vs Ch 2 §2.12.4 / §3.5.6:** "gate open/closed" is used in opposite senses. §3.5.4 says "If a gate is open the command fails… If the gates are closed, the rate changes". §2.12.4 says the rungs "diverge when a gate closes", and §3.5.6 says "close the gate (for example, enable downlink mode)" to make the command succeed. The metaphor needs one fixed sense.
3. **Ch 2 §2.9.1:** the CubeSat Design Specification deviation is stated twice in consecutive sentences ("forbids any transmission earlier than 45 minutes…" and then "which allows no RF transmission until 45 minutes after deployment"). It reads as a duplicated sentence.
4. **Ch 2 Problem 3:** the number log's 95.5 % imaging break-even disagrees with the chapter's own figures, which give ≈92 % (22.2 W margin ÷ 24.1 W extra). The problem asks the reader to explain the difference, so this may be intentional.
5. **Ch 4 reference 14** (*Concurrent Spacecraft Design*, Ch 17) is never cited by number in the text.
6. **Ch 4:** a `---` rule sits directly against `## 4.4 Authority`, with no blank line. Copied unchanged.
