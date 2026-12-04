# D2 — Integrating review

Reviewer and integrating editor's log for *Space Systems Engineering Through the Lifecycle*, 1 December 2026.
The reviewer did not draft any chapter. Edits were made only inside `books/D2-space-systems-engineering/`; nothing
in `sim/`, `tools/`, `books/kit/` or another volume was changed, and nothing was committed. A copy of the volume as
received was kept outside the repository for diffing during the review.

Skills loaded: `anthropic-skills:systems-engineering`, `anthropic-skills:aerospace-finalyear-space-uk`.

## 1. Scripts rerun

Every script was run from a clean shell (`env -i`, `MPLBACKEND=Agg`, working directory the script's own folder),
twice: once at the start and once after all edits. A marker file was used to list every file written anywhere in
the repository during each run.

| Group | Scripts | Result |
|---|---|---|
| Analysis | `00_baseline_check`, `ch01_schedule`, `ch02_requirements_metrics`, `ch02_dv_trace`, `ch02_power_allocation`, `ch03_tailoring`, `ch04_exchange_audit`, `ch04_sysml_rollup`, `ch05_interfaces`, `ch06_change_impact`, `ch07_margins`, `ch08_disposal_trade`, `ch09_reviews`, `ch10_risk_reserve`, `ch11_cpm`, `ch12_readiness`, `ch13_verification`, `ch14_operations_eol`, `ch15_tailoring`, `ch16_lessons`, `appA_datapack` (21) | all exit 0, both runs |
| Figures | `figures/scripts/fig_d2_*.py` (42) | all exit 0, both runs; all 42 PNGs regenerated in `figures/out/` |

- **Writes outside the volume.** None by D2 scripts. The scripts that call `sim/tools/power_budget.py` read its
  stdout; `ch13_verification.py` redirects `procedure_audit.py`'s report into a temporary directory; the scripts
  that call `00_baseline_check.py` write their scratch JSON inside `analysis/` and delete it. The only files
  written outside the volume during the runs belonged to other volumes' agents working at the same time (P2, S3,
  V2, L2); `sim/`, `books/kit/` and `tools/` were unmodified (`git status` clean). No script needed changing.
- **Logged outputs.** `ch05_interfaces.log`, `ch06_change_impact.log`, `ch07_margins.log` and
  `ch08_disposal_trade.log` are identical to the rerun stdout. `ch01_results.json`, `ch02_results.json` and
  `ch03_results.json` did not exist and were created by the rerun.
- **One output differed from the text:** `ch09_results.json` lists the in-orbit verification items as MR-001,
  SR-AOCS-001, SR-PL-001; Chapter 9 printed SR-PNT-001 and SR-GSD-001 from an earlier VCD draft. Text fixed (§4).
- Edits to scripts were limited to printed labels: provisional finding numbers in `ch02_requirements_metrics.py`,
  `ch03_tailoring.py` and `ch12_readiness.py` replaced by the final ones. No computed value changed.

## 2. Numbers

**Scripted sample.** `numcheck` (reviewer's script) took every numeric token (two or more significant digits) in the
Value column of all 16 per-chapter number logs, 884 tokens in all, and searched for each in the chapter text and in
the rerun outputs (stdout and JSON).

- 861 of 884 appear verbatim in the chapter text and 873 in the rerun output.
- The 23 text misses were inspected one by one. All are values the log records but the chapter states in another
  form or does not need (for example 239.9 km swath at 450 km, quoted as 240 km; break-even duty 95.7 % in Chapter 7
  and 95.5 % in Chapter 13, neither printed in the text; 66.88 m/s quoted as 66.9). None is a mismatch.
- The 11 output misses are hand-arithmetic problem answers (Problems 9.3, 10.4, 10.5, 11.3) or rounding of printed
  values (perigees 471.7 etc. printed as 472 by the script's summary line); each was recomputed and agrees.

**All decimals in the text.** A second scan took every decimal number in all chapters and appendices (2 783) and
looked for it in the rerun outputs, the per-chapter logs, `d2_extensions.yaml`, the scripts, the EOSAT-1
configuration and O1's `numbers.json`. Thirteen were not found; each was checked by hand: 0.225 (1/4.4482, MCO
units), 9.807 (g0), 0.153, 0.9744, 3.667 (Problem 9.3 working, correct), 2.47 (introduced by the fix below), 100.5
(CV in kCAD at unrounded EV/AC), 9.21 (page size), 10.2514 and 6.2016 (a DOI and conference code). No mismatch.

**Chapter summaries.** All 158 numbers in the sixteen chapter summaries were found in the outputs or configuration.

**Mismatches and errors fixed in the text.**

| Where | Error | Fix |
|---|---|---|
| Ch 10 §10.5 (drag device) | "the device adds 0.173 m², 3.47 times the spacecraft's own": 0.173/0.07 = 2.47; 3.47 is the total | Corrected to 2.47 times, total 3.47 times |
| Ch 9 §9.8.2, table in §9.8 | SR-PNT-001, SR-GSD-001 (not in the requirement set) | SR-AOCS-001, SR-PL-001, matching Ch 2, Ch 13, App. A and the script |
| Ch 7 §7.2.2 | "at CubeSat scale the difference [between GSFC's margin over basic mass and the book's margin over the allocation] is a fraction of a percent": the two differ by the ratio allocation/basic, about 2 points at EOSAT-1's PDR margin | Rewritten with the correct statement; GSFC mass ladder (15/10/5/2 %) added from the standard itself |
| Ch 8 §8.4.1, App. G | GSD tracked against "SR-IMG-002 ≤ 35 m" while Ch 2 and Ch 13 have SR-PL-001 ≤ 40 m for the same quantity | 35 m recast as a TPM design-to value under SR-PL-001; D2-DR-08 and X-08b reworded; no number changed |

**Independent recomputations.** `analysis/review_independent_checks.py` (added by the reviewer) recomputes 40
results by routes different from the authors': 40 of 40 agree within rounding. The main ones:

| Result | Book | Reviewer's route | Reviewer |
|---|---|---|---|
| ΔV capability, 208 s / 220 s | 66.9 / 70.7 m/s | numerical quadrature of dV = −Isp g0 dm/m (not the closed-form log) | 66.88 / 70.74 |
| Propellant for 64.1 m/s | 0.383 kg | bisection on the quadrature | 0.3831 |
| Disposal ΔV 513 → 390 km perigee | 34.32 m/s | specific-energy route | 34.320 |
| Perigees after six 5.72 m/s burns | 492.3 … 390.0 km | angular-momentum route | 492.31, 471.69, 451.16, 430.69, 410.31, 390.00 |
| Ballistic coefficient; 2-yr drag ΔV | 77.9 kg/m²; 15.1 m/s | direct from configuration | 77.92; 15.11 |
| Matched line rate, readout, oversampling at 513 km | 210.8 Hz, 82.9 Mbit/s, 15.7 % | ground-track speed from mean motion × R_E | 210.82, 82.90, 15.74 |
| Raw frame; dump at 128 kbit/s | 100.7 MB; 6291 s | geometry | 100.66; 6291.5 |
| Array constant BOL/EOL; wings-only bound | 291.2/267.2 W/m²; 35.6 W | loss-stack product | 291.21/267.18; 35.60 |
| CPI, SPI, EACs, TCPI | 0.857, 0.873, 1 465, 1 576, 1.182 | from BAC fractions | agree |
| RSS pointing remainder | 0.080°, 0.0566° | — | agree |
| Notice-to-ELR gap; KO→T0 | 156 d; 955 d | calendar arithmetic | agree |
| Design imaging duty | 77.9 % | from the unrounded tool loads | 77.94 |
| Sail ballistic coefficient and area | 23.04 kg/m², 0.243 m² | lifetime ∝ B limiting case | agree |

Also checked by hand during the subject review: Problems 6.2, 7.1–7.8, 9.3, 11.2–11.6, 11.8, 16.7, 16.8, and the
perigee-sensitivity approximation of Worked Example 14B (4 r ΔV / v = 3.62 km per m/s).

## 3. Consistency

- **EOSAT-1 values.** Every script reads `sim/configs/eosat1/` directly and asserts against it; the decimal scan
  above found no EOSAT-1 value in the text that is not in the configuration, O1's number log or a script output.
  Series-baseline items (5.57/8.19 grms, 2.5 mm Al, 30 s watchdog, 12 ppm, 3-year design life, 6UXL slot, drag
  area finding, protoflight philosophy) are quoted as in the baseline.
- **Model philosophy.** X-07 in `EOSAT1_EXTENSIONS.md` still listed an imager qualification model, contrary to the
  series baseline that every chapter follows; X-07 aligned and Chapter 12's note about the difference removed.
- **Figures.** 42 figures, all files present, numbered in order within each chapter, captions in the house format.
- **Tables.** Nine tables had no caption (§9.8 QR and CRR tables, Table 10.1 ECSS steps, the EMV and disposal
  tables of Ch 10, the correlation and EVM tables of Ch 11, the TRL-threshold and imager-option tables of Ch 12).
  Captions added and the tables of Chapters 9–12 renumbered in order (Ch 10: 10.1 → 10.2, 10.2 → 10.3; Ch 12:
  12.5 → 12.7); all references, including Chapter 12's reference to the Chapter 10 waterfall table and
  `EXTENSIONS_ch10.md`, updated. Table 1.2 was referred to before Table 1.1 in §1.1.2; the reference now points to
  §1.3.3.
- **Problems.** Chapters 9–12 numbered their problems "1.", "2." …; renumbered to the book's **9.1** form and every
  "Problem 2" style reference in those chapters updated. Every problem in the book has an answer (123 problems).
- **End matter of chapters.** Chapters 1–4 had no reference list although the preface promises one; generated from
  their bracketed citations and SOURCES.md. "Sources cited in this chapter" (Ch 5–8) renamed "References"; "###
  Answers" (Ch 5–8) promoted to "## Answers".
- **Cross-references.** Every §N.M reference to this book resolves; the unresolved ones are clauses of external
  standards. Every "Problem N.M" and worked-example reference resolves. References to per-chapter files
  (`EXTENSIONS_chNN`, `NUMBERS_chNN`, `CHANGES_chNN`) in the chapters now point to the merged volume files.

## 4. Findings

- 39 occurrences of provisional identifiers in Chapters 2–12 (D2-DR-21, -22, -31…-36, -51…-53, -61, -62, -71, -72, -81, -82)
  replaced by the final D2-DR-01…14 of Appendix G, with the three duplicate pairs merged (21+52 → 01, 22+72 → 02,
  53+71 → 04); "(provisional)" and "(provisional number)" removed; "recorded in CHANGES_chNN" replaced by
  "(Appendix G)". The same mapping applied to `NUMBERS_ch*.md`, `EXTENSIONS_ch*.md` and script labels. Chapters
  13–16 already used final IDs; each use was checked against the register.
- Register and text now agree both ways: every D2-DR-01…19 appears in at least one chapter, and the "Where" column of
  Table G.1 was extended to every chapter that cites a finding (DR-01, -02, -04, -05, -09, -11, -15, -16, -17).
  Chapter 1's "review-planning finding" now names D2-DR-09. Table G.3 text rewritten to record the replacement.
- No new duplicates found. D2-DR-02, -11 and -16 remain separate (total margin, drag area, reserve at ELR), as the
  register already explains.

## 5. Merges and plan

- `analysis/NUMBERS_ch01…16.md` appended to `NUMBERS.md` by chapter; `analysis/EXTENSIONS_ch*.md` (11 files) to
  `EOSAT1_EXTENSIONS.md`; `analysis/CHANGES_ch00…16.md` to `CHANGES.md`; `analysis/SOURCES_ch*.md` (5 files) to
  `SOURCES.md` §L. Per-chapter files left in place.
- `PLAN.md`: status line replaced and an "As written" section added at the top (Table P.1: every file with words,
  figures, tables and problems; 125 177 words in all) with the deviations from the plan (Appendix G, tool names,
  script names, requirement sets, model philosophy, GSD threshold, SysML listing not executed, MarCO). Appendix list
  and script list updated.

## 6. Sources

58 bracket keys are cited; every one is defined in `SOURCES.md` (after the merge of OMG-REQIF from Chapter 4).

| Entry | Status before | Action | Result |
|---|---|---|---|
| ECSS-M-ST-40, ECSS-M-ST-60, ECSS-E-TM-10-25, ECSS-E-AS-11, ECSS-Q-ST-10-09 | † (search-result title only) | ecss.nl landing pages opened | title, issue and date confirmed; † removed |
| ECSS-M-ST-10, -10-01, -80, ECSS-E-HB-11 | † | already opened in chapter passes (SOURCES_ch09/10/12) | † removed |
| GSFC-1000 | content "as quoted in D1 Table 8.4" | standards.nasa.gov page and the Rev I PDF opened | Table 1.06-1 confirmed (power 25/20/15/10/5 %; mass 15/10/5/2/0 %); Ch 7 now cites the standard directly |
| MARCO-2019 | landing page only; §16.7 said lessons not read | full text opened (core.ac.uk copy) | §16.7 rewritten from the paper; the claim "the first CubeSats to operate in deep space" is not in the paper and was replaced by its own wording ("smallest spacecraft to ever complete an interplanetary mission"); "built at JPL" softened to "a JPL mission"; Problem 16.5 given a model answer |
| NASA-TRA | NTRS download 404 | NTRS citation page opened | existence, authors and date confirmed; cited for scope only |
| SST-SOA | no report number | report number NASA/TP-20260003140 added from the Ch 12 note | — |
| ECSS-S-ST-00, ECSS-S-ST-00-01 | named in Ch 3 but listed as unverified candidates | landing page opened (S-ST-00C Rev.2, 21 Nov 2025); glossary confirmed from issuer file name | added as entries 52–53; no content drawn beyond naming |

No citation had to be removed. SOURCES.md also gains a generated citation index (§K). Two entries keep the
qualification already recorded: MPIAT (read from a university mirror; NASA host not found) and ARCADIA/KASLOW-2017
(authors or venue inferred from the file). No content is drawn from closed sources.

## 7. House style

Scripted scan of all chapters and appendices (reviewer's `style` script: reversal frames, label-colon reveals,
announced counts, summary closers, the stock-word list, "Think about it", US spellings, em-dash density).

- Em dashes outside headings, captions and tables: 36 in 96 177 words, 0.37 per 1 000 (target about 1). No
  sentence has two dash pairs.
- Summary closers, label-colon reveals, "Think about it", stock words: 0 hits.
- Announced counts: 9 hits (Ch 5 ×2, 6, 7, 11, 13, 14 ×2) plus two found by a short-final-sentence scan (Ch 7 "It has two levels", "Two numbers answer it"); 10 rewritten.
  The unsupported superlative "the most widely used" (Ch 7, of ESA's margin philosophy) also rewritten. One
  kept: Ch 13 "Three rules keep closure honest" introduces a numbered list.
- Reversal frames: 2 candidates. "not under classic configuration control but whose changes must still be recorded"
  (Ch 1) is descriptive and kept; ", not contained in either S-curve" (Ch 11) rewritten.
- Aphorisms rewritten: Ch 7 "The trend is the policy, and the real information is …"; Ch 10 "This is a real
  finding, and it is worth understanding why it occurs."
- UK spelling: no -ize forms outside quotations (NASA's "optimize/minimize" forbidden-word list, NPR wording,
  ECSS-E-ST-70-41 title). "toward" → "towards" (Ch 8, Ch 12). "program" occurs only for computer programs and NASA
  titles.
- Figure and table format: every figure line is followed by a `**Figure N.M** — caption.` paragraph; every table
  now has a `**Table N.M** — ` caption directly before it.

## 8. Subject review

Read as an examiner: Chapter 1 tables of phases and review equivalences, Chapter 7 margin policies and worked
examples, Chapter 8 trade and TPMs, Chapter 10 reserve and disposal, Chapter 11 problems, Chapter 14 Worked Example
14B, Chapter 16 §16.7 and problems, all chapter summaries and Appendix G in full; the rest by targeted checks.

Technical corrections made: the four in §2's table; the MarCO facts (§6); the GSFC margin definition and ladder (§2).
Points checked and found correct: the ECSS/NASA review mapping of Table 1.2 (SDR/MDR at KDP B, SIR at KDP D, DR at
KDP F; QR with no single NASA counterpart); the Stecklein ranges in Problem 16.8; the earned-value formulas and the
TCPI definition; the CPM of Problem 11.2; the order-statistic convention of Problem 11.4; the small-impulse perigee
sensitivity; the rocket-equation and vis-viva derivations; the exponential RID-closure model of Problem 9.3.

Front matter (title page, preface, "Using this book with the C2O tools"), back matter (About, Licence,
Acknowledgement of Generative AI, Colophon) and Appendices A–G exist. The preface's promise that every chapter ends
with references was false for Chapters 1–4 and is now true. Part structure, tool names (`se_trace`, `review_pack`),
EOSAT-1 description and the finding register agree with the chapters.

## 9. Summary

| Item | Result |
|---|---|
| Scripts rerun | 63 of 63 pass (21 analysis, 42 figure), twice; none writes outside the volume |
| Numbers checked | 884 number-log tokens, 2 783 text decimals, 158 summary numbers; 4 text errors fixed, no script error |
| Independent recomputations | 40 (script `analysis/review_independent_checks.py`), 40 agree |
| Sources | 58 keys, all defined; 11 entries upgraded to verified, 3 added (OMG-REQIF merged, ECSS-S-ST-00, ECSS-S-ST-00-01); 0 removed; 1 unsupported claim (MarCO "first CubeSats in deep space") corrected |
| Style hits fixed | 16 (10 announced counts, 1 superlative, 1 reversal, 2 aphorisms, 2 US spellings) |
| Structural fixes | 39 provisional finding IDs finalised; 9 table captions added and 3 chapters' tables renumbered; Ch 9–12 problem numbering; references added to Ch 1–4 |

## 10. Open items for the author

1. **Rulings on the 19 findings** of Appendix G, in particular D2-DR-02/-11/-16 (thin ΔV budget, pending S5's drag
   area), D2-DR-04 (launch mass allocation, owned by V2) and D2-DR-14 (whether X-05's propulsion TRL row changes or
   stays as the taught finding).
2. **GSD threshold.** Confirm the 35 m design-to value under SR-PL-001 (40 m), or drop the GSD TPM.
3. **Two requirement sets.** Chapter 2's 47-requirement seed set and Chapter 9's 205-requirement PDR data set give
   different TBD/TBC counts (9 at SRR versus 11 TBD + 7 TBC at PDR). Both are labelled, but a full X-04 set in YAML
   would let one count serve both chapters.
4. **Worked-example lettering.** In Chapters 1 and 2 example B appears before example A (1B before 1A, 2B before
   2A). The letters are used in scripts and number logs, so they were left; relabel in a later pass if wanted.
5. **Format variations kept.** Chapters 1–4 set worked examples as block quotes and answers in a separate section;
   Chapters 9–16 set answers inline after each problem. Harmonise in the build if a single style is wanted.
6. **SysML v2 listing** (Chapter 4) has not been run through the pilot implementation's kernel.
7. **Sources still qualified:** MPIAT (mirror copy; find a NASA host), ARCADIA and KASLOW-2017 (authors or venue
   inferred), ECSS-S-ST-00-01 (file name only, no content drawn).
8. **Planned tools** `se_trace` and `review_pack` are specified in Appendices B–D but not built; TOOLS.md still
   uses the older names `reqtrace`, `margintrack`, `reviewpack`.
