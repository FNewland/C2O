# P2 — RF Payloads: independent review and integration

Reviewer and integrating editor's pass, 2026-12-03. Edits were made only inside `books/P2-rf-payloads/`. Nothing was committed. Helper scripts written for the review are in `review/`: `num_scan.py`, `xref.py`, `cite_check.py`, `style_scan.py`, `indep_check.py` (with output `indep_check.out`), `cmp_json.py`, `renum_figs.py`, `renum_we.py`, and `logs/` (stdout of every script run). Skills loaded: systems-engineering, aerospace-finalyear-space-uk.

## 1. Scripts rerun

All 24 analysis scripts (plus the module `ch05_orbit_util.py`) and all 47 figure scripts were run in dependency order from a clean shell (`env -i`, working directory outside the volume, `__pycache__` deleted first). **All passed (exit 0).** The regenerated JSON matched the previous outputs exactly (scripted deep comparison), apart from two keys added at review (below).

Writes outside the volume:
- No script writes outside the volume. `ch14_yfactor.py` imports `tools/testlevels` and `tools/c2o_core`, which could have created `__pycache__` in `tools/`. Added `sys.dont_write_bytecode = True` before those imports. A file-system check after the reruns found no new files under `sim/`, `tools/` or `books/kit/`.
- Matplotlib's font cache was pointed into the volume during the runs (`MPLCONFIGDIR`) and then deleted. The shared `/tmp/figgen` was not used.

Script changes:
- `ch11_gnssr.py`: added `ddm_share_HIGH_refined_pct` and `ddm_share_LOW_refined_pct`, read from `ch05_adc_sdr.json`, so that Chapter 11 can use the refined downlink capacity (see §3).
- Figure scripts renamed to match the renumbered figures (§3); their `save()` names were updated and checked with a script.

## 2. Numbers

**Scripted cross-check.** `review/num_scan.py` pulls every number with three or more significant figures from the 15 chapters (2898 numbers, years excluded) and looks for it, at the precision quoted and allowing SI-prefix scaling, in the 24 JSON outputs and the script logs. 2841 matched (98 %). I read all 57 that did not match: every one is an input constant or a cited value, not a computed result. Examples are the 97.39° inclination, μ, 61.44 MS/s, the channel 75/76 frequencies, TROPICS channel centres, 1378.5/1588 bit/s (`ttc.yaml` comments), message counts quoted from ERIKSEN2019, and HDLC and CRC bit patterns. The same scan over `analysis/NUMBERS_ch*.md` matched 1222 of 1231; the 9 misses are again inputs. The match is loose (any output anywhere), so I also checked every headline result in each chapter summary and in Appendix F against its named JSON key or by hand. No mismatches between the text, the scripts and the NUMBERS logs were found.

**Independent recomputations (25, all pass).** `review/indep_check.py` recomputes each result by a different route from the author's:

| Result | Book | Reviewer's route | Reviewer |
|---|---|---|---|
| Footprint fraction / area (WE2.2) | 3.73 % / 1.90 × 10⁷ km² | Monte Carlo on the sphere (4 × 10⁶ points) | 3.730 % / 1.902 × 10⁷ |
| AIS horizon power / C/N (WE2.3) | −110.0 dBm / 19.3 dB | linear units, Friis | −109.99 / 19.25 |
| Max Doppler at 162 MHz (WE2.4) | 3.81 kHz | numerical range-rate of a circular pass | 3.815 |
| Doppler rate overhead (WE2.4) | 56.5 Hz/s | closed form under the book's convention; numerical on a self-consistent orbit gives 58.0 (see §8) | 56.54 |
| T_sys baseline / with pre-LNA LPF | 371.3 / 397.9 K | explicit noise-power bookkeeping stage by stage | 371.32 / 397.88 |
| 7th-order Butterworth rejection at 437.5 MHz | 39.1 dB | scipy analog prototype | 39.10 |
| Ideal 12-bit SNR; processing gain | 74.0; 30.9 dB | quantised-sine simulation; ratio | 74.01; 30.90 |
| NEΔT 183 GHz what-if | 0.197 K | Monte Carlo of χ² power estimates | 0.198 |
| SAR v_s, v_g, δ_a, R at 30° | 7616 m/s, 7042 m/s, 1.48 m, 585.2 km | own spherical geometry | 7616, 7042, 1.479, 585.2 |
| SAR NESZ at 30° | −17.8 dB | radar equation written independently | −17.81 |
| Y-factor bracket for ±0.2 dB ENR | 380.0–416.6 K | inverted Y equation | 380.0–416.7 |
| SAR take: current, bus voltage | 72.1 A, 28.74 V | quadratic P = (V − IR)I root | 72.14, 28.73 |
| RO clock error 12 ppm × 60 s | 216 km | direct | 215.9 |
| ADS-B nadir C/N (3 dBi) | 17.5 dB | linear units | 17.48 |
| OBC second harmonic offset | 1.975 MHz | direct | 1.975 |
| M.2084 capacity, published method (Ch. 6) | 1405 ships | by hand from P₁,₁ and M | 1405.7 |
| Ch. 2 problem answers 2.1, 2.3, 2.6, 2.8; Ch. 5 problem 5.4 | as printed | by hand | agree |

**Mismatches fixed.** None of the computed values in the text was wrong. Two inconsistencies of use were fixed:
- Chapter 11 measured the DDM data volume against the H5 upper bound (370.8 MB/day, "70 % of HIGH"), although Chapter 5 had replaced it (P2-DR-06). The text and problem 11.7 now use 196.4 / 30.9 MB/day (132 % / 836 %) and keep the upper-bound figure for comparison. Recorded in `NUMBERS_ch11.md`.
- Chapter 1 (Table 1.4 and P2-DR-02) quoted only H5. It now points to the refined 24.4 % (P2-DR-06).
- NUMBERS.md H5: independent check (b) said station overlap was negligible. Chapter 5 shows 3015 s/day of overlap, so I added a review note. A3 in NUMBERS.md named a non-existent `14_per_curve.py`; it now names `ch14_per_curve.py` and the 9.9 dB C/N at 20 % PER.

## 3. Consistency

**EOSAT-1 values against `sim/configs/eosat1/` and the series baseline.** I checked 513 km, 97.39°, 12.0 / 12.40 kg, 100 Wh, 28.8 V, internal resistance 0.05 Ω, 2025 / 2200 MHz, S-band PA 1/2/5 W, beacon 437.5 MHz 1.0 W, rates 1/16/128 kbit/s, 20 000 MB in 8 segments, five stations with 5° masks, 12 ppm clock, 3-year life, the 80 MHz OBC (baseline extension) and the O1 log values (51.5 passes/day, 26.8 % contact duty, 79.3 min maximum gap). All agree. `00_baseline_check.py` reads the configs directly and passes.

**Cross-references** (`review/xref.py`). All figure files referenced exist, and all section, chapter and appendix references resolve. "O1, Chapter 17" was checked against O1.
- Figures renumbered in order of first reference, with files and scripts renamed: Chapter 2 (2.3→2.1, 2.1→2.2, 2.2→2.3), Chapter 3 (gain-aperture 3.1, isoflux 3.2, patterns 3.3; the isoflux block moved before the pattern block), Chapter 9 (calibration 9.1, bands 9.2, NEΔT 9.3; a forward reference in §9.2.2 reworded), Chapter 11 (3→1, 1→2, 2→3), Chapter 12 (2↔3), Chapter 15 (1↔2).
- Three figures that had been drawn but never placed were inserted with captions and lead-ins: 10.1 RO geometry (§10.2.1), 12.1 SAR geometry (end of §12.1) and 14.1 verification flow (§14.1.1).
- Every figure and table is now referenced in the text before or at its caption. I added lead-in sentences for 2.3, 2.4, 3.2, 3.3, 4.1, 6.4, 7.3, 9.3, 10.3–10.5, 11.1, 11.2, 12.1, and for the appendix tables.
- Captions were added to four uncaptioned appendix tables (A.4, A.6, A.7 as renumbered, E.1).
- Worked examples were renumbered in order of appearance: Chapter 2 (2.4→2.1, 2.1→2.2, 2.2→2.3, 2.3→2.4), Chapter 3 (3.2↔3.3), Chapter 4 (4.1↔4.2), Chapter 8 (8.4↔8.5), Chapter 15 (15.2↔15.3). The renumbering was applied throughout the chapters, Appendix F, PLAN, NUMBERS, EXTENSIONS and the per-chapter analysis notes. The CHANGES drafting logs keep the old labels.
- Headings were harmonised: "Learning objectives" in every chapter, unnumbered "Summary", and title case for the Chapter 5–8 titles.

## 4. Findings

Provisional IDs were replaced in the chapters: P2-DR-51 → P2-DR-06 (Ch. 5), P2-DR-61 → P2-DR-07 and P2-DR-62 → P2-DR-08 (Ch. 6, Ch. 8). I made the same change in the merged copies in EOSAT1_EXTENSIONS.md. The Appendix F note was updated, and the "Drafted as" column is kept for traceability. All ten findings in the text appear in Table F.1, and every register entry appears in its chapter. There were no duplicates to merge. The register's location column now follows the renumbered worked examples.

## 5. Merges

- `analysis/NUMBERS_ch01–15.md` were appended to NUMBERS.md under "Chapter number logs", by chapter.
- `SOURCES_ch*.md` were merged into SOURCES.md. New section I holds 5 new keys (ECSS-E-10-02, ECSS-E-10-24, ECSS-Q-30-11, ITU-P372 and ITU-P453, the last added at review) plus the "Supports" additions.
- `EXTENSIONS_ch*.md` were appended to EOSAT1_EXTENSIONS.md as proposals pending rulings.
- `CHANGES_ch*.md` were appended to CHANGES.md.
- The per-chapter files are left in place.
- PLAN.md has a new section 0, "The volume as written": chapter list with word counts, six appendices (F added), worked-example and figure tables as written, and deviations. The structure table and the scrambled Chapter 2 figure lines were corrected.

## 6. Sources

Every `[Key]` cited in the chapters is now in SOURCES.md (53 keys). WebFetch of URLs taken from the files was refused by the permission system, so verification went through WebSearch results.
- **ITU-M1371.** Slot and modulation facts confirmed in M.1371-6 (02/2026), which supersedes -5 with the same values.
- **ITU-RR2024 No. 5.340.** The 1400–1427 MHz, 23.6–24 GHz and 86–92 GHz bands were confirmed via ComReg's reproduction of the footnote.
- **ISGPS200.** L2 at 1227.6 MHz, the 3 dBi / 5° / end-of-life condition and 50 bit/s data confirmed in IS-GPS-200N.
- **ANTHES2008.** An open author copy was read. Launch, ~800 km orbits, open-loop tracking and ~2000 soundings a day are confirmed. The paper does not support "fore and aft limb antennas", so Chapter 10 was amended.
- **UNWIN2016.** An open author copy was found, and it is now cited as a source rather than further reading. July 2014 launch, SGR-ReSI, scatterometer validation and land and ice sections confirmed.
- **ZAVOROTNY2014 (closed).** Chapter 11 had summarised land and ice applications from it. That source line now cites UNWIN2016, and the altitude-measurement (altimetry) remark, sourced only to the closed paper, was **removed**.
- **KURSINSKI1997** (open status unconfirmed). The refractivity formula is now cited to **ITU-R P.453** (open; equation 7, 77.6 × 4810 = 3.73 × 10⁵). KURSINSKI1997 remains further reading only.
- **FLORES2019.** Its chapter list was checked. Chapter 12's "Chapters 2–3" was corrected to Chapter 2.
- **Not re-verified at review:** the ECSS listing-page checks and ITU-P372 (fetched by the chapter author).
- **Uncited but listed:** CCSDS-401, ECSS-E-50, ECSS-E-50-02 are marked as further reading.
- No citation was left unverifiable.

## 7. House style

`review/style_scan.py` scans the body text, excluding headings, captions, tables and source lines.
- **Before:** 2 "not … but", 1 "is not …; it is", 2 ", not" emphasis frames (plus 3 more found by a manual review of all ", not "), 4 announced counts without a following list, 2 summary closers ("That is why", "This is how"), 1 announced count with prose groups. None of the brief's stock words appeared in its proscribed sense. No US spellings were found apart from the "power meter" instrument and proper names.
- **After:** 0 hits, except "Three properties … make this work" in §11.1, which is followed by a numbered list and allowed by the brief.
- **Fixes:** all hits were fixed by rewriting the sentence. "toward" was normalised to "towards".
- **Em dashes:** 16 in about 85 000 words of body text (0.19 per 1000), under the 1 per 1000 target. The 6 in the front matter are in the part labels.
- **Format:** figure and table captions follow the brief's format (script-checked), and source lines use `*[Source: …]*`.

## 8. Technical review and corrections

I read the worked examples, derivations and problem sets with a final-year examiner's eye. The chapters are technically sound: derivations are complete, every worked example states inputs, method, result and checks, and every chapter has problems with numerical answers. Corrections and additions:

- **Ch. 2, WE2.4 (Doppler).** The inputs combine a semi-major axis of 6871.9 km from the TLE mean motion (500.9 km above the sphere) with the configured 513 km altitude, and the text did not say so. Added a note stating the convention: speed from the mean motion, geometry from the configured altitude. On a self-consistent orbit the overhead Doppler rate would be 58.0 Hz/s, not 56.5 Hz/s; the maximum Doppler changes by less than 0.1 %.
- **Ch. 10.** The COSMIC description was corrected to what the source supports (see §6).
- **Ch. 11.** The refractivity source was corrected, the data-volume shares were updated (§2), and the land and ice paragraph was re-sourced.
- **Ch. 1.** The P2-DR-02 options now state the refined HIGH share.
- **Missing figures.** The RO geometry, SAR geometry and verification flow figures were inserted (§3).

The following were checked and found correct:
- the Ch. 6 collision model and its M.2084 benchmark (1405 ships by hand);
- the Doppler-rate closed form $aR_e\omega^2/h$;
- the NESZ expression;
- the radiometer gain-fluctuation crossover at 50 ms;
- the 7th-order filter rejection;
- the protoflight TVAC range (±10 K beyond −20/+50 °C);
- the overcurrent threshold of 0.18 A;
- the Rayleigh–Jeans error at 183 GHz.

Front matter, back matter (About, Licence, AI statement, Colophon) and Appendices A–F exist and agree with the chapters: ten findings, six appendices, scripts and tools as described.

## 9. Summary of the pass

| Item | Result |
|---|---|
| Scripts rerun | 24 analysis + 47 figure scripts: all pass; outputs reproduce; one bytecode guard added |
| Numbers checked | 2898 chapter numbers scanned (98 % matched to outputs; the rest verified as inputs); all summary headlines checked; 0 computational mismatches; 3 inconsistent uses fixed (Ch. 1, Ch. 11, NUMBERS H5/A3) |
| Independent recomputations | 25, all pass (table in §2) |
| Sources | 53 keys, all cited keys present; 8 entries verified or upgraded at review; 1 content attribution to a closed source removed (ZAVOROTNY2014 altimetry remark); 1 replaced (KURSINSKI1997 → ITU-P453); 1 claim removed as unsupported (COSMIC fore/aft antennas) |
| Style hits fixed | 15 sentence rewrites; 46 "toward" → "towards"; 0 remaining hits |
| Cross-reference fixes | 16 figures renumbered in six chapters (files renamed), 3 figures inserted, 9 worked examples renumbered, 4 appendix tables captioned, 1 appendix table renumbered, about 30 lead-in references added |
| Technical corrections | Doppler-rate altitude convention stated; COSMIC and GNSS-R source corrections; downlink capacity use harmonised |

## 10. Open items for the author

1. Rule on findings P2-DR-01 to P2-DR-10 (Appendix F), in particular whether to replace H5's HIGH figure by 196.4 MB/day (P2-DR-06), which would let Chapter 1 drop the upper bound.
2. Altitude convention (§8). The volume takes speed from the TLE mean motion (a = 6871.9 km) and geometry from 513 km. D3 owns the explanation (SGP4 mean altitude 505.8 km); a series ruling on which value analyses should use would remove the mixed convention from Chapters 2, 9, 11 and 12.
3. KURSINSKI1997 and ZAVOROTNY2014 remain further reading of unconfirmed or closed access. An open GNSS-R tutorial would let Chapter 11 cite applications more fully.
4. ECSS keys were checked against the ECSS listing page only. Confirm revision dates at the next pass.
5. The PLAN's original per-chapter figure and script names (sections 3–5) are kept as drafted. Section 0 is the record of what was built.
6. E1's `rf_payload` load-shed threshold (28.6 V suggested in `EXTENSIONS_ch01.md`) and the E7 SID/command allocations await the editor and the simulator maintainers.
7. Em-dash density is well under target, and some chapters have none. No action needed unless the author wants a more uniform voice.
