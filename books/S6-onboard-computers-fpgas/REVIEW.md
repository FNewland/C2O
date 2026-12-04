# S6 — Independent review and integration, 2026-12-04

Reviewer and integrating editor for *On-board Computers: Hardware and FPGAs*. I did not draft any chapter. Read first: `books/kit/DRAFTING_BRIEF.md`, `books/kit/EOSAT1_SERIES_BASELINE.md`, PLAN, SOURCES, NUMBERS, EOSAT1_EXTENSIONS, CHANGES and every `analysis/CHANGES_*`, `NUMBERS_*`, `SOURCES_*`, `EXTENSIONS_*`. Skills loaded: systems-engineering, aerospace-finalyear-space-uk. All edits are inside this folder; nothing in `sim/`, `tools/`, `books/kit/` or other volumes was changed; no git commit.

Reviewer tools written for this pass (all in `analysis/review/`): `xref_check.py` (figure, table and section references, numbering, files), `renumber_figs.py` (figure renumbering with file renames), `style_scan.py` (brief §6 scan), `numbers_check.py` (text numbers against script output and number logs; output `numbers_check_output.txt`), `independent_checks.py` (independent recomputations; output `independent_checks_output.txt`). Scratch files and run logs are in `analysis/_scratch/`.

## 1. Scripts rerun from a clean shell

Every script was run with `env -i HOME PATH LANG PYTHONDONTWRITEBYTECODE=1`, from `/tmp` as working directory, so that no script depended on the caller's directory or environment. Logs are in `analysis/_scratch/logs/`.

| Group | Scripts | Result |
|---|---|---|
| Baseline | `00_baseline_check.py` | pass; output identical except the timestamp |
| Ch 1–4 | `ch01_hk_data_rate`, `ch02_redundancy`, `ch02_trade_can_spw`, `ch02_bus_switchover_check`, `ch03_cpu_budget`, `ch03_processor_trade`, `ch04_boot_timeline` | pass; outputs identical |
| Ch 5–8 | `ch05_secded`, `ch05_memory_map`, `ch05_problems`, `ch06_can_load`, `ch06_problems`, `ch07_radiation`, `ch07_problems`, `ch08_mitigation`, `ch08_problems`, `ch05_08_numbers_md` | pass; JSON and NUMBERS_ch05–08 identical |
| Ch 9–11 | `ch09_clock_budget`, `ch09_cuc`, `ch10_fpga_trade` (Yosys), `ch11_fpga_scrub`, `ch11_tmr_overhead` (Yosys + nextpnr, 5 seeds) | pass; identical |
| Ch 12 | `ch12_fpga_flow` (GHDL, Icarus, Verilator, cocotb, Yosys, nextpnr, SymbiYosys; 456 s), `ch12_problems` | pass; every functional, formal, synthesis and campaign result identical; only wall-clock times differ (Icarus/Verilator ratio 297.8 against the recorded 183.7, under load). The recorded `results_ch12.json` was restored so text and file agree; the rerun is kept as `analysis/_scratch/results_ch12_rerun_2026-12-04.json`. The text already states that the times are machine-dependent and that only the order of magnitude matters. |
| Ch 13–14 | `ch13_junction_temp`, `ch13_derating`, `ch13_parts_count`, `ch13_heat_telemetry` (simulator), `ch13_problems`, `ch14_injection_campaign` (simulator, 71 s), `ch14_memory_check`, `ch14_test_levels` (`tools/testlevels`), `ch14_problems` | pass; identical |
| Appendices | `A_datasheet.py`, `B_codes.py` | pass; regenerated appendices identical before my edits |
| Figures | all 47 `figures/scripts/fig_S6_*.py` | pass, no warnings |

**Scripts that wrote outside the volume, now fixed.** `ch12_fpga_flow.py` created its SymbiYosys shims in `/tmp/hdlbin`; `ch13_heat_telemetry.py`, `ch14_injection_campaign.py` and `ch14_memory_check.py` sent simulator dumps to `tempfile.mkdtemp()` in `/tmp`. All four now write under `analysis/_scratch/`. Running with `PYTHONDONTWRITEBYTECODE=1` keeps the simulator packages under `sim/` free of `__pycache__` files. (A stale `/tmp/hdlbin` from the drafting run still exists; nothing uses it now.) Matplotlib's own font cache in `~/.cache` is library state, not script output.

Script changes in this pass: the four path fixes above; `ch01_hk_data_rate.py` prints the all-eleven-structure store case (§3); `ch08_mitigation.py` adds the Reed–Solomon (12,8) uncorrectable-word rates (§3); `A_datasheet.py` updated for E2, E4, E11 and the finding references; docstrings and output names of the 13 renamed figure scripts.

## 2. Numbers

**Scripted comparison.** `numbers_check.py` extracts every number with three or more significant figures or a decimal point from Chapters 1–14 (2 292 tokens after excluding citation keys, section, figure and identifier numbers and years), and looks each up, at its printed precision, among the values its chapter's scripts produced (JSON and output logs) and in its `NUMBERS_chNN.md`. Matched: 2 110 (2 046 to script output, 1 899 to the number logs, most to both). The 182 unmatched were read one by one: they are inputs and data-sheet facts (513 km, 12.40 kg, 1.6 × 10⁻⁸ cm²/bit, VDD 1.65 V), standard numbers (NASA-STD-8739.10, CCSDS 133.0), problem numbers, rule IDs (5001, 5003), and values quoted from another chapter (Ch 1 quoting Ch 2 and Ch 13, Ch 14 quoting Ch 12 and Ch 13), each of which I traced to its own chapter's results. One cross-chapter quote was wrong (Ch 14, below); no other number disagreed with its script.

**Headline results of each chapter summary**, checked against script output (and, where marked †, recomputed independently in §2.1): Ch 1 1 737.0 bit/s, store history†; Ch 2 0.99804†, 0.94876, 3.95 vs 2.85; Ch 3 100 vs 35 DMIPS, 55 %, 3.95 vs 3.80; Ch 4 280 µF†, 40 s, 6.2 s; Ch 5 7 839 / 148 941 patterns, 69 % triple miscorrection†, 12 097 P/E cycles; Ch 6 55 + 10s†, 0.31 %, 20 m, 28.6 µs; Ch 7 24.5 / 6.82 / 3.15 krad(Si), 13.6†, 0.02–0.23 /day, 13.0 /day; Ch 8 1.58 × 10⁵ yr†, 6.6 × 10⁻⁵, 1.5†, 47 /yr, factor 6.7†, 0.71†, 3.86 days; Ch 9 1.04 s/day, 43.2 s/day, 15.26 µs, 2136†, 1.7–7.0 ms†, 0.58 s; Ch 10 96 Mbit/s†, 8.1 instructions per pixel†, 3.90 vs 3.35, 21 vs 11 LUT4; Ch 11 80 days, 137 s†, 4.0 × 10⁻⁵, 31.25 ms, 0.57/0.70 Fmax; Ch 12 29 bits†, 68 cells, 53.9 MHz, 4.37×; Ch 13 3.46 / 2.49 W, 88.0 °C†, 2 528 FIT, 0.99768 / 0.99706†; Ch 14 8.19 grms, −22.6/+43.0 °C, 3.00/Φ, 299 and 2 302 injections†. All agree.

**Mismatches found and fixed in the text**

| Where | Problem | Fix |
|---|---|---|
| Ch 1 §1.3.3, R-OBC-02, Table 1.3, summary | Store history 132 min (factor 1.67) computed without the beacon SID while the text says "all structures"; Ch 5 gives 2.17 h with all eleven | Script prints the all-eleven case: 2.300 packets/s, 130 min, 1.62 MiB, factor 1.64; text, table, summary and NUMBERS_ch01 updated |
| Ch 13 WE13.3 sanity check | Said 2 528 FIT "lies between" 1 500 and 2 000 FIT | Rewritten: it lies above both, lowering the c = 0.99 pair from 0.99804 to 0.99706; R-OBC-03 still met |
| Ch 14 Table 14.1, R-OBC-03 | Quoted 0.99768 (perfect switch) against a requirement analysed with c = 0.99 elsewhere | 0.99706 with c = 0.99 |
| Ch 13 summary | 0.99768 without its basis | "with a perfect switch and 0.99706 with c = 0.99" (see §8) |
| Ch 1 R-OBC-03 and Table 1.3 | Only the assumed-rate value; 40 s stated without the integrated-simulator caveat | Adds 0.99706 at the Ch 13 rate and "40 s on the OBC model (S6-DR-20)" |
| Ch 8 §8.1, §8.4.2, §8.5 | "About 50 s" of outage after a watchdog bite or latch-up trip (the baseline H4b value that S6-DR-05 corrects); "waits 10 s … checks CRC for 10 s" | 40 s from the hang, 10 s from the bite; one 10 s timer; S6-DR-20 caveat |
| Ch 9 WE9.3 check | 0.16 ppm × 12 h does not give the 7.1 ms implied by 17.1 ms | 0.164 ppm, with its derivation |
| NUMBERS.md H4b, H7 | Superseded planning values | H4b marked corrected to 40 s / 20 s (S6-DR-05); H7 annotated with the Ch 7 values |

### 2.1 Independent recomputations

`analysis/review/independent_checks.py`, 27 checks, all pass (output in `independent_checks_output.txt`). Each takes a different route from the author's script:

| # | Result | Author's route | Reviewer's route | Agreement |
|---|---|---|---|---|
| 1 | Cold pair R(3 y) 0.99804 (Ch 2) | closed form | numerical convolution integral of the standby model | 0.998036 |
| 2 | SEC-DED uncorrectable words 6.35 × 10⁻⁶ /yr (20 min), 4.57 × 10⁻⁴ (24 h), 1.50 over 3 y unscrubbed (Ch 8) | stable Poisson + T²/2W | exact Poisson with expm1, independent code | 4 figures |
| 3 | P(emergency from isolated reboots) 0.71 (Ch 8) | Poisson tail | Monte Carlo, 2 × 10⁶ histories | 0.715 |
| 4 | Hold-up 280 µF for 10 ms (Ch 4) | energy formula | time-stepped constant-power discharge 24 → 18 V | 9.996 ms |
| 5 | CAN worst-case frame 55 + 10s bits (Ch 6) | Davis et al. formula | bit-level stuffing of the worst-case pattern, s = 0 and 8, plus random search | 55 and 135 |
| 6 | CUC rollover 2136 (Ch 9) | 2³² s in Julian years | calendar arithmetic | 2136 |
| 7 | Light time 7.04 ms at 5°, 1.7 ms at zenith (Ch 9) | — | slant-range geometry | 7.041, 1.711 ms |
| 8 | Ground speed 7.04 km/s; one GSD = 4.74 ms (Ch 9) | √(μ/r)·R_E/r | from the TLE mean motion | 7.06 km/s, 4.73 ms (0.3 %) |
| 9 | (39,32) SEC-DED: all singles corrected, all doubles flagged, 6 332 triples miscorrected (Ch 5) | author's matrix | separately coded syndrome decoder, exhaustive | identical |
| 10 | Focal-plane 95.94 Mbit/s; 8.1 instructions per sample (Ch 10) | script | direct arithmetic | identical |
| 11 | Simplex outage 137 s/yr at 60 s scrub (Ch 11) | ΛT/2 | Monte Carlo of upsets and repair times | 137.7 s |
| 12 | Board τ = 525 s; Tj 88.0 °C (Ch 13) | closed form | explicit time stepping to 1 − 1/e | 525 s |
| 13 | 299 and 2 302 zero-failure injections (Ch 14) | logarithm | integer search on the binomial | identical |
| 14 | Watchdog counter 29 bits (Ch 12) | log₂ | integer bit length | 29 |
| 15 | TMR unreliability reduction 6.7 (Ch 8) | 3R² − 2R³ | Monte Carlo of module lifetimes | 6.77 |
| 16 | Cold pair at 2 528 FIT, c = 0.99: 0.99706 (Ch 13) | closed form | numerical integral | 0.99706 |
| 17 | RDM 13.6 krad(Si) (Ch 7) | product | product (dimensional check) | 13.64 |

New number from the review: the Reed–Solomon (12,8) flight code on SDRAM (three of twelve nibbles hit between scrubs) gives 8.1 × 10⁻¹⁵ uncorrectable words a year at the simulator rate with a 20-minute scrub, 2.0 × 10⁻¹² per worst-week event, and 1.0 × 10⁻⁸ per worst week with a 24-hour scrub. Computed in `independent_checks.py` and in `ch08_mitigation.py` (same values), recorded in NUMBERS_ch08 and added to Ch 8 WE8.1.

## 3. Consistency

- **EOSAT-1 values.** Spot-checked against `sim/configs/eosat1/` through the scripts that read them (all 47 figure and 33 analysis scripts load the YAML directly) and Appendix A (regenerated from the configs): 513 km, 97.39°, 12.40 kg, 30 s watchdog, 12 ppm, 10 s auto-boot, 18 000-packet HK store, 1 024-byte dump limit, OBC 3 W, `reboot_count > 4`, SEU 1.5 × 10⁻⁴ s⁻¹. Series baseline positions (3-year sizing case, GR712RC at 80 MHz, 30 s, 12 ppm, simulator SEU rate as a training rate, 2.5 mm minimum shielding with 1/2.5/4 mm sensitivity) are followed throughout.
- **E2, the SDRAM code.** Chapters disagreed (Ch 4 and the data sheet: Reed–Solomon 32 + 16; Ch 5 and Ch 8: (39,32) "as E2 states"). Settled: RS on SDRAM is the flight code (E2 rewritten, as D3 assumes); (39,32) SEC-DED is the teaching code and the conservative bound, and is the size of the GR712RC's SRAM/PROM code. Ch 5 §5.2.3 and its introduction, Ch 8 WE8.1 (inputs and a new paragraph with the RS numbers), Ch 4 §4.1 and Appendix A updated.
- **TID requirement.** Ch 1 R-OBC-05 and Table 1.3 now point to S6-DR-12 (≥ 14 krad(Si) proposed); Ch 3, Ch 14 and Appendix A agree.
- **ABC in Yosys (Ch 10).** The claim that the YoWASP build lacks ABC was wrong (Ch 12 runs the default ABC9 script: 12 LUT4). Ch 10 now says `-noabc` was the setting used and gives both counts with a pointer to §12.4.1.
- **CPU target.** S6-DR-03 judged EMERGENCY against a 50 % target that R-OBC-01 applies to NOMINAL only; Ch 3 now states that the requirement as written is met and what option (a) would change.
- **Extension identifiers.** Chapter files used clashing labels (Ch 8 "E11", "E12"; Ch 11 "E11-1/2"; Ch 9 "E9-1…3" against E9). Volume IDs assigned in EOSAT1_EXTENSIONS.md: E11 power tree and latch-up protection, E12 reliability placeholders, E13-a…c time hardware, E14-a/b payload FPGA telemetry and SRAM-alternative values. Appendix A uses E11.
- **Figure numbering.** Captions were out of order of first appearance in Chapters 1, 5, 6, 7, 9 and 13. Renumbered by `renumber_figs.py`; the PNG files and their scripts were renamed to match (`fig_S6_<ch>_<n>_…`), and the 13 script names cited in captions, PLAN and CHANGES files were updated. All 47 figure files referenced exist.
- **Worked examples.** Ch 13's examples appeared in the order 13.2, 13.1, 13.3; renumbered (13.1 derating, 13.2 junction temperature) with problem references and script docstrings. "WE n.m" labels (Ch 1–4, Ch 8) replaced by "Worked example n.m", and the title formats of Ch 9–14 made to match Ch 5–8.
- **Table and figure references.** Eleven tables (1.1, 2.1, 5.1, 5.2, 6.1–6.4, 7.1, 7.2, 8.1) and four figures (11.3, 12.4, 13.1, 14.3) were never cited in the text; each now is. Ch 1's forward reference to Table 1.2 before Table 1.1 removed; Table 14.2 is now cited before Table 14.3. `xref_check.py` reports no dangling figure, table or section reference (Appendix C's "Table 2.4-4" is a GEVS table).

## 4. Design-review findings

`analysis/dr_renumber.py --apply` mapped the provisional IDs in Chapters 5–11 to the final register (21→08, 22→09, 23→10, 24→11, 25→02, 26→12, 27→13, 28→14, 29→15, 90→16, 91→17, 92→18, 93→19). "(provisional number)" removed from Chapters 1–4. The duplicate CAN finding in Ch 6 (provisional S6-DR-25) is merged into S6-DR-02: Ch 6 keeps its bus-level points as a paragraph that refers to Chapter 2. Appendix E: the "in chapter as" column and the note on the clashing 21/22 labels are removed; Chapter 8 added to S6-DR-02's chapters. Finding blocks now share one format (`> **S6-DR-nn. Title.**`). Check: the set of IDs in the chapters equals the register, S6-DR-01 to S6-DR-22, with no provisional ID left; "listed in analysis/CHANGES_chNN.md" pointers replaced by Appendix E.

## 5. Merged files

NUMBERS.md (chapter logs 1–14 appended), SOURCES.md (§10 from SOURCES_ch*), EOSAT1_EXTENSIONS.md (chapter proposals, reviewer renumbering table, E2 and E4 notes), CHANGES.md (chapter logs). Per-chapter files left in place. PLAN.md: new section "The volume as written" (files, words, figures, tables, worked examples, problems), Appendices A–E, deviations from the plan.

## 6. Sources

57 distinct keys are cited in the chapters; all are in SOURCES.md. No chapter cites an item of the §9 "wanted" list, and no content comes from a closed source. Entries flagged by authors:

- **[AMD-PG036]** (Ch 11 details unconfirmed by its author): verified on the guide's *Initialization* and *Correction* pages (ICAP, frame-level ECC computed by readback, correction by repair or by frame rewrite). The landing page itself was refused by the fetch permission system in this session.
- **[Davis-2007]**: title, authors and DOI confirmed by WebSearch (publisher, White Rose eprint 2423, York page); the Springer page could not be fetched, so the open-access licence is not re-confirmed; the White Rose copy keeps it "Open".
- **[MIL-HDBK-217F]**: second (open) URL added as the Ch 13 author recommended.

No citation was removed. Details in SOURCES.md §11.

## 7. House style

`style_scan.py` (reversal frames, "is not … it is", ", not", label-colon reveals, announced counts, summary closers, stock words, US spelling, em-dash density outside headings and captions) plus manual greps for "which is why", "is the reason", "what matters is" and "not only". Hits fixed by rewriting: 7 ", not"/"not … but" reversals (Ch 2, 3, 4, 12, 13, 14, App D), 9 announced counts (Ch 6, 7, 8, 10, 12, 13 ×2, 14 ×2, App C), 14 "which is why / is the reason / what matters is" closers (Ch 1, 2 ×4, 3 ×2, 7, 9, 11, 12 ×2, 14, back matter), 1 colon reveal (Ch 2). Remaining scan hits are deliberate: "Robustness measures" (the NASA SST-SOA section title), "Five questions…" followed by its numbered list, and proper names (ECSS "Standardization", GEVS "generalized"). Em dashes in prose: 0 to 1.2 per 1 000 words per chapter; the front matter's part titles are headings. No sentence of 10 words or more is repeated across chapters except the outcome-list lead-in. Figure and table captions all follow the brief's format (`**Figure N.M** — …` after the image, `**Table N.M** — …` directly before the table); headings follow `# Chapter N — Title`, `## N.M`, `### N.M.K`.

## 8. Technical review (examiner's reading)

Read in full or in their derivation-heavy sections: Ch 2 §2.2 (all reliability derivations re-derived: hot and cold standby integrals, the second-order unreliability expansion, 2-of-3 crossover and MTTF, standby MTTF), Ch 8 §8.2 (Poisson scrub model, approximation, Monte Carlo and Sturesson benchmark), Ch 9 §9.4 (time-tag budget), Ch 11 §11.2 (scrub model and the TMR partition rate Λ²T/3G, re-derived), and the summaries, worked-example results and answers of every chapter. Corrections:

- Ch 8 WE8.1 checks: "Ratios behave as the T² law requires" for scrubbed memory, where the dependence is linear in T; reworded (the T² law is for unscrubbed memory, as §8.2.2 says).
- Ch 8 §8.5 boot ladder and §8.1/§8.4.2 outage times (above).
- Ch 8 WE8.1: the flight code's numbers added so the scrub decision is shown on the code the hardware uses.
- Ch 13 WE13.3 sanity-check logic (above); Ch 3 / Ch 1 CPU-target premise (above); Ch 10 ABC statement (above); Ch 9 frequency-estimate term (above).
- Back matter AI statement now mentions the independent review pass.

Every problem in Chapters 1–14 has an answer (Ch 1–11 inline, Ch 12–14 in an answers list). Front matter (title, how to use, EOSAT-1, numbers and findings, conventions, using the C2O tools), back matter (About, Licence, Acknowledgement of Generative AI, Colophon) and Appendices A–E exist and agree with the chapters (twenty-two findings; appendix list A–E).

## 9. Open items for the author

1. Rule on the 22 findings of Appendix E, in particular S6-DR-02 (CAN switch-over), S6-DR-05 (H4b, and O1 Ch 17 §17.8), S6-DR-12 (≥ 14 krad(Si)) and S6-DR-20 (integrated simulator never auto-boots after an in-application reset).
2. Scrub period for the series: S6 keeps 20 min, D3 proposes 24 h; with the RS flight code both are ample (§2.1). Editor to pick one value.
3. Confirm E2 as settled here (RS on SDRAM, three ×16 devices) and the new extension IDs E11–E14.
4. Margin policy behind the 50 % CPU target (S6-DR-03) and the 2 000 FIT placeholder now superseded by 2 528 FIT for the OBC board.
5. Junction temperature rests on an assumed θcb (8 K/W); the radiation test plan uses an illustrative cross section and flux; Figure 9.1 uses synthetic oscillator noise. Replace with data-sheet values when parts are named.
6. Tools `fpga_flow` (T17), `seu-scrub`/`radenv` and `obc-budget` do not exist; Appendix C lists their acceptance cases.
7. Sources still wanted (SOURCES §9): GR712RC user manual, ECSS-E-ST-50-14C, ESCC 25100/22900, RTG4 and iCE40 data sheets, Bosch CAN 2.0. Three pages could not be fetched in this session (AMD PG036 landing page, Springer page of Davis 2007); the facts they support were confirmed from other pages.
8. D3's 2-year SEL probability (4.65 % vs 4.42 % from its own rate) noted by the Ch 7 author for D3; S6 quotes neither.
