# D4 — Editorial review

Independent review and integration of *Product Assurance and Reliability*, 1–3 December 2026, against `books/kit/DRAFTING_BRIEF.md` and `books/kit/EOSAT1_SERIES_BASELINE.md`. The reviewer did not draft any chapter. Edits were made only inside `books/D4-product-assurance-reliability/`; nothing was committed. The reviewer's own scan scripts (numbers, cross-references, house style) were run from a scratch folder outside the repository and are not part of the volume; the independent recomputations are kept in the volume as `analysis/review_independent_checks.py`.

## 1. Scripts rerun

All 22 analysis scripts and 44 figure scripts were run from a clean shell (`env -i`, fresh `__pycache__`, `MPLBACKEND=Agg`): **66 of 66 pass** (exit code 0). The only stderr output is a harmless Matplotlib font-weight fallback warning. A final rerun after all edits gave identical output except for the additions listed below.

| Problem found | Fix |
|---|---|
| `ch03_one_wing_power.py` copied the EOSAT-1 config into the system temporary directory (outside the volume) | Scratch copy now made in `analysis/_scratch/` and removed after the run; output JSON identical to the stored one |
| `--json` silently printed nothing for `ch15_ncr_cil.py`, `ch16_redundancy_vs_test.py` and `chB_fmeca_table.py`: the imported `ch05_fmeca.py` (and `ch07_life_test.py`) acted on `--json` at import time and called `sys.exit` inside a redirected stdout | Module-level `--json` handling in `00_baseline_check.py`, `ch05_fmeca.py`, `ch06_fta.py`, `ch07_life_test.py`, `ch08_safety.py` now runs only under `__main__` |
| Scripts that import `sim/`, `design/` or `tools/c2o_core` modules could write `__pycache__` outside the volume on a clean checkout | `sys.dont_write_bytecode = True` before the path insert in the 7 scripts concerned |
| `ch06_fta.py` printed the minimal cut sets in a hash-dependent order, so two runs differed | Printed sorted by order and name |

No script wrote outside the volume during the final run (checked by timestamp against `sim/`, `design/`, `tools/`, `books/kit/`).

## 2. Numbers

### 2.1 Scripted comparison

Every decimal number with two or more decimals in the chapters was extracted (1 509 in chapters 1–16 and appendices A and C, 1 556 in all files) and matched against the stdout and `--json` output of the chapter's own scripts at the printed precision. 1 334 matched the chapter's own script; across all script output 1 481 of 1 556 matched. All 175 non-matches of the per-chapter pass were inspected by hand: they are inputs (200.25 d, 0.54, 365.25, 298.15 K, 8.617 × 10⁻⁵ eV/K), mantissas of numbers the scripts print in e-notation (Chapter 6 table, Chapter 7 χ² results), values from other chapters (0.830, 0.629, 0.251), standard constants (1.960, 1.645) or hand checks that are correct. Every headline result in all sixteen chapter summaries was checked against script output.

### 2.2 Mismatches fixed

| Where | Was | Now | Reason |
|---|---|---|---|
| Ch 3, Figure 3.2 caption | redundant curves "between 0.9985 and 0.9993" | 0.9992 | d = 0 limit is 0.999242 |
| Ch 10 §10.4 hand check | 0.877 % | 0.876 % | 2 × 0.930 × 0.3125 + 0.295 = 0.876 |
| Ch 10 summary | heater "0.328 A and 11.15 W at full charge" | at the 34.0 V over-voltage flag | the values are at 34.0 V; full charge is 33.6 V |
| Ch 4 summary | "60 °C instead of 15 °C would multiply a 750 FIT rate by 7.7" | 7.7 relative to the 25 °C reference, fifteen times the 15 °C value | 5 794/382 = 15.2; the 7.7 is relative to 25 °C |
| Ch 4 §4.5, Problem 4.1, `ch04_prediction.py` | Jacklin 2000–2008 count queried (40/139 vs 40/140) | resolved from the report's Table 3: 40 of 139 and 160 of 383 | see §3 below; 160/383 added as a scripted sensitivity |

### 2.3 Independent recomputations

`analysis/review_independent_checks.py` (no imports from the chapter scripts; inputs retyped from the configs) reaches 21 results by a different route. **21 of 21 agree.**

| Result | Book | Independent route | Value |
|---|---|---|---|
| H1 $R(3\,\mathrm{y})$ | 0.830295 | fresh block product from `reliability_rates.yaml` | 0.830295 |
| Wings 2-of-2 (D4-DR-01) | 0.7972 | ratio of block values | 0.797161 |
| H2 cold OBC pair | 0.999167 | 4-state Markov chain, matrix exponential | 0.999167 |
| H3 Weibull $R(1\,\mathrm{y})$ | 0.251 | numerical integral of the hazard | 0.25072 |
| H3 Weibull median | 101.6 d | root of the integrated hazard | 101.58 d |
| H4 Clopper–Pearson | [0.376, 0.477] | scipy beta quantiles | [0.3755, 0.4768] |
| H6 ullage | 237.4 cm³ | direct | 237.42 cm³ |
| H6 adiabatic energy | 764 J | numerical $\int p\,dV$ along the adiabat | 763.85 J |
| Ch 6 command-link loss | 2.508503 × 10⁻³ | series product of three cold groups | 2.508503 × 10⁻³ |
| Success run, 0.98 at 90 % | 113.97 | logarithms | 113.974 |
| 20 deployments at 90 % | 0.891 | direct | 0.8913 |
| Ch 7 first-month survival after 500 h, k = 0.5 | 0.804 | conditional Weibull by hand | 0.8035 |
| Ch 7 untested first month | 0.699 | direct | 0.6985 |
| Ch 9 implied activation energy | 0.401 eV | two-point Arrhenius | 0.4007 eV |
| Ch 11 RDM of 20 krad part | 1.197 | direct | 1.1969 |
| Ch 11 P(emergency in 3 y) | 0.984 | Poisson tail, mean 10.96 | 0.9845 |
| Ch 10/13 heater at 34.0 V | 11.15 W | $P \propto V^2$ | 11.150 W |
| Ch 15 battery cycles | 16 699 | days × 1 440 / 94.49 min | 16 698.9 |
| H5 minimum rating, stress | 56.7 V, 0.54 | direct | 56.67 V, 0.540 |

Further hand checks during reading: χ² demonstration (MTBF 4 343 h; 1.193 × 10⁶ and 2.632 × 10⁶ unit-hours), Arrhenius AF 13.6 and 678.9, Weibull hazards 6.46 × 10⁻³ and 2.05 × 10⁻³ per day, 2-of-3 cut-set example, MSFC bundle derating (2.35 A, 1.53 A), RDMs 17.95 and 2.99, success-run bound 0.464 for three crimp samples, Chapter 7 first-month 0.9940 from the constant-rate prediction. All agree.

## 3. Consistency

- **EOSAT-1 values.** Orbit (513 km, 97.39°), masses (12.0 / 12.40 kg), battery (100 Wh, 24.0–33.6 V), bus protection levels (28.4, 26.1, 25.9, 34.0 V), tank (560 cm³, 22.0 / 9.33 bar, 0.400 kg), wheels (4, condition number 2.175), watchdog (30 s config, 10 s manual as the baseline mismatch), orbital period (94.49 min, O1 log) all agree with `sim/configs/eosat1/` and the series baseline. The scripts read the configs directly.
- **X9 shielding** (2 mm) contradicted the series baseline (2.5 mm). Chapter 11 already used 2.5 mm; `EOSAT1_EXTENSIONS.md` and `PLAN.md` now record X9 as superseded.
- **Cross-chapter values.** R(3 y) 0.830, R(1 y) 0.930, single string 0.629, GSFC 0.251/0.699, Jacklin 42.6 %, the FMECA (27 rows, 17 critical items, 6 SPF), CIL 20 and its burn-down, the line-current tables of Chapters 10 and 13 (identical line by line) agree everywhere they appear.
- **Cross-chapter contradiction resolved.** Chapter 3 recommended ground switchover of the OBC with coverage 0.90–0.99, while Chapter 6 showed that a ground command cannot reach the switch through a hard-failed OBC A (coverage zero without a hardware command decoder). The review added the consequence to the Chapter 3 script (3G) and to Chapters 3 and 6 and Appendix F: with OBC and PDM switchover coverage zero, $R(3\,\mathrm{y})$ = 0.783, below the 0.80 of X1, so the headline 0.830 stands only once D4-DR-06 is closed.
- **Figure and table order.** Figures 11.1/11.2 and 12.1/12.2 were in reverse order of first reference; numbers, captions, PNG files and scripts were swapped (`fig_d4_11_1_rha_flow`, `fig_d4_11_2_dose_depth`, `fig_d4_12_1_galvanic`, `fig_d4_12_2_outgassing`). Figure 5.3 and Table 8.2 were cited before 5.2 and 8.1; those early citations now point to the section instead. Sixteen tables that were never cited in the text (5.4, 6.1, 7.2, 9.2, 10.1, 10.2, 13.5, 14.2, 15.1, 15.2, 16.4, A.1, A.3, B.2, D.1, D.2) now have a text reference. Every figure file referenced exists; every figure has its caption; every table caption sits directly above its table.
- **Section references.** Every internal §-reference resolves; the unresolved ones are clause numbers of external standards or D1 sections, as intended.
- **Chapter titles.** Chapters 9–12 were in sentence case; now title case like the rest of the book.

## 4. Findings

Final IDs D4-DR-01 to D4-DR-15 (Appendix F) were applied in Chapters 3–12 (provisional 51→02, 52→04, 53→05, 61→06, 81→07, 91→08, 92→09, 93→10, 94→11, 95→12), "(provisional number)" labels removed, and the same map applied in `EOSAT1_EXTENSIONS.md`. Duplicates: 02/51 and 03/P16A were already merged by the appendix author; D4-DR-02 (switchover authority) and D4-DR-11 (lifetime reboot counter) share the `reboot_count > 4` rule but address different defects, so both are kept and cross-referenced. Every finding cited in the text is in Table F.1 and every entry of Table F.1 is developed at the section given in its "Where" column (all fifteen locations checked). No provisional ID remains in any chapter. Table F.3 is kept as the map for reading the drafting logs.

## 5. Merged files

- `NUMBERS.md`: chapter logs 1–16 and appendices appended by chapter, plus the review's additions (H4 Table 3 note; Ch 3 3G coverage-zero case; Ch 4 4B sensitivity; independent recomputations).
- `SOURCES.md`: Section E holds all `SOURCES_ch*.md` contents; entries updated (see §6).
- `EOSAT1_EXTENSIONS.md`: X9 superseded; chapter proposals merged with a summary of the amendments to X1, X2, X4, X6 and X8.
- `CHANGES.md`: all chapter and appendix logs merged; review entry added.
- `PLAN.md`: new "As written" section (Table P.1 with every file, title, word count, figures, tables and problems; figure list; script list; main deviations); appendix F added; Chapter 11 figure list corrected; shape line updated. Per-chapter files left in place.

## 6. Sources

All 58 keys cited in the chapters are in `SOURCES.md` (46 in Section A, 12 in Section E), each with a check date. Entries marked not read or relying on another volume were rechecked:

| Key | Action |
|---|---|
| ECSS-M-ST-80C | Re-verified on ecss.nl, 2026-12-03 (title "Risk management", 31 July 2008); no longer relies on D2 alone |
| JACKLIN-2019 | Abstract re-read on NTRS; the report's Table 3 read from the PDF: 2000–2008 40 of 139, 2009–2016 160 of 383 failed or partly failed. The quoted 42.6 % is not the pooled Table 3 value (41.8 %); Chapter 4 now states both, and the conclusions hold either way |
| EEE-INST-002 | URL served only Addendum 1; base document NASA/TP-2003-212242 (May 2003) record added (EverySpec, checked 2026-12-03) |
| ECSS-L2-Q40-2023 | Marked read (content read in the Chapter 6 and 8 passes) |
| NASA-STD-8739.8 (Section C) | Marked as verified in Section E as NASA-STD-8739.8B |
| ECSS-Q70-ASSEMBLY-OVERVIEW | Exists, not read, and not cited in any chapter; left as is |

No citation had to be removed. Section C items remain uncited. No content was found drawn from the closed further-reading items of Section B.

## 7. House style

A scripted scan (reversal frames, label-colon reveals, announced counts, summary closers, the stock-word list, US spellings, em-dash density outside headings, captions, tables and reference lists) ran over every chapter. Eleven hits were rewritten (Chapters 1, 5, 10, 11, 12, 13, 14, 16). Remaining hits are accepted on reading: literal comparisons in problem answers ("0.100, not 0.34"), FMECA verdicts ("not critical"), counts that introduce numbered lists, "gray" (the SI unit) and "utilization" in the official ECSS-Q-ST-20-10C title. Em dashes in running prose are 0–1.6 per 1 000 words per chapter; the higher counts in the front matter and Appendices B and D come from part labels and standard titles. Six `\text{}` uses in display equations (Chapters 6, 7, Appendix A) were changed to `\mathrm{}` and checked to render in Matplotlib mathtext. UK spelling holds. Reader-facing pointers to drafting logs (`analysis/CHANGES_ch0N.md` and similar) were replaced by pointers to Appendix F, `EOSAT1_EXTENSIONS.md`, `NUMBERS.md` and `SOURCES.md`.

## 8. Subject review and technical corrections

Each chapter was read against ECSS-Q-ST-30-02C, Q-ST-40C, Q-ST-60-15C, Q-ST-70-02C, MSFC-STD-3012A and the reliability mathematics, with the systems-engineering and final-year space skills as a checklist. Derivations, limits and worked examples are sound; every chapter has its problems with answers (8–10 each, all matched). Technical corrections made:

1. Chapter 3 and Chapter 6: the OBC/PDM switchover precondition and its consequence for H1 (0.830 → 0.783 with zero coverage), above.
2. Chapter 4: the temperature-factor statement in the summary corrected to its reference temperature.
3. Chapter 10: the heater current and power attributed to the over-voltage flag, not to full charge.
4. Chapter 4: Jacklin counts resolved from the source table; Problem 4.1 rewritten (the 40/140 case dropped, the 160/383 sensitivity added).

Front matter (title page, preface, using the tools), back matter (About, Licence, AI statement, Colophon) and Appendices A–F exist and agree with the chapters (fifteen findings, appendices A–F, 2.5 mm shielding, `tools/dependability` T13 in `tools/TOOL_MAP.md`).

## 9. Open items for the author

1. **H1 and X1.** With realistic OBC/PDM switchover (D4-DR-06 unresolved) the prediction is 0.783, below X1; decide between a hardware command decoder / autonomous switch and a lower or re-based requirement.
2. **Jacklin percentages.** The report's quoted 28.6 % and 42.6 % do not equal its Table 3 sums (28.8 %, 41.8 %); the book quotes the text and states the table. Consider asking the author or citing both throughout.
3. **Table 10.2 / 13.4 "trip / nominal at 28 V" for the heaters** uses rated power / 28 V (constant-power convention), while the worst-case columns treat the heaters as resistive; harmless (ratios 1.75 and 2.10) but worth a footnote.
4. **Extensions awaiting confirmation (AUTHOR TBC):** X1 degraded-imaging clause, X2 25 °C reference temperature, X6 amendment (OBCP 2 and rules 8001–8006 to category B), X8 beacon inhibit, X9 superseded, plus the Chapter 5, 7, 9, 10 and 12 analysis assumptions.
5. **D3 dose–depth result** is needed to close D4-DR-09; Chapter 11's dose is a bracket.
6. **Planning failure rates** remain the unverified C2O table; Chapter 4 and D4-DR-03 make this explicit.
7. Subtitle in the front matter ("An Open Textbook on Dependability, Safety and Quality for Small Spacecraft") has no entry in `series.yaml` yet.
8. PNG figures of Chapters 11 and 12 were renamed; any external build list that names the old files must be updated.
