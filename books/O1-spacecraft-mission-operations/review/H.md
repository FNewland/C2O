# H — Finishing Book 2: French harmonisation, English fixes, build, QA

Agent H, 29 Nov 2026. Inputs: `FR_BRIEF.md`, `review/FR_a.md` … `FR_e.md`, and the lead's task list (A–E). Nothing is committed.

Before any change, a snapshot of `fr/`, `chapters/`, `cards/`, `build_ops.py` and `online/` was taken. It is outside the repository, in `/tmp/H/backup/`.

## 1. What changed

### A. French harmonisation

**A.1 One script for everything: `scripts/fr_typo.py` (new).** It is adapted from `review/FR_a_scratch/typo_fr.py` and applies typography and then terms. It is idempotent: `python3 scripts/fr_typo.py --check` reports 0 lines.

- **What it covers:**
  - `fr/chapters/*.md`;
  - `online/appendix_b_tm_fdir_fr.md`;
  - the `fr:` values of `cards/*.yaml` (the English values were verified unchanged after parsing);
  - the French string literals of `build_ops.py`.
- **Usage:**
  - `python3 scripts/fr_typo.py` processes the whole French book;
  - `--check` reports without writing;
  - `FILE.md …` processes the given files only.
- **Typography:**
  - U+00A0 before `:`;
  - U+202F before `; ! ?` and inside « »;
  - U+00A0 between a number and its unit, and before %;
  - U+202F thousands separator;
  - decimal comma when a number is followed by a unit or % (identifiers, clause and section numbers, versions and maths keep the point);
  - straight double quotes become « ».
- **Protected spans:** code, comments, maths, directives, URLs, link targets and image lines are not touched.
- **What it fixed:** about 1 050 colons that FRb–FRe had set with U+202F, and about 2 500 card lines (mostly ` ;` / ` :` / number–unit spacing). The FRc references and Source lines with straight quotes now use « ».
- **App B:** `scripts/gen_appendix_b.py --lang fr` now runs the same pass on its output, and the load-shed command argument "stage" is now « niveau ». The App B French file was regenerated, and a second regeneration is byte-identical to it.

**A.2 Terms.** The table in §2 gives each term's chosen form and the grep proof. Main changes:

- **abort → « abandon »**, with box « encadré d'abandon »:
  - Ch 5, 7, 9, 13, 14, 16, 17, 18, 19 and App D. In App D the row « interruption (ABORT) » became « abandon (ABORT) » and moved to its alphabetical place.
  - Ch 7 Table 7.3 now reads « Abandonner / état « abandonnée » / « ABANDON : … » ».
  - The § 9.5.3 heading now reads « Verrouillages et abandons ».
- **routine operations → « exploitation courante »:**
  - Ch 1, 3–5, 7, 8, 10, 12, 13, 15, 16, 17, 22, App D (row re-sorted), card LEOP-006.
  - Ch 16's title is now « Exploitation courante ».
  - Verb agreement was fixed by hand in 15 sentences.
- **Rate ladder:**
  - The rung or tier of the rate ladder is « palier »; FRc and FRd had written « échelon » in Ch 10, 11, 12, 14, 15, 16 and at § 17.4.
  - « échelon » is kept only for the protection / escalation ladder (Ch 13, Ch 17 Table 17.6).
  - « échelle de débits » is used throughout, following the main glossary.
  - Load-shed stage is « niveau de délestage » (FRe had « palier »).
  - One wrong conversion was caught and reverted: Ch 15 « échelon de charge » (load step).
- **commissioning → « mise en service »:**
  - COM-013 title: « Clôture de la mise en service du SCAO et déclaration NOMINAL ». This also changed COM-011's next-card title, the revision notes of COM-011, COM-013 and LEOP-007, the family key in `build_ops.py`, Ch 12 and the App D gloss.
- **Recovery card titles → « Reprise… »**, the majority form (8 of 10):
  - CTG-003 « Reprise après perte de liaison TTC »;
  - CTG-029 « Reprise après défaillance d'un gyromètre »;
  - CTG-020 step « Reprise locale »;
  - COM-005 IF line.
  - The noun "recovery" in chapter prose is now « reprise » everywhere: 30 places, all checked against the English as "recovery", with gender agreement fixed.
  - « rétablir / rétablissement » stays only for restoring loads or links (EN "restore"), in cards and App B.
- **card = « fiche »:** App C « fiche de procédure » (the screen says « Carte de procédure », see §5); Ch 6 « encart de synthèse » for a UI widget.
- **Trigger box:** « encadré de déclenchement ».
- **Mission Manager:** « responsable de mission » (FRd's « chef de mission » in Ch 17 and 19, and card EOL-002).
- **Sun-safe mode:** « mode survie au Soleil ».
- **detumbling:** « amortissement » (« détumbling » removed from EMG-005 and COM-005).
- **Console names follow Table 4.2a:** « console FDIR / Systèmes », « console Puissance et thermique », « console Dynamique du vol (SCAO) » (Ch 4, 9, 17, 18, 19). App C keeps the screen label « Dynamique du vol (FDYN) ».
- **EOSAT-1 / engin spatial:**
  - All 187 remaining « engin(s) spatial/aux » were reviewed.
  - They are the generic notion, the Book 1 title *Conception concourante d'engins spatiaux*, or ECSS paraphrase.
  - None refers to EOSAT-1.
- **Flight Director:**
  - In prose: « directeur de vol » / DV.
  - The card sign-off label `L["fr"]["fd"]` was « Direction de vol », the console name, and is now « Directeur de vol », the person who signs.
- **Voice call signs and procedure words** were left in English, as the translators had them.

**A.3 Ch 0.**
- The gender-neutral note is kept.
- French: « Le livre utilise les unités SI ; l'édition française suit les conventions typographiques du français européen. »
- English: "UK spelling" → "British/Canadian spelling".

**A.4 ISED/ISDE quotations.** The official French text was fetched directly from ised-isde.canada.ca: SMSE-009-26 at `/fr/node/2486`, and CNL N2 at `/fr/node/1372`.

- **Ch 19 § 19.4.1** now quotes Décision D10 verbatim: « Tous les titulaires canadiens de licences de satellites non géostationnaires en orbite LEO seront obligés d'éliminer les satellites en question par une rentrée dans l'atmosphère terrestre aussi rapidement que possible, mais dans un délai maximal de cinq ans, après la fin de leur vie utile. »
- **Condition of licence § 15** is quoted verbatim: les satellites … « doivent procéder à une rentrée contrôlée dès que possible ».
- **The English quotations were checked** against the English pages and match. Ch 7 has no ISED quotation.
- **No AUTHOR placeholder was needed.** See §5 for one consequence of the official wording.

### B. English fixes (each mirrored in French)

| Item | Fix |
|---|---|
| Cooler time to set-point | Ch 16 § 16.4.2 now says "about six and a half minutes … switches it on at least ten minutes before the window". This matches Ch 15 (6.5 min) and the cards: NOM-002 has `payload.fpa_ready` ≈ 6.5 min and a ≥ 10 min lead; COM-010 says it settles in ≈ 10 min. |
| Ch 19 Table 19.1 EMG-001 battery temperature | "outside 0 to 45 °C", as on the card. |
| Ch 19 § 19.5.2 | "about 16 % … 4.2 years is 16 % below the five-year limit". |
| Ch 17 § 17.1.3 | Reworded: "its last column names the card family that goes with each level". No column was added. |
| Ch 18 Table 18.1 CTG-007 | Title "Reaction Wheel Anomaly", exactly as on the card. The stuck-wheel merger is still stated in the CTG-026 row and § 18.8. |
| Slant range at the 5° mask | Recomputed (see the note below the table). Ch 14 and Ch 16 keep 2111 km; Ch 9 § 9.3.1 now reads "to about 2100 km at the mask". |
| MCR clash | The review is spelled out ("mission close-out review"; table row "Mission close-out"); MCR now means only main control room. I did not invent "MCOR" because ECSS-M-ST-10C's own acronym for the review is MCR. |
| Ch 13 Recommended background | GSFC rule 1.43 added. |
| "Rev 14.1" | Now "Rev. 14.1" in Ch 2 and Ch 14. NASA SEH "Rev 2" is the document's own designation and was left as it is. |
| Ch 2 § 2.9.1 | The duplicated 45-minute clause was removed; the sentence now ends "a deviation from CubeSat Design Specification Rev. 14.1." |
| Gate sense | § 3.5.4 and § 3.5.6 now use open = condition met, closed = command refused, as § 2.12.4 and § 3.4 do. In French, « condition remplie / non remplie » replaces « ouverte / fermée ». |
| Ch 4 ref. 14 | Now cited after the list of ground-segment functions (§ 4.1). |
| App C Table C.2 | "Flight Dynamics (FDYN)". |
| Ch 2 Problem 3 | Left as it is (deliberate). |

**Slant range at the 5° mask.** Two calculations give two values:
- `scripts/D3_calc.py` (propagator, Svalbard 85° pass) gives 2133 km. The latitude and altitude of that real pass make it larger.
- `scripts/D4_calc.py` (nominal circular orbit, spherical Earth) gives 2111 km. The link budget, Ch 14 and Ch 16 use this one.

I kept 2111 km as the single value. Ch 9's specific pass now says "about 2100 km", which is true of both. If you would rather print 2133 km in Ch 9, note that the reader will then see two values.

### C. Build (`build_ops.py`)

- **IF NOT** now prints « SI NON »; ELSE stays « SINON ». The French prose that quotes the label was updated (Ch 0, Ch 7 ×9, App C ×2).
- **The French table of contents now lists A.x–D.x sections,** like the English one: it shows C.1–C.10, the only appendix with level-2 numbered sections.
- **Card IDs no longer break in Markdown tables:**
  - `_nobreak_ids()` wraps IDs in `<span class="nbid">` with `white-space: nowrap`, at render time only, skipping `<code>`.
  - Checked on Tableau 14.1 (p. 501): "LEOP-001" stays on one line.
- **App A French Format column:** « double page » may now wrap onto two lines (`td.fmt`, 0.42 in) instead of being nowrap, so the Title column is as wide as in the English edition (compare `review/H_png/fr_p848.png` with `en_catA.png`).
- **Figure count:** `_prefer_fr_figures` no longer counts rendered maths (`figures/_math/m_*.svg`). Those were the "54 English fallback" in the earlier logs.

## 2. Terminology table (single chosen form + grep proof)

The counts were taken on the final sources: `fr/chapters/*.md` with HTML comments removed, plus `online/appendix_b_tm_fdir_fr.md`, then separately the card `fr:` fields.

| English | Chosen French form | Uses (chapters+App B / cards) | Stray variants searched | Hits |
|---|---|---|---|---|
| abort | abandon; encadré d'abandon; critères d'abandon; card label ABANDON | 45 / 44 | `interruption (ABORT)`, `encadré/case d'interruption`, `critères/règles d'interruption`, `INTERRUPTION` | 0 / 0 |
| routine operations | exploitation courante | 70 / 0 | `opérations de routine`, `opérations courantes` | 0 / 0 |
| rate tier / rate-ladder rung | palier | 137 / 21 | `échelon de routine/survie/débit`, `échelon haut`, `palier de délestage` | 0 / 0 |
| rate ladder | échelle de débits | 22 / 0 | `échelle des débits` | 0 / 0 |
| protection / escalation ladder rung | échelon | 11 / 0 | — | — |
| load-shed stage | niveau de délestage | 16 / 4 | `palier(s) de délestage` | 0 / 0 |
| commissioning | mise en service | 155 / 12 | `recette`, `recetter` | 1 / 0 (see note) |
| recovery (noun; card titles) | reprise; « Reprise après… » | 117 / 31 | `Rétablissement après`; `rétablissement` | 0 / 0 titles (see note) |
| card | fiche | 964 / 82 | `carte de procédure`, `carte d'exploitation`, `carte de synthèse` | 0 / 0 |
| Flight Director | directeur de vol (DV) | 352 / 94 | `chef de vol` | 0 / 0 |
| Mission Manager | responsable de mission | 23 / 2 | `chef de mission` | 0 / 0 |
| safe mode | mode survie | 131 / 4 | `mode de survie`, `mode sécurité`, `mode sans échec` | 0 / 0 |
| IF NOT (card label) | SI NON (ELSE = SINON) | 11 / — | `ligne SINON`, `réponse SINON`, `« SINON` | 0 |
| trigger box | encadré de déclenchement | 3 / 0 | `case(s) de déclenchement`, `case déclencheur` | 0 / 0 |
| Systems console | console FDIR / Systèmes | 39 / 0 | `console Systèmes` | 0 / 0 |
| Power & Thermal console | Puissance et thermique | 45 / 0 | `console Puissance` (alone) | 0 / 0 |
| Flight Dynamics console | Dynamique du vol (SCAO); App C screen label (FDYN) | 24 / 0 | `console Dynamique du vol` without the parenthesis | 0 / 0 |
| EOSAT-1 | le satellite | 372 / 20 | `l'engin spatial EOSAT…` | 0 / 0 |
| spacecraft (generic) | engin spatial | 187 / 0 | — (all reviewed) | — |
| voice loop | boucle vocale | 34 / 1 | `boucle phonique` | 0 / 0 |
| ground station | station sol | 57 / 2 | `station au sol` | 0 / 0 |
| housekeeping TM | télémesure de servitude | 189 / 13 | `télémesure d'entretien` | 0 / 0 |
| detumbling | amortissement (des vitesses angulaires) | — | `détumbling` | 0 / 0 |

Notes on the remaining hits:
- **`recette`:** the 1 remaining hit is Ch 6 « plages de qualification et de recette » (EN "acceptance ranges"), which is correct French.
- **`rétablissement`:** the cards keep 10 uses that translate "restore" (e.g. CTG-023 « Chaque rétablissement maintient le bus… »), and App B has one, « rétablissement des communications ». These are not "recovery".
- **`directrice de vol`:** appears once, in the App D epicene entry « DV — directeur ou directrice de vol ».

The full PDF text was also scanned. « interruption (ABORT) », « opérations de routine », « échelle des débits », « Rétablissement après », « carte de procédure », « chef de mission », "UK" and « orthographe britannique » all give 0 hits. « SINON » appears 31 times, all as the ELSE label on cards.

## 3. Build results

| | EN | FR |
|---|---|---|
| `python3 build_ops.py [--lang fr]` | 832 pages, 73 cards | 894 pages, 73 cards |
| `--print` | 832 pages (`Spacecraft_Mission_Operations_print.pdf`) | 894 pages (`…_FR_print.pdf`) |
| Heading remap | — | passed (no mismatch); `mdparity` PARITY OK on all 25 chapter pairs |
| Card report | 73 lines, all "starts p.N (verso), steps p.N+1" or "quick card … content x of y in"; no problem lines | same, 0 problem lines (normal and print) |
| Fit rules applied | CTG-007 console notes dropped; NOM-014 tight steps | 26 cards (29 rules: console notes dropped / tight steps / EMG-001 tight brief), the same pattern as FR_c/FR_d reported; no card overflows |
| Figures | — | **41 French, 0 English fallback**: every figure has its `_fr.png` and uses it |

`mdparity` failed before my changes on Ch 16 and Ch 19, because « une vingtaine » and « une quinzaine » replaced the digits 20 and 15. Both now use digits, and every chapter pair passes.

## 4. Checks

**Text past margins.** Checked with `/tmp/H/qa/qa_ops.py`, adapted from `qa_pdf.py`. It reads the card pages from the card report and skips them, because their margins are 0.70 in. Results:
- text past the 0.86 in margins on non-card pages: 0 in EN, FR, and FR print;
- images past the margins: 0.

**Empty pages.**
- FR: 35 near-blank pages, EN: 38.
- All are « NOTES » pages except page 1, which is the full-bleed cover image.

**English left in the French PDF.** Checked with `/tmp/H/qa/en_scan.py`, a per-sentence stop-word ratio.
- 28 hits. All are reference titles, URLs, the CC BY-NC-SA logo credit, or number-log group keys (rule 7).
- One English Source fragment was fixed: Ch 10 "2026 edition, Chapter 11" → « édition 2026, chapitre 11 ».

**French pages inspected** (PNGs in `review/H_png/`):
- p. 1 cover, p. 3 credits, p. 5 and p. 10 TOC (C.1–C.10 now listed);
- p. 19 card reading rules (SI NON);
- p. 163 Tableau 4.2a;
- p. 296–297 Ch 7 tables;
- p. 501 Tableau 14.1 (no ID breaks);
- p. 641 NOM-003 card (SI NON and SINON distinct; ATTENTION; sign-off line);
- p. 692 Tableau 17.1, p. 738 Tableau 18.1, p. 797 Tableau 19.1;
- p. 813 § 19.4.1 with the official ISDE quotation;
- p. 819 Figure 19.1 (French figure);
- p. 848 App A catalogue, p. 882 App D;
- p. 894 back cover.

Nothing wrong was seen apart from the points in §5.

**Moodle manifest.** `cd design/moodle/course && C2O_MANIFEST_DRY=1 python3 manifest.py` printed "16 sections, 148 items, 63 MB of files" with no WARNING. The French Book 2 warning (manifest.py l. 234) is gone, because `design/docs/pdf/Spacecraft_Mission_Operations_FR.pdf` now exists.

## 5. Left for the author

1. **ISDE wording versus § 19.4.1's "two points need care".** The French D10 says « éliminer … par une rentrée dans l'atmosphère terrestre », not "de-orbit". So the contrast the English draws between "de-orbit" (D10) and "controlled re-entry" (licence § 15) is weaker in the official French. The French paragraph now says D10 « parle d'élimination par une rentrée dans l'atmosphère (« de-orbit » dans la version anglaise) ». Please check you are happy with the argument in both languages. The French reference list still cites the `/en/` ISED pages (rule 7); you may prefer the `/fr/` URLs.
2. **Slant range:** see §1 B. Ch 9 says "about 2100 km"; the nominal value is 2111 km.
3. **MCR:** spelled out rather than renamed. Say if you want an acronym.
4. **Simulator UI French catalogue** (`sim/…/i18n/fr.json`), not changed:
   - The procedure panel is « Carte de procédure », while the book now says « fiche de procédure ».
   - The Start button shows « Début » (FRe item 2).
   - Changing the label to « Fiche de procédure » would make the screen match App C.
5. **Simulator French overlay** (`sim/configs/eosat1/i18n/fr/db.yaml`) still says « recette » in about three entries. App B gets « mis en service » through `fr_typo.py`, but the overlay itself should be corrected.
6. **English Ch 4:** it still calls the console "Flight Dynamics (AOCS)" everywhere, as the book's convention. Only App C Table C.2 now uses the screen label (FDYN), as asked.
7. **Ch 0 epicene sentence:** it was added by FRa and is not in the English. It is kept, as you ruled.
8. **Points from the translator reports that were outside this task and not fixed:**
   - FRb: Ch 6 Table 6.11 comes before Table 6.10; Ch 6 Figure 6.2 has no image line; Ch 7 Problem 3(d) cites NOM-014 for passivation (it should be EOL-001); Ch 8 Summary "FD products"; Ch 8 § 8.4.3 "centred three minutes before".
   - FRc: Tableau 12.2's caption is stranded at the foot of a page.
   - FRe: the back cover says "seventy-three procedures", but 3 of the 73 are retired pointers.
   - Book 1 has the same licence-text omission and the same « IA assistée » wording.
9. **Apostrophes and maths:**
   - The chapters use the straight apostrophe ('), while the build strings use ’. This was not harmonised.
   - Equations keep decimal points (FRd §5.1).

## 6. Files

**Modified:**
- `build_ops.py`;
- `cards/*.yaml` (fr: values only);
- `chapters/00, 02, 03, 04, 09, 12, 13, 14, 16, 17, 18, 19, 22`;
- `fr/chapters/*.md`;
- `online/appendix_b_tm_fdir_fr.md` (regenerated);
- `scripts/gen_appendix_b.py`;
- PDFs in `design/docs/pdf/`: EN, FR, EN print, FR print.

**New:**
- `scripts/fr_typo.py`;
- `review/H.md`;
- `review/H_png/`.

**Scratch, outside the repository:** `/tmp/H/` (QA scripts, logs, backup).
