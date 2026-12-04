# S8 — Review and integration log

Volume S8, *Spacecraft Communications: Transceivers and Antennas*. Independent review and integration pass, 2026-12-03, by a reviewer that drafted none of the chapters. Brief: `books/kit/DRAFTING_BRIEF.md`; series baseline: `books/kit/EOSAT1_SERIES_BASELINE.md`. Skills loaded for subject checks: systems-engineering, aerospace-finalyear-space-uk. Only files inside `books/S8-spacecraft-communications/` were changed; `sim/`, `tools/`, `books/kit/` and other volumes were not touched (checked with `git status`); nothing was committed.

Reviewer's helper scripts are in `review/`: `run_all.py` (reruns every script), `numbers_check.py`, `xref_check.py`, `style_scan.py`, with their logs. The reviewer's independent recomputation is `analysis/rv_independent_checks.py`.

---

## 1. Scripts rerun

Method: `review/run_all.py` runs every script in `analysis/` (dependency order; `ch09_mom.py` is a module and `ch15_dr_renumber.py` an editor tool, both exercised indirectly) and every script in `figures/scripts/` as a fresh subprocess with a clean environment (`PYTHON*` variables removed, `MPLBACKEND=Agg`). The cached `ch07_power_budget_run.json` was deleted first so that `sim/tools/power_budget.py` ran again.

| Run | Scripts | Pass | Fail | Outputs compared with the drafting run |
|---|---|---|---|---|
| 1 (before any edit) | 66 analysis + 49 figure = 115 | 115 | 0 | every `.json` and `.out`, `ch07_power_budget_run.json`, every PNG and the generated Appendix B: bit-identical |
| 2 (after all edits) | 68 analysis + 49 figure = 117 | 117 | 0 | every output of run 1 bit-identical; two new scripts added |

Log: `review/run_all.log`. Longest script: `ch09_body_dipole.py`, 50 s.

Writes outside the volume: none. Every script resolves its paths from `__file__` inside the volume and reads `sim/configs/eosat1/` read-only; `ch07_tx_energy.py` runs `sim/tools/power_budget.py` as a subprocess, which writes nothing. No script needed changing for this reason.

Changes to scripts: the two Chapter 9 figure scripts were renamed to follow the order of first reference (`fig_s8_09_2_deploy_sequence.py`, `fig_s8_09_3_body_pattern.py`, output names changed to match). New: `analysis/ch13_spurious_limit.py` (RR Appendix 3 limits) and `analysis/rv_independent_checks.py`.

## 2. Numbers

**Scripted search** (`review/numbers_check.py`, log `review/numbers_check.txt`):

- All 1 090 decimal values in `analysis/NUMBERS_ch01…15.md` were compared with the fresh output of that chapter's own scripts (and `00_baseline_check`), to the printed precision and allowing unit scalings. 1 073 are reproduced. The other 17 were checked by hand: all are inputs or assumptions (α = 0.35, 9.6 dB, 3.2/3.5/1.8 dB assumed losses, 2112.5 MHz centre, 8.2 GHz, 2187.5 MHz, −19.9 dBm generator level, test-set data) or exact derived values (0.22 dB = 10 log 1.051; 32.5° = atan 2/π). No mismatch between NUMBERS and the scripts.
- 973 of the 1 090 appear verbatim in the chapter text; the remainder are intermediate values kept only in the number files.
- 3 808 decimal numbers in the chapter text were looked up in that chapter's own outputs; 3 459 match. The unmatched set (listed in the log) was read through: section and clause numbers, configured inputs, values carried from another chapter (e.g. 0.41 dB and −144.5 dBm in Chapter 14), and problem data. No computed value was found that contradicts a script.

**Headline results in every chapter summary** were checked by hand against NUMBERS and the outputs (worst margins 25.97 / 24.39 dB, uplink 39.71 dB, beacon 29.10 dB, occupied bandwidths, coding gains 7.34 / 3.43 dB, T_sys 649.2 K, sensitivity −124.86 dBm, efficiency 18.2 %, node temperatures, the 3.0 dBi cone, Faraday range, MoM impedance, patch dimensions, coverage 47.9 %, feed-loss spread, diplexer rejections, PFD excess 12.2–24.8 dB, RSSI −117.5 dBm, BER-test length 2.30 × 10⁶ bits). All agree.

**Mismatches found and fixed (text):**

| Where | Problem | Fix |
|---|---|---|
| Ch 2 vs Ch 6 (and E5) | Acquisition-window guard given as 8.1 / 2.0 kHz (Ch 2, propagated Doppler ±47.9 kHz) and 8.56 / 2.49 kHz (Ch 6, closed form ±47.39 kHz) without reconciliation | Ch 6 states both and names Ch 2's as the governing figures (used by Ch 14); recorded in the E5 amendment |
| Ch 3 vs Ch 6 | Signal at 5° "42.1 dB above sensitivity" (Ch 3) and "40.12 dB" (Ch 6) | Ch 6 explains that it subtracts the implementation allowance from power; the physical input power is Ch 3's −82.73 dBm; the margin is 40.12 dB either way |
| Ch 4 vs Ch 7 | Back-off for −30 dBc ACPR 2.73 dB (Ch 4) and 2.94 dB (Ch 7); OQPSK limiter advantage 2.5 / 2.7 dB | Both stated with the reason (Ch 7's model has AM/PM); Ch 4 summary and register now say "1.74 dB from the rating, 2.73 dB from saturation" |
| Ch 4 vs Ch 5 | Symbol rates without (configuration) and with (Ch 5) the 4-byte ASM | Ch 4 notes the 0.31 % difference once and keeps the configured values |
| Ch 5 | "4 % of a 5 MHz channel" used the untraced 5 MHz figure that PLAN Q8 keeps out of the text | Replaced by "0.2 % of the 90 MHz downlink allocation" |

No script was wrong, so no dependent number had to be regenerated.

## 3. Independent recomputations

`analysis/rv_independent_checks.py` (output `.out`, `.json`; summarised in NUMBERS.md R1). 22 checks, 22 PASS:

| # | Result | Book | Recomputed | Independent route |
|---|---|---|---|---|
| 1 | Slant range at 5° | 2110.8 km | 2110.84 | Brent root of the ray–sphere intersection |
| 2 | FSPL 2200 MHz, 5° | 165.79 dB | 165.785 | (4πd/λ)² in SI |
| 3 | HIGH, Troll, 5° margin | 26.0 dB | 25.97 | linear power ratios, k in SI |
| 4 | Uplink margin, 5° | 39.7 dB | 39.71 | linear power ratios |
| 5 | Maximum range rate above 5° | 7016 m/s | 7015.5 | finite difference along a circular overhead pass |
| 6 | Maximum uplink Doppler | 47.4 kHz | 47.39 | from 5 |
| 7 | T_sys at receiver input | 649 K | 649.23 | attenuated antenna temperature + loss noise + LNA |
| 8 | Sensitivity, 4 kbit/s | −124.9 dBm | −124.85 | kTB in SI |
| 9 | Noise floor in 4 kHz | −134.5 dBm | −134.45 | kTB in SI |
| 10 | Desense at I/N = −10 dB | 0.41 dB | 0.414 | linear noise addition |
| 11 | HIGH coded symbol rate | 73 713 sym/s | 73 712.7 | frames per second × coded bits per frame |
| 12 | HIGH occupied bandwidth | 99.51 kHz | 99.51 | (1 + α) R_s |
| 13 | Uniform hemisphere | 3.01 dBi | 3.010 | numerical solid-angle integral, q = 0 limit |
| 14 | cos^q exponent for 6.5 dBi | 1.23 | 1.233 | root of numerical directivity |
| 15 | 3.0 dBi cone half-angle | 58.6° | 58.65 | root of the pattern |
| 16 | Half-wave dipole R_rad | 73.1 Ω | 73.08 | Poynting integral |
| 17 | Half-wave dipole directivity | 1.64 | 1.641 | same integral |
| 18 | RS(255,223) hard-decision gain at 10⁻⁵ | 3.43 dB | 3.43 | exact binomial tail on symbol errors |
| 19 | PFD excess, SAFE at nadir | 24.8 dB | 24.81 | EIRP/(4πd²) against −144 dB(W/m²) in 4 kHz |
| 20 | Patch width W | 45.2 mm | 45.17 | closed form |
| 21 | PA chain efficiency | 18.2 % | 18.18 | P_RF/P_DC |
| 22 | Heat into the TT&C node | 9.0 W | 9.0 | energy balance |

The first run of check 3 failed by 2.9 dB because the reviewer had read `atmospheric_loss_db` as a zenith value, as the `ttc.yaml` comment, NUMBERS.md and Chapter 3 described it. `ttc_basic.py` applies 0.5 dB at every elevation ≥ 30° and scales by sin 30°/sin e below. The book's numbers were right and its description was wrong; Chapter 3 §3.4, Problem 3.1, WE 3.7 inputs, NUMBERS.md and NUMBERS_ch06 were corrected, and the mislabelled config comment is listed for the simulator owner (§8).

## 4. Consistency

- **EOSAT-1 values** against `sim/configs/eosat1/` and the series baseline: orbit 513 km / 97.39°, mass 12.0 / 12.40 kg, 2025.0 / 2200.0 / 437.5 MHz, EIRP 3.0 dBW at 2.0 W, 3.0 dBi, PA levels 1.0 / 2.0 / 5.0 W, DC 1.5 / 5 / 11 W, coding gains 7.5 / 6.0 dB, 9.6 dB, losses 0.3 / 2.0 dB, station G/T values, 24 h command-loss switch, −105 dBm threshold, beacon block, 12 ppm OBC drift (baseline), 3-year design life. All agree. Appendix B is generated from the configuration and regenerated identically.
- **Findings**: final identifiers applied (§5).
- **Cross-references** (`review/xref_check.py`): every figure file referenced exists, every figure script has its PNG and every PNG is used (51 figures); every figure has a caption in the house format and every table caption sits directly before its table (67 tables). Fixed: Figures 9.2 and 9.3 renumbered to the order of first reference (files renamed); Figure 2.1 moved to its first reference in §2.2; forward references that broke the order in Ch 5 (§5.2 to Figure 5.3) and Ch 7 (§7.2.1 to Figure 7.3) reworded; Tables 3.4, 3.5, 4.1, 4.3 and 4.5 now referenced in the text. Remaining checker hits are false positives ("Figures 11.1 and 11.2", "Tables 3.4 and 3.5", CCSDS clause numbers, O1 Table 10.5) and unreferenced appendix tables, which is normal for reference appendices.
- **Equations**: no numbered equations; two `\text{}` replaced by `\mathrm{}` (Ch 5, App A).
- **Headings**: chapter titles 1–8 changed to the series' title case (9–15 already were); "Learning objectives" in Ch 5–8 harmonised to "Learning outcomes"; all 15 chapters now have Learning outcomes, Summary, Problems (with answers) and References (Ch 9–12 had no reference list; added from SOURCES.md).

## 5. Findings

- The 23 findings of Appendix F (S8-DR-01…23) now appear under their final identifiers in every chapter. The mapping of Table F.2 was applied to Chapters 1–12 by the reviewer (per file, as `ch15_dr_renumber.py` specifies), and every "(provisional)" and "(provisional number)" was removed. The drafting logs in `analysis/CHANGES_ch*.md` were left as written (historical record); CHANGES.md says that Table F.2 maps their numbers.
- Stale wording fixed: "recorded in CHANGES_ch05.md as S8-DR-07" → "S8-DR-07 in Appendix F"; Ch 9 "the volume's last chapter renumbers them" → reference to the register.
- Duplicates: already merged by the drafting agents (burn wire, Ch 1 and Ch 9 → S8-DR-01; patch bandwidth, Ch 8/10/12 → S8-DR-10); no further duplicates found.
- Register ↔ text: every finding in the text is in the register and every register entry is in the text. Where the register listed a chapter that discussed a finding without naming it, the ID was added in that chapter (S8-DR-03 in Ch 6, S8-DR-04 and -05 in Ch 13, S8-DR-06 in Ch 7, S8-DR-08 and -15 in Ch 1, S8-DR-01 in Ch 15, S8-DR-14 in Ch 12). S8-DR-01's chapter list dropped Chapter 11, which does not discuss it. S8-DR-06's register entry now gives both back-off figures.

## 6. Files merged

- `NUMBERS.md`: all 15 `analysis/NUMBERS_chNN.md` appended by chapter (headings demoted), then review sections R1 (independent checks) and R2 (RR Appendix 3 limits).
- `SOURCES.md`: `SOURCES_ch04.md` and `SOURCES_ch13.md` appended; ISGPS200 added as section I.
- `EOSAT1_EXTENSIONS.md`: all six `EXTENSIONS_chNN.md` appended, followed by an editor's reconciliation table (E-ch01-1 → E13, X9-1 → E14, X9-2 → E15; E5a–d, E9a–d, X10-1, X12-1, X12-2 and the E11 correction as amendments of E1, E4, E5, E9, E11; A-ch04-1/2 kept as assumptions).
- `CHANGES.md`: all 15 drafting logs appended, plus this pass's entry.
- `PLAN.md`: status updated; new section "The volume as written" (Tables P.1, P.2: titles, words, worked examples, problems, figures and scripts per chapter; appendices A–F), plan deviations, and the mapping of open questions Q1–Q8 to findings. The 2026-12-01 research plan is kept below it.
- Per-chapter files left in place.

## 7. Sources

- Every citation key in the chapters (57 distinct keys) is in SOURCES.md; no chapter cites a key that is missing. Keys listed but not cited: DESCANSO13, ECSS_HB20_01, MIT1636 (open) and the three closed further-reading entries, which is consistent: 63 listed − 6 = 57.
- Status in SOURCES.md is "Fetched" or "Listed" for every cited key (drafting pass 2026-12-01). The reviewer did not re-fetch all 60 entries; the web quota was spent on the open items:
  - **CCSDS413 [RECHECK]**: WebSearch found the standards.ie catalogue entry; fetched: *Bandwidth-Efficient Modulations: Summary of Definition, Implementation, and Performance*, CCSDS 413.0-G, Issue 3, dated 24 Feb 2014 with a withdrawal date of 4 Mar 2018 (the catalogue appears to mix issues). The CCSDS PDF could not be fetched (robots). Existence of Issue 3 confirmed; cited without a year. Settled as far as possible; year left open.
  - **ITU_SM329 [RECHECK]** (the space-service limit): the ITU page could not be fetched in this session (permission prompt not answered). The limit was read from an extract of RR Appendix 3 published by the Romanian regulator ANCOM (fetched): space stations 43 + 10 log P or 60 dBc, whichever is less stringent, 4 kHz reference bandwidth. Used in Ch 7 and Ch 13 under [ITU_RR, Appendix 3], with ITU_SM329 cited as the Recommendation behind it. To be confirmed against the 2024 edition (§9).
  - **BALANIS16 [RECHECK]**: not cited anywhere; kept as further reading only, flag resolved.
- Removed or replaced citations: none needed removal. The untraced "5 MHz per mission" figure was removed from Ch 5 (it had no source). No content is drawn from closed sources.

## 8. House style

`review/style_scan.py` scans prose (headings, captions, tables, equations and source lines excluded) for reversal frames, ", not" contrasts, label-colon reveals, announced counts, summary closers, the stock-word list, US spelling and em-dash density. Before/after logs: `review/style_before.txt`, `review/style_after.txt`.

- Hits fixed: about 40 sentences rewritten, among them announced counts ("Three points follow…", "Two lessons follow.", "Four points help…", "Three findings follow:", "Three protections are standard."), one reversal frame (Ch 11 "is not uniformly bad; it is striped"), not…but constructions in Ch 13, emphatic ", not" contrasts in Ch 13, 14, 15 and App A and C, and "robustly" (Ch 4). No summary closers or label-colon reveals were found. A broader second regex caught announced counts that the first missed.
- Left as written: ", not" where it states a numerical correction (e.g. "1.68 dB …, not E5's 0.5 dB"), counts in problem statements ("Give three reasons"), and counts followed by a numbered or bulleted list.
- Em dashes: 0.16–0.97 per 1 000 words in every chapter (target about 1). Front matter brought down from 3.5 per 1 000 by replacing the dashes in the Part labels.
- UK spelling: no US spellings in prose; remaining hits are "power meter" (the instrument) and proper titles (CCSDS "Synchronization", "Department of Defense"). Figure, table and caption format checked by script (§4).

## 9. Technical corrections (subject review)

Read as an examiner: every chapter summary and the core derivations and worked examples of Chapters 3, 6, 12, 13 and 15 in full; the rest sampled. Corrections made:

1. **Atmospheric loss law** (Ch 3 §3.4, Problem 3.1, WE 3.7, NUMBERS): the configured 0.5 dB is the value at ≥ 30°, scaled by sin 30°/sin e below, not a zenith value; a cosecant law anchored at zenith would give 5.74 dB at 5° instead of 2.87 dB. The book now says what the configuration does and flags the config comment.
2. **Spurious-domain limits** (Ch 7 §7.5, Ch 13 WE 13.3, App D): the −60 dBc harmonic requirement is now set against the RR Appendix 3 space-station limit, 46.0 dBc at 2 W (14 dB margin). For the 1 W beacon the limit is 43 dBc, so the 40 dBc harmonic used as an example in Ch 13 would fail by 3 dB; the regulatory limit, not self-compatibility, sets the beacon's fifth-harmonic requirement once the diplexer carries the in-band rejection.
3. **DC/DC converter sidebands** (Ch 13 §13.5): the text said sidebands at 2200 ± 0.5 MHz are "inside the allocation, so not spurious". The spurious domain is defined by offset from the carrier (beyond 250 % of the necessary bandwidth, ±249 kHz for HIGH), not by the allocation edge, and the 2199.5 MHz sideband is outside the allocation anyway. Corrected, with the applicable limits.
4. **Acquisition window, received power, back-off, symbol rates**: reconciled between chapters (§2 table).
5. **Problem 2.6** had no answer; answer outline added. All 117 problems now have answers.
6. **Front and back matter**: install line now lists sgp4 (needed by `ch02_doppler.py`); the AI acknowledgement mentions the review pass; the colophon lists sgp4. About, Licence, AI statement and Colophon exist and agree with the chapters (six appendices, finding count, worst margin "about 10 dB" after the proposed corrections: 23.4 → 11.3 → about 10.4 dB).

The physics of the chapters held up: the cascade and reference-plane treatment, the PFD calculation (correctly on the flat SRRC density per 4 kHz), the RSSI analysis, the diplexer requirements (93 dB and 62.5 dB) and the far-field rules were checked line by line and are correct.

## 10. Remaining open items for the author

1. Rule on the 23 findings of Appendix F (in particular S8-DR-07 coding gain, S8-DR-10 patch bandwidth, S8-DR-21 PFD, S8-DR-22 RSSI thresholds), and on PLAN Q1–Q8, which they now carry.
2. Confirm the RR Appendix 3 limit against the 2024 edition (the review read it from a regulator's extract) and the publication year of CCSDS 413.0-G-3.
3. For the simulator owner: the `ttc.yaml` comment calls `atmospheric_loss_db` a zenith figure while `ttc_basic.py` applies it at ≥ 30°; the stale "~27 dB" beacon and "~46 dB" LOW comments; the coding notes of Ch 5 (no interleaving, no randomiser, RS field and G2 inversion).
4. Decide whether the symbol rates and bandwidths should count the ASM (+0.31 %) in the configuration and manual, or stay as now.
5. The three C2O tools (rflink, antpat, spurscan) are not built; Appendix C runs their benchmark cases with in-volume scripts. openEMS, NEC, scikit-rf, satlink-rx and gr-satellites cross-checks remain to be run when installed.
6. Figures use DejaVu Sans pending a usable Montserrat build.
7. Style variations left as they are: Chapters 1–4 give answers inline after each problem, Chapters 5–15 in an Answers subsection; reference lists are bulleted in some chapters and plain in others. Harmonise in the layout pass if wanted.
8. Many SOURCES entries are "Listed" (identifier confirmed from a catalogue) rather than "Fetched"; a fuller re-fetch when the web quota allows would raise them.
