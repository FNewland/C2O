# S3 — Independent review and integration

Reviewer pass, 1–3 December 2026. The reviewer did not draft any chapter. Edits were made only inside
`books/S3-spacecraft-power-systems/`; nothing in `sim/`, `tools/`, `books/kit/` or other volumes was changed, and no
git commit was made by the reviewer. Reviewer scripts used for the scans (numbers, cross-references, style) were kept
outside the repository; the independent recomputations are in `analysis/R_review_checks.py`.

## 1. Scripts rerun

Every script was run from a clean shell (`env -i`, working directory outside the repository, `MPLBACKEND=Agg`):
60 analysis scripts (`00_baseline_check.py`, `ch01_*` … `ch15_*`, `A_`, `B_`, `C_`) and 57 figure scripts.

- **Result: all pass, twice** (before and after the review edits), 118 scripts including `R_review_checks.py`.
- Output is deterministic: every file in `analysis/out/` is byte-identical between runs except the timestamp in
  `00_baseline.json`.
- **Writes outside the volume: none.** Checked with a marker file and `find -newer` over the repository, `sim/` and
  `tools/`. The scripts that import `sim/tools/power_budget.py` read from `sim/` but write only to `analysis/out/`.
- Note: `ch06_cell_fit.py` and `ch14_acceptance.py` read the NASA PCoE battery data from `/tmp/pcoe` (downloaded
  outside the repository, path overridable). They run here because the data are present; on a fresh machine the
  data must be downloaded first (open item O-3).

## 2. Numbers

**Scripted cross-check.** For every row of `analysis/NUMBERS_ch01–15.md` each numeric token (879 tokens) was searched
for in the corresponding chapter, allowing for rounding, percentage/fraction and unit scaling; every row labelled C
was searched for in that chapter's `analysis/out/` files.

- 878 of 879 tokens appear in the text; the one remaining (N10.16, 2949 W) is stated in the text as "nearly 3 kW",
  which is correct.
- 20 C-labelled tokens were not found literally in the script output. All were checked by hand: unit changes
  (mΩ/m vs Ω/m, N10.8–N10.9), values formed from script output by one arithmetic step (N10.16, N10.23, N10.27,
  N6.6, N11.12) or a derived fit (N9.5). None is a mismatch.

**Every number in the text against the logs.** 1 924 numbers with two or more decimals in chapters 1–15 were traced to
the chapter's NUMBERS file, its script output, the configuration, the baseline or the extensions; 24 were not traced
automatically and were checked by hand (inputs such as 0.9833 AU or kT/q, cross-chapter values such as K_EOL or the
36.12 V buck minimum, and problem arithmetic). No mismatch was found.

**Chapter summaries.** All 343 numeric tokens in the 15 chapter summaries trace to NUMBERS or script output.

**Mismatches fixed:** none required in numbers. One definitional error that leaves the numbers unchanged was fixed:
Chapter 9 defined the switching transition time "per edge pair" while its formula (and the script) counts it per
edge; text, problem 9.2 and the script comment now say "per edge" (see section 8).

## 3. Independent recomputations

`analysis/R_review_checks.py` (output `analysis/out/R_review_checks.json`) recomputes 23 results by routes different
from the authors'. All agree within the rounding of the text.

| Result | Reviewer's route | Reviewer | Book |
|---|---|---|---|
| Orbit period | Kepler from mean motion | 94.488 min | 94.49 min |
| J2 node rate | secular formula in SI | 0.9872 °/d | 0.9872 °/d |
| Eclipse fraction, β −30.66° / −20.6° | sampled shadow test over the orbit (not the arccos formula) | 0.3576 / 0.3698 | 0.358 / 0.370 |
| K_BOL | product of configuration factors | 291.21 W/m² | 291.2 W/m² |
| Orbit-average generation BOL / EOL worst β, BOL longest eclipse | numerical face-by-face projection (not the closed form) | 49.78 / 45.67 / 52.00 W | 49.8 / 45.7 / 52.0 W |
| Tumbling LEOP generation | Monte Carlo over 400 000 random attitudes (not Cauchy A/4) | 9.25 W | 9.26 W |
| Cell fill factor | datasheet points directly | 0.8675 | 0.868 |
| Eclipse energy | P t | 13.32 Wh | 13.3 Wh |
| NMC cycle life; DoD for 16 700 cycles | forward and inverted power law | 27 271; 17.32 % | ≈27 300; 17.32 % |
| Cycles per year | year/period | 5566 | 5566 |
| 7S full charge; SoC at UV flag | limiting case; linear OCV | 29.4 V; 45.83 % | 29.4 V; 45.8 % |
| Hard short current and battery dissipation | Thévenin | 96.0 A; 2949 W | 96.0 A; ≈3 kW |
| LC resonance | 1/(2π√LC) | 23.2 kHz | 23.2 kHz |
| Buck switch-current fundamental | FFT of the pulse train (not the sinc series) | 0.914 A (D = 0.183) | 0.913 A (D = 0.1827) |
| AWG 26 resistance | geometric AWG series | 0.1339 Ω/m | 0.1339 Ω/m |
| Compounded ageing | limiting case | 0.9197 | 0.9197 |
| One wing string lost | tracked-wing term | 8.02 W | 8.0 W |

Dimensional and limiting-case checks were also made on every display equation of chapters 1–15 and Appendix A
(about 80): eclipse threshold β* = arcsin(R/a) = 68.1°; zenith-face average cos β/π; temperature coefficient sum
−0.00197 /K; heater authority 8 W/0.30 W/K = 26.7 K; cold-string, buck, boost, ripple, input-capacitor and IV
translation formulas. No error other than the switching-loss definition.

## 4. Consistency

- **EOSAT-1 values against `sim/configs/eosat1/` and the series baseline.** Scanned with patterns for the bus
  protection ladder (28.4/27.7/26.1/25.9 V, per-line shed levels), bus cap 33.4 V, over-current trips, eclipse
  duration, nominal load 22.9 W, K_BOL/K_EOL, worst β, wet mass 12.40 kg, altitude, heater power, period. All agree
  with `simulation.yaml`, `eps.yaml`, `orbit.yaml`, `tcs.yaml` and the baseline (3-year design life, 513 km with the
  mean-motion note). Worst β appears as −30.7° in prose and −30.66° in calculations: consistent rounding.
- **Assumption and extension IDs.** EXT-S3-01 to -10 are used consistently; EXT-S3-09 and -10, previously defined only
  in `analysis/EXTENSIONS_ch05.md`, are now in `EOSAT1_EXTENSIONS.md`. The earlier conflict over EXT-S3-09 (−6.0 vs
  −6.2 mV/K) is resolved in all scripts (−6.0 mV/K for Voc, −6.2 mV/K for Vmp, which is EXT-S3-02).
- **Cross-references.** Chapter, section, figure, table and appendix references were checked by script. Fixed:
  - Figure numbering out of order of first reference in chapters 1, 3, 4, 5, 6 and 8. Figures renumbered (1.2↔1.3;
    3.2→3.4, 3.4→3.2; 4.2→4.4, 4.3→4.2, 4.4→4.3; 5.3↔5.4; 6.2↔6.3), with PNG files, figure scripts, script
    docstrings and PLAN.md file names renamed to match; Chapter 8 text reordered so 8.2 is cited before 8.3. All 57
    figures regenerated; every referenced figure file exists.
  - Chapters 1 and 3 sent the reader to "Chapter 15" for verification; corrected to Chapter 14.
  - Chapter 3 said Chapters 5 and 9 use a 500 Ω shunt; only the Chapter 9 converter model does (Chapter 5 uses
    1 × 10⁵ Ω cm², like Chapter 3). Corrected.
  - Chapter 13's battery equation uses charge-positive current, opposite to Chapter 6; the sign change is now stated.
  - Summary tables in chapters 5–8 and the two Appendix D tables had no caption; captions added (Tables 5.4, 6.3, 7.3,
    8.4, D.1, D.2). Chapter titles 5–8 changed from title case to sentence case to match the other chapters.
  - "Table 1.06-1" (GSFC-STD-1000), "Table 8.4" (D1) and "Table 17.6" (O1) are external tables, correctly attributed.
- **No equation numbers** are used in the volume, so there are no equation cross-references to check.

## 5. Findings register

Appendix E's register (previously DR-1 … DR-26) now uses the final identifiers **S3-DR-01 to S3-DR-26**, and every
provisional label in the chapters (F1–F12, C9-2, C9-3, C10-1/2/4, C11-1…5, C12-3, DR-n) was replaced by the final ID.
The Chapter 11 FMECA failure modes F01–F17 are a separate list and were left alone. Pointers to drafting logs
("finding F1 of EOSAT1_EXTENSIONS.md", "CHANGES_ch08.md") now point to Appendix E.

- Findings discussed in the text without an ID were tagged: S3-DR-04 and -09 (Ch. 7), -08 (Ch. 5 heading), -10
  (Ch. 4), -11 (Ch. 8), -12 (Ch. 1, 10), -13, -14 (Ch. 10), -15, -16 (Ch. 5, 9), -17 (Ch. 6, 7), -18, -19, -20, -21
  (Ch. 11), -20 (Ch. 9), -22 (Ch. 12).
- Text ↔ register: every S3-DR-nn in the register is cited in at least one chapter, and every ID cited exists. The
  "Chapters" column of Table E.1 was updated to the union of the drafted column and the chapters that now cite each ID.
- Duplicates: none left; the register had already merged the colliding provisional labels (ch07 F10 into S3-DR-09,
  F8b into S3-DR-08, ch06 F9 into S3-DR-17, C11-1 into S3-DR-01, ch01 F8 into S3-DR-12).
- The resolved note about "Chapter 15" verification references was removed from §E.3; the front matter now says the
  chapters cite each finding by its register number.

## 6. Merged files and plan

- `NUMBERS.md` ← `analysis/NUMBERS_ch01–15.md` and `NUMBERS_appendices.md` (by chapter);
  `CHANGES.md` ← `analysis/CHANGES_ch01–15.md` and `CHANGES_appendices.md`;
  `EOSAT1_EXTENSIONS.md` ← `analysis/EXTENSIONS_ch02–15.md`. Headings demoted; each merged block is preceded by a note
  that provisional finding labels map through Table E.1 and that figure numbers in early logs predate the
  renumbering. Per-chapter files left in place.
- `SOURCES_ch*.md`: none exist (every chapter log records "no new references"); stated in SOURCES.md.
- `PLAN.md`: new section "Volume as written" with the chapter and appendix list, section, figure and table numbers,
  word counts and 13 deviations from the pass-0 plan (Appendix E added, script naming, figure renumbering, data
  substitutions in Figures 2.1 and 4.1, worked-example changes, five-option trade, tools not built, provisional answer
  to open question 1, EXT-S3-09/10). The pass-0 chapter plan is kept as the record of intent.

## 7. Sources

- Every [Key] cited in the chapters is in SOURCES.md. One source used in the back matter had no entry: **Peters2023**
  (AI-use logos). Verified by WebFetch (author, year, licence wording) and added.
- Entries checked only against a listing or page title were re-verified by WebFetch on 2026-12-01: all 18 ECSS
  standards and handbooks against the ecss.nl long list (identifier, title, date all match), ECSS-course-E20 (PDF
  fetched), ASTM-E490-NREL (page and data files), AE9AP9 (page). Marked verified in the "Checked" column.
- Nothing was marked unverified or RECHECK, so **no citation was removed or replaced**.
- Closed sources: Patel2005 is cited in Chapter 9 as further reading only, with no content drawn from it; SMAD and
  Green2023 are listed but not cited.

## 8. House style

Scripted scan of all chapters (body text outside headings, captions, tables, code and display maths): reversal frames,
", not …" emphasis, label-colon reveals, announced counts, summary closers, "Think about it", the stock-word list and
em-dash density.

- Hits found and fixed: 5 — one summary closer ("This is what makes LEO batteries…", Ch. 6), one stock word
  ("genuine alternatives", Ch. 8), two "not … but" constructions (Ch. 5, 12), one "Both … and both" repetition
  introduced while tagging findings (Ch. 11).
- Hits kept, with reason: "robust" inside a quoted bad requirement that students are asked to rewrite (Ch. 1);
  "Three things…", "Three consequences…", "Three points determine the fit", "Two effects work in opposite directions"
  are each followed by the numbered items or the explanation they count.
- Em dashes in body text: 0.02 per 1 000 words (target about 1); the drafts already avoided them.
- UK spelling: "toward" → "towards" throughout; remaining US forms are proper names (NASA centres, Launch Services
  Program, GNU General Public License).
- Figure and table captions: all figures have `**Figure N.M** —` captions directly under the image; all tables now
  have `**Table N.M** —` captions directly above; source lines use `*[Source: …]*`.

## 9. Technical corrections (subject review)

- Chapter 9, switching loss: transition time redefined per edge so that the text, formula and script agree; numbers
  unchanged (the formula always counted two edges of 20 ns each).
- Chapter 3: wrong statement about Chapter 5's shunt resistance corrected (above).
- Chapter 13: current sign convention stated against Chapter 6.
- All problems in all 15 chapters have answers (checked by script: 8, 8, 7, 7, 8, 8, 8, 7, 8, 8, 8, 9, 6, 8, 6).
- Front matter (How to use, EOSAT-1, numbers, findings, conventions, C2O tools) and back matter (About, Licence,
  Acknowledgement of generative AI, Colophon) exist and agree with the chapters (26 findings, 15 chapters,
  appendices A–E, tools described as planned). Appendices A–E exist; Appendix A's equations match Chapters 2, 3, 9,
  12 and 15.

## 10. Summary

| Check | Result |
|---|---|
| Scripts rerun | 118 of 118 pass (60 analysis, 57 figure, 1 reviewer); no writes outside the volume |
| Numbers checked | 879 NUMBERS tokens, 1 924 text numbers, 343 summary numbers; 0 numerical mismatches |
| Independent recomputations | 23, all agree |
| Sources | 1 added (Peters2023), 21 upgraded from listing-only to fetched and verified, 0 removed |
| Style hits | 5 fixed, 5 kept with reason; UK spelling fixes; 6 table captions added |
| Technical corrections | switching-loss definition (Ch. 9), shunt statement (Ch. 3), sign convention (Ch. 13), two wrong chapter references (Ch. 1, 3), figure order (6 chapters) |
| Findings | 26 final IDs S3-DR-01…26 applied in all chapters; text and register agree |

## 11. Open items for the author

- O-1. Rule on the 26 findings in Appendix E, especially the three rated high (S3-DR-01 shorted cell, S3-DR-13 no
  protection upstream of the line limiters, S3-DR-19 AOCS line shed before AOCS safe mode), and on PLAN open
  questions 1–8.
- O-2. Summary format differs: chapters 1–8 end with a "Chapter N in brief" table, chapters 9–15 with bullet lists.
  Problem numbering also differs (1, 2 … in chapters 1–8; 9.1, 9.2 … in 9–15). Choose one style; the reviewer did not
  convert, to avoid breaking in-text problem references.
- O-3. The PCoE battery data used by `ch06_cell_fit.py` and `ch14_acceptance.py` live outside the repository
  (`/tmp/pcoe`); add a download note or script so a reader can reproduce Chapters 6 and 14.
- O-4. EXT-S3-01/02/09 rest on the NASA SoA table and typical coefficients; a public 3G30-Advanced datasheet with
  temperature coefficients and cell area is still "to find" (SOURCES §E).
- O-5. Solar-proton fluence (D3) is still missing from Chapter 4; S3-DR-10 depends on it.
- O-6. Tools `eps_sizing`, `battery_cycling` and `powerbal` are not built; Appendix C's cases stay open.
- O-7. The per-chapter logs in `analysis/` still use provisional finding labels and pre-renumbering figure numbers;
  the merged copies carry a mapping note.
