# S6 — Change log

## 2026-12-15 — Owner rulings of 15 December 2026: findings recorded between volumes

- **OBC hot limit.** §1.3.3 (Worked example 1.1, step 6) and the paragraph of Appendix E on series findings state that the +70 °C red and 65 °C FDIR values quoted from `mcs/limits.yaml` and `fdir.yaml` disagree with `tcs.yaml`, which owns the limit at +50 / +60 °C (S2-DR-21). R-OBC-06 is unchanged.
- **Chapters 5 and 6 rerun.** `ch05_memory_map.py`, `ch05_problems.py`, `ch05_secded.py`, `ch06_can_load.py`, `ch06_problems.py` rerun, all exit 0. SID 9 is 44/63 octets; all-structures figures changed: 219.925 B/s (text: 220), 1 241 cycles (was 1 238), 23.8 frames/s (23.6), 2 526 to 3 069 bit/s (2 517 to 3 057), 176.2 data bytes/s (175.7), 2.5 % at 125 kbit/s (2.4 %). `analysis/NUMBERS_ch05.md`, `NUMBERS_ch06.md` regenerated (hand-added note of 15 December kept) and the same rows replaced in `NUMBERS.md`. Default-structure values and problem answers unchanged. Figures 5.3 and 6.2 not redrawn.

## 2026-12-15 — Review against the GenCube research and the owner rulings of 15 December

Findings of `15c_books_S5_S6_S7_S8.md` (S6 rows) applied. English only: no French copy of this volume exists.

- **Legal notice (S6-15).** Series notice added to `00_front_matter.md` between the `legal-notice:v1` markers, under `# Notice`; pointer in §10.2.2.
- **Export statements (S6-13, S6-14).** §10.2.2: the item 5504.2.g paragraph number and thresholds marked to be confirmed against SOR/89-202; new paragraph on the EU export side of the GR712RC, marked to be confirmed with the seller.
- **Wet mass (S6-18).** 12.378 kg in the front matter and §1.3.1 (`prop.yaml`).
- **Command sets (S6-11).** §2.1.2 reworded: the command set is the maker's own and often available only under its terms.
- **CANopen (S6-12).** Removed from the EOSAT-1 baseline, following the configuration, which names a dual CAN bus and no higher layer (nothing in `sim/` or S7 implements an object dictionary). §6.2.3 keeps CANopen as the optional higher layer of ECSS-E-ST-50-15C and says where it fits; Table 6.3, Appendix A and extension E6 no longer specify it. The status of the layer in the standard is marked to be confirmed against its body.
- **Stack mounting (S6-10).** §13.4.1, Figure 13.3 (caption and script label, figure regenerated), Appendix A and extensions E10/E10-d now say four corner standoffs, as S1 Chapter 6 and S2 Chapter 5 do; card-edge clamps are named as a different design that EOSAT-1 does not use.
- **Stack conductance (S6-05), new finding S6-DR-23.** §13.3.1 and Appendix E: the 5.0 K rise against published measurements near 0.05 W/K; rise at 0.6, 0.30 and 0.05 W/K (5, 10, 60 K) from a new block in `analysis/ch13_junction_temp.py` (rerun); the measurement that would settle it. `tcs.yaml` unchanged (owner ruling). Appendix A row annotated; review checklist row extended.
- **Grounding (S6-06).** §13.5.2: the mounting-hole tie as an order option and an incoming measurement; classes in new §6.9.5, with V1 Chapter 8 for readings and criteria.
- **Supply of a bought computer (S6-07).** One sentence in §4.1.
- **New sections.** §6.8 The stack connector and vendor compatibility (what PC/104 means on a CubeSat; why boards may not stack, by function class; the neutral backbone profile with the GC-A pins and the ISO 17981 common pins in Table 6.5, LibreCube and OreSat as open examples; a pin-by-pin check). §6.9 Bus rules for mixed stacks (CAN terminations, I²C pull-ups, masters and addresses, CSP and makers' protocols, voltage classes, grounding classes). §14.2.1 Adapter and test-bench boards, with a first power-up sequence for bought boards. §3.6.2 and Table 3.6, what arrives with a bought computer (S6-16). Problems 6.9 and 6.10; learning outcome 6 of Chapter 6; pointers from §2.1.2 and §2.5. No maker's pin table is printed.
- **Not changed.** S6-17 (fine). S6-09: chapters 10 to 12 were not compared, as the research has nothing to test them against. S6-19: see the next item. `sim/` untouched.
- **Housekeeping rate (S6-19, second pass).** 1 759.4 bit/s with all eleven structures enabled, as S7. The earlier 1 737.0 bit/s counted the SID as one octet (the simulator packs two, as Chapter 5 already said) and predated the four octets added to SID 9. Scripts `analysis/ch01_hk_data_rate.py` (overhead 19 octets; its check now expects 153 octets for SID 2) and `analysis/ch02_trade_can_spw.py` corrected and rerun, exit 0. Text: §1.3.2 (overhead sentence, Table 1.2, 19.00 MB/day, mean 95.6 octets, boot set 847.7 bit/s, manual NOMINAL 16 % higher, beacon 29 octets and size ratio 2.2, S6-DR-01), Worked example 1.1 (1.64 MiB used, 153-octet worst case 2.75 MB), Chapter 1 summary and answers 1.1 and 1.3; §2.4 (3 122 to 3 794 bit/s on the wire, 0.31 to 0.38 %, full-frame estimate 3 711 bit/s) and answer 2.6 (0.62 to 0.76 %); Appendix E row S6-DR-01; `NUMBERS.md`, `analysis/NUMBERS_ch01.md`, `analysis/NUMBERS_ch02.md`. Unchanged: store history (2.17 h, 130 min, factor 1.64), packets per second, answer 1.4, the trade scores. Not rerun: `ch05_*` and `ch06_*` scripts, whose payload figures predate the SID 9 change (see the note at the end of `NUMBERS.md`).
- **Outline points left for a later pass.** §6.8: an exercise mapping a fictitious board's option sheet onto the profile; a figure of the two headers with the core pins marked. §6.9: a worked CSP address plan. §14.2.1: a drawing of a bench-board position.
- **To be confirmed (markers in the text).** ISO 17981 full text; status of the CANopen layer in ECSS-E-ST-50-15C; item 5504.2.g paragraph and thresholds; EU general export authorisation exclusions; adapter height; licence terms of makers' development kits; the sources of SOURCES.md §12, which were not re-opened.

## 2026-12-01 — Planning pass (issue 1)

Research plan prepared; no chapters drafted.

- **Read.** `books/kit/DRAFTING_BRIEF.md`; `books/README.md`; O1 front and back matter; D1 Chapter 12 §12.3; O1 chapters touching OBDH (Ch 2 §OBDH, Ch 17 §17.8 watchdog narrative, Ch 18 data-handling cards); EOSAT-1 `subsystems/obdh.yaml`, `subsystems/memory_map.yaml`, `memory/memory_map.yaml`, `subsystems/fdir.yaml`, `subsystems/tcs.yaml`, `mcs/pus_services.yaml`, `mission.yaml`, `orbit.yaml`, `manual/04_obdh.md`, `manual/12_time_and_clocks.md`; O1 `NUMBER_LOG.md`; simulator `models/obdh_basic.py`. Skills loaded: systems-engineering, aerospace-phd-space-uk, aerospace-finalyear-space-uk; on-disk references methods/specialty-engineering.md, methods/verification-validation.md, spacecraft-systems-engineering.md, space-environment.md.
- **PLAN.md.** 14 chapters in four parts plus 4 appendices; learning outcomes, section outlines to ###, EOSAT-1 worked examples with inputs, figures with scripts, analysis scripts, problems, source keys and word estimates per chapter; interface table for all 21 other volumes; 8 open questions.
- **SOURCES.md.** 57 references verified on 2026-12-01 (17 ECSS, 2 CCSDS, 12 NASA/DoD, 6 ESA/public, 9 manufacturer and specification, 8 open-toolchain, 3 papers and courses). A list of wanted sources still to verify is at §9; the shared web-search budget for the session ran out before they were checked.
- **TOOLS.md.** Existing `sim/` capabilities mapped to chapters; three new tools proposed: `tools/seu-scrub/` (shared with D3 and D4), `tools/obc-budget/`, `tools/fpga-lab/`.
- **EOSAT1_EXTENSIONS.md.** E1–E10 proposed (GR712RC processor, SEC-DED SDRAM, NV memory split, TID requirement, SEE parameters, bus rates, oscillator, payload FPGA, lab board, board thermal inputs). Three configuration/manual inconsistencies recorded (I1 drift claim in manual 04, I2 watchdog 10 s vs 30 s, I3 reboot logic).
- **analysis/00_baseline_check.py.** 24 numbers (H1–H8) computed from the configuration, each with an independent check; 22 pass, 2 flagged as configuration inconsistencies (I1, I2). Output in `analysis/baseline_output.txt` and `analysis/baseline_results.json`; recorded in `NUMBERS.md`.
- Nothing written outside `books/S6-onboard-computers-fpgas/`; no git commit.


## 2026-12-01 — Chapter drafting passes (merged from analysis/CHANGES_chNN.md)

Merged on 2026-12-04 by the reviewer; the per-chapter files stay in place. Provisional finding numbers in these logs are mapped to final ones in Appendix E and REVIEW.md.

### Chapter 1

#### S6 — Change log, Chapters 1–4 drafting pass (2026-12-01)

This file covers Chapters 1 to 4 together (one agent, one pass); CHANGES_ch02.md to CHANGES_ch04.md point here.

##### Files written

- Chapters: `chapters/01_obc_in_the_spacecraft.md` (7 263 words), `02_obc_architectures.md` (6 394), `03_processors.md` (6 247), `04_inside_the_obc_board.md` (6 984).
- Analysis: `ch01_hk_data_rate.py`, `ch02_redundancy.py`, `ch02_trade_can_spw.py`, `ch02_bus_switchover_check.py`, `ch03_cpu_budget.py`, `ch03_processor_trade.py`, `ch04_boot_timeline.py`, each with `*_output.txt`; JSON for figures (`ch02_redundancy.json`, `ch03_cpu_budget.json`, `ch04_boot_timeline.json`); `NUMBERS_ch01.md` to `NUMBERS_ch04.md`; `SOURCES_ch01.md` (one new reference, ECSS-E-ST-10-02C-R1); `EXTENSIONS_ch04.md` (E2 refinement and drafting assumptions).
- Figures (scripts in `figures/scripts/`, PNG 200 dpi in `figures/out/`): fig_S6_01_2_obc_context, fig_S6_01_1_function_map, fig_S6_02_1_architectures, fig_S6_02_2_redundancy_reliability, fig_S6_02_3_eosat1_obdh, fig_S6_03_1_pipelines, fig_S6_03_2_obc_power_tid, fig_S6_03_3_cpu_budget, fig_S6_04_1_board_blocks, fig_S6_04_2_boot_fsm, fig_S6_04_3_wd_timeline; shared helper `_s6style_ch01_04.py` (Montserrat static faces, DejaVu Sans fallback).

##### Read

DRAFTING_BRIEF, EOSAT1_SERIES_BASELINE, PLAN, SOURCES, NUMBERS, EOSAT1_EXTENSIONS, TOOLS; O1 Ch 5 (voice), O1 Ch 18 card list, O1 NUMBER_LOG (contact gap); configs `obdh.yaml`, `memory_map.yaml`, `fdir.yaml`, `eps.yaml`, `tcs.yaml`, `aocs.yaml`, `mission.yaml`, `orbit.yaml`, `simulation.yaml`, `telemetry/hk_structures.yaml`, `mcs/pus_services.yaml`, `mcs/limits.yaml`, `fdir/fault_propagation.yaml`; manuals 04 and 09; `obdh_basic.py`, `engine.py` (bus gating), `ecss_packet.py`. Skills loaded: systems-engineering, aerospace-finalyear-space-uk, aerospace-phd-space-uk; se-skill `methods/trade-studies.md`, `methods/verification-validation.md`. Re-read [GR712RC], [ESA-uP], [NOEL-V], [NASA-SOA-AVIONICS] pages for facts (SOURCES_ch01.md). `tools/TOOL_MAP.md`: no tool built, so all numbers come from the scripts above.

##### Design-review findings (provisional numbers; the last agent of the volume renumbers)

| ID | Chapter | Finding | Options and recommendation |
|---|---|---|---|
| S6-DR-01 | 1 §1.3.2 | Boot-loader beacon: manual 04 §3.2/§5 says 0.01 Hz, 64 octets; `hk_structures.yaml` SID 11 is 30 s, 28 octets (rate ×3.33) | Correct the manual to the configuration (recommended) or change the configuration |
| S6-DR-02 | 2 §2.3.2 | A CAN-A failure with CAN-B healthy satisfies the emergency rule `obdh.can_bus_status < 1`: the parameter reports the active bus only and no autonomous switchover exists, contrary to manual 04 §3.6. Confirmed by running the model (`ch02_bus_switchover_check.py`) | Autonomous switchover ahead of the rule and redefine the parameter (recommended); or rule action = bus switch; or document |
| S6-DR-03 | 3 §3.5.1 | EMERGENCY CPU load 55 % exceeds the assumed 50 % design target | Mode-specific 70 % target for this edition (recommended), with workload shedding as S7 design rule; or second core for FDIR |
| S6-DR-04 | 4 §4.1 | Heat-dissipation telemetry 0x031F ≈ 22 W at baseline (formula 12 W + 0.2 W/% + mode, clamp 5–35 W) vs 3 W board in `tcs.yaml`/`eps.yaml` | Rescale model to the 3 W board (recommended), remove, or document as training value |
| S6-DR-05 | 4 §4.4.4 | NUMBERS.md H4b (50 s / 30 s) double-counts the 10 s boot window; the auto-boot delay and the CRC window are one timer. Correct: 40 s / 20 s (simulator run confirms the 10 s outage) | Correct H4b; check O1 Ch 17 §17.8 |
| S6-DR-06 | 4 §4.4.5 | No actuator command timeout: a stale wheel torque reaches 0.5 °/s in 0.26 s (body-rate ceiling ≈ 57 °/s at wheel saturation), stale MTQ in 6.5 s; the watchdog cannot be shorter than 6.2 s | Command timeout in wheel and MTQ drivers plus boot-loader zeroing (recommended); S4 owns the interface |
| S6-DR-07 | 4 §4.4.5 | Watchdog held in SAFE and EMERGENCY (`obdh_basic.py`; manual 04 §3 for EMERGENCY): a hang in safe mode is never reset | Keep armed in all application modes with a supervisory kick (recommended) |

Configuration inconsistencies I1 (drift), I2 (watchdog) and I3 (consecutive vs total resets) are used as the series baseline directs: 12 ppm, 30 s, and both mechanisms explained (Ch 4 §4.4.3; the simulator implements only the total-count rule).

##### Extension change

E2 refined from device data: the GR712RC protects SDRAM with a 16-bit Reed–Solomon code (32 + 16 bits), not (39,32) Hamming (`EXTENSIONS_ch04.md`). NUMBERS.md H3b, H3d–H3f use 39 stored bits per word and should be recomputed by the Chapter 8 author.

##### Plan deviations

- Chapter slugs chosen as above (PLAN.md gives titles only).
- Analysis scripts named `chNN_<topic>.py` as the task instruction asks, not `NN_<topic>.py` as PLAN.md lists.
- Figure F3.2: PLAN.md asked for throughput vs power from manufacturer pages; no verified source gives both for enough processors, so the figure plots board power against claimed TID from NASA SST-SOA Table 8-4 (`fig_S6_03_2_obc_power_tid.py`), data embedded in the script with the source.
- F1.2 data embedded in the script instead of `figures/data/ch01_functions.yaml` (no write access outside the named folders was needed).
- Word counts: Ch 1 above plan (7 263 vs 6 000); Ch 2 and Ch 3 below plan (6 394 vs 7 500; 6 247 vs 8 000); all inside the 5 000–9 000 band.
- Problems: 9, 10, 9, 9 (plan 6, 7, 8, 7).
- WE2.1 uses both the 2-yr active phase and the 3-yr design life (series baseline sizing case); the plan named 2 years.
- WE4.1 result is 40 s / 20 s, not the plan's 50 s / 30 s (S6-DR-05).
- §2.5 and Chapter 3 rely on NASA SST-SOA Table 8-4 for commercial processor data; no Arm document was verified, so Cortex-R lock-step is described generically without product figures.

##### Style pass

Reread all four chapters against brief §6: removed reversal frames ("not A but B", "shown, not assumed", "does not show X; it shows Y"), announced counts without lists, the words "landscape" and "robust" (non-technical); em dashes now appear only in the chapter headings and figure captions the brief prescribes; `[ASSUMPTION]` tags in prose replaced by plain words.

##### Not resolved

- The 50 % CPU design target, the reliability inputs (2 000 FIT, k, c) and the brown-out/hold-up values are assumptions awaiting the author's margin policy, D4's parts-count value and S3's bus transient specification.
- No dose–depth curve yet (E4 interim) for R-OBC-05.
- tools/obc-budget not built; WE3.1 and the CAN load should be rerun through it when it exists.

### Chapter 2

#### S6 — Change log, Chapter 2: see CHANGES_ch01.md (Chapters 1–4 were drafted in one pass on 2026-12-01; findings S6-DR-01 to S6-DR-07 are listed there).

### Chapter 3

#### S6 — Change log, Chapter 3: see CHANGES_ch01.md (Chapters 1–4 were drafted in one pass on 2026-12-01; findings S6-DR-01 to S6-DR-07 are listed there).

### Chapter 4

#### S6 — Change log, Chapter 4: see CHANGES_ch01.md (Chapters 1–4 were drafted in one pass on 2026-12-01; findings S6-DR-01 to S6-DR-07 are listed there).

### Chapter 5

#### S6 Chapter 5 — change log

##### 2026-12-01 — First draft
- Wrote `chapters/05_memory_and_edac.md` (≈ 7 000 words): memory technologies, Hamming/SEC-DED derivation, BCH/RS, CRC, memory map audit, packet-store sizing and endurance, PUS S6, Spirit case study; 3 worked examples, 3 figures, 9 problems.
- Scripts: `ch05_secded.py`, `ch05_memory_map.py`, `ch05_problems.py` (shared helper `ch05_08_common.py`); numbers in `NUMBERS_ch05.md` (generated by `ch05_08_numbers_md.py`). Figures: `fig_S6_05_3_store_wear`, `fig_S6_05_1_secded_matrix`, `fig_S6_05_2_memory_map` (style module `figures/scripts/s6_ch05_08_style.py`).
- **Plan deviations.** (1) PLAN's four scripts merged into two (`05_store_retention` and `05_flash_endurance` are in `ch05_memory_map.py`; naming `chNN_` per the drafting task). (2) F5.1 "memory technology comparison (density vs endurance) from data sheets" replaced by a computed HK-store wear figure, because no memory data sheet is yet verified (SOURCES §9); Table 5.1 is qualitative. (3) Case study 5.5 uses the JPL news release of 1 Feb 2004 (new key JPL-Spirit-2004); no internal-mechanism claim. (4) `tools/fpga-lab` and `tools/obc-budget` do not exist; all numbers come from own scripts. (5) Design life 3 yr (series baseline) used for endurance instead of the plan's 2-yr active phase.
- **Design-review findings (provisional numbers):**
  - S6-DR-21 The two memory maps disagree (stores and Stack/Heap absent from PUS S6 map; `aocs_gains` absent from subsystem map).
  - S6-DR-22 TM(6,6) at `max_dump_bytes` 1 024 is 1 047 octets, over the 256-octet limit; `pus_services.yaml` says 4 096.
  - S6-DR-23 Largest HK packet is 153 octets on the wire (configs/tests say 152).
  - S6-DR-24 HK store endurance requirement (12 097 cycles over 3 yr with all SIDs; ≥ 2.5 × 10⁴ proposed).
- **Cross-volume item.** SDRAM EDAC code: S6 E2 (39,32) SEC-DED vs D3 X-2/X-3 Reed–Solomon 32+16; editor to settle.
- **Observation for the simulator owner (not a finding).** `obdh_basic.py` comment calls the scrub "S8.1 func 60"; the TC catalogue has OBC_MEMORY_SCRUB = func 51 (func 60 is OBC_WATCHDOG_DISABLE).

### Chapter 6

#### S6 Chapter 6 — change log

##### 2026-12-01 — First draft
- Wrote `chapters/06_buses_and_interfaces.md` (≈ 6 200 words): bus selection, CAN frames/stuffing/timing/CANopen/redundancy, I²C and SPI, UART/RS-422, SpaceWire and RMAP, discretes, bus ICD; 2 worked examples, 4 figures, 8 problems.
- Scripts: `ch06_can_load.py` (CAN, bit timing, SpaceWire/RMAP, I²C, RS-422 in one file; PLAN listed three), `ch06_problems.py`. Numbers in `NUMBERS_ch06.md`. Figures `fig_S6_06_1_can_frame` … `fig_S6_06_3_i2c_recovery`.
- New source Davis-2007 (`SOURCES_ch06.md`) for the worst-case stuffing bound.
- **Plan deviations.** `tools/obc-budget` does not exist; own script used. §6.6 written without ECSS-E-ST-50-14C (unverified).
- **Design-review finding.** S6-DR-25 A single CAN bus failure leads to EMERGENCY (FDIR `can_bus_status < 1`) with no autonomous switch-over, contrary to manual 04 §3.6; the only autonomous OBC_SELECT_BUS (S19 rule 5002) is triggered by the reboot count.
- **Observation.** 1 Mbit/s (E6) is far above need (0.31 % worst-case load); recommend the author consider 250–500 kbit/s for timing margin.

### Chapter 7

#### S6 Chapter 7 — change log

##### 2026-12-01 — First draft
- Wrote `chapters/07_radiation_and_electronics.md` (≈ 5 500 words): environment at 513 km SSO, TID/DD, SEE mechanisms and taxonomy, Weibull and rate integrals, RDM and RHA; 2 worked examples, 4 figures, 8 problems.
- Script `ch07_radiation.py` (PLAN's `07_tid_margin` and `07_seu_rate` merged), `ch07_problems.py`. Environment products read from D3's analysis folder (dose–depth, sector dose, LET spectra, along-track series); D3's SDRAM GCR rate reproduced as the implementation check.
- **Plan deviations.** (1) PLAN's interim 2-yr D1 dose replaced by D3's 3-yr AP-8/AE-8/ESP dose–depth (series baseline: 3-yr sizing case; shielding cases 1/2.5/4 mm). (2) F7.1 drawn from D3's along-track IRBEM series instead of a SPENVIS map; F7.2 from D3's dose–depth. (3) `tools/seu-scrub` does not exist; own rate integral (thin-RPP, as D3) used. (4) Proton SEU rate for the GR712RC not computed (no proton data in [Sturesson-2011]); stated in text.
- **Design-review finding.** S6-DR-26 E4 interim ≥ 12 krad(Si) is below RDM 2 × 6.82 krad(Si) = 13.6 krad(Si); proposed ≥ 14 krad(Si) (EXTENSIONS_ch07.md).
- **Cross-volume note for D3.** D3 reports SEL P(≥1 in 2 yr) = 4.65 % from `sel_rate_per_day_LIS` 6.19e-5/day; that rate × 730.5 days gives 4.42 %. Small inconsistency in D3's output (perhaps a different day count); S6 quotes no 2-yr SEL value in the text. Also: D3's per-bit rates are per data bit (2³¹); S6 scales by 39/32 when comparing with the simulator, which brings the quiet LIS rate to 13.0/day against the simulator's 12.96/day.

### Chapter 8

#### S6 Chapter 8 — change log

##### 2026-12-01 — First draft
- Wrote `chapters/08_radiation_mitigation.md` (≈ 6 500 words): protection hierarchy, EDAC/scrub Poisson model and T² law, MBU/interleaving, TMR with voter and common cause, latch-up protection sizing, watchdog/reboot ladder, fault-to-telemetry map; 3 worked examples, 4 figures, 8 problems.
- Script `ch08_mitigation.py` (PLAN's `08_scrub`, `08_tmr`, `08_sel_threshold` merged), `ch08_problems.py`. Baseline H3d (1.58e5 yr) and H3e (0.7 words, 2 yr) reproduced.
- **Plan deviations.** `tools/seu-scrub` does not exist; own scripts. WE8.2 uses an assumed power tree (no OBC board design yet); assumptions listed in NUMBERS_ch08.md and EXTENSIONS_ch08.md (E11).
- **Design-review findings (provisional numbers):**
  - S6-DR-27 The OBC needs its own latch-up protection: `obc` line unswitchable, and a 200 mA latch-up is a 26 mA step at the line, inside the 36 mA spread from battery voltage.
  - S6-DR-28 `reboot_count > 4` emergency counts since deployment; P(emergency from accumulation over 3 yr) = 0.71 at 2 isolated reboots/yr. Relates to inconsistency I3, which the chapter explains as two compatible mechanisms.
  - S6-DR-29 `seu_count` limits yellow 10 / red 50 on a never-reset counter go red 3.86 days after boot at the simulator rate.
- **Cross-volume item.** Scrub period 20 min (S6 E2) vs 24 h (D3 X-3): both acceptable on the analysis; editor to pick one value for the series.
- **Observation.** `last_reboot_cause` has no code for a power-protection trip; proposed in E11.

### Chapter 9

#### S6 Chapter 9 — drafting log

##### 2026-12-01 — first full draft (agent pass S6c)

- Wrote `chapters/09_time_and_clocks.md` (about 6 600 words): sections 9.1–9.5 as planned, three worked examples (WE9.1 CUC field design and round trip; WE9.2 drift and synchronisation interval; WE9.3 time-tag error budget for an imaging pass), summary, 8 problems with answers.
- Scripts: `ch09_clock_budget.py`, `ch09_cuc.py` (stdlib + numpy + PyYAML). Outputs `ch09_*_output.txt`, `results_ch09_*.json`. All numbers in `NUMBERS_ch09.md` with checks; the text was compared with the script output after the final run.
- Figures: `fig_S6_09_1_adev.png`, `fig_S6_09_3_offset_timeline.png`, `fig_S6_09_2_cuc_layout.png` (scripts in `figures/scripts/`, 200 dpi).
- New source `[BIPM-LEAPTAB]` in `SOURCES_ch09.md` (one WebSearch, one WebFetch). New extension proposals in `EXTENSIONS_ch09.md`.

###### Design-review findings (provisional IDs; the volume's last agent renumbers)

- **S6-DR-90** — The epoch configured as "J2000" is 2000-01-01T12:00:00 UTC, which is 64.184 s after J2000.0 (TT); the packet layer subtracts naive UTC datetimes, so the CUC omits the five leap seconds since 2000 (840 499 200 vs 840 499 205 s at T-0). Options: rename the epoch and document calendar seconds (recommended); count TAI seconds; adopt the 1958 epoch (not attractive with 4 coarse octets).
- **S6-DR-91** — No image time-tag or geolocation requirement. One GSD (33.4 m) of along-track error is 4.74 ms of clock error; only GPS-disciplined time meets it (1.01 ms, 0.21 GSD), and only for 395 s of holdover. Ground-only time is 2.5–7.4 km out; ground post-correction about 127 m. Options: image time-tag requirement with `time_ref = GPS` as imaging precondition (recommended, P1 owns the requirement); accept post-correction; better oscillator.
- Inconsistency I1 (manual 04 §8.1 "< 1 ms/day" vs 12 ppm) is cited, not re-raised; the text uses 12 ppm per the series baseline.

###### Deviations from PLAN.md

- `tools/obc-budget` does not exist; the clock budget is computed in `ch09_clock_budget.py` instead.
- F9.1: no oscillator data sheets are verified in SOURCES.md, so the figure uses synthetic power-law noise with illustrative (assumed) levels, computed with an overlapping Allan-deviation estimator and self-checked (white-FM slope −0.500, drift ratio 1.000). Replace with sourced data-sheet curves when available.
- WE9.3 uses the sub-satellite ground speed (7.04 km/s); the plan's problem list quoted 7.6 km/s, which is the orbital speed; both are given in Problem 9.3.
- Section 9.2.2 adds the leap-second and TT/UTC treatment that finding S6-DR-90 needs.

### Chapter 10

#### S6 Chapter 10 — drafting log

##### 2026-12-01 — first full draft (agent pass S6c)

- Wrote `chapters/10_fpga_technology.md` (about 5 600 words): sections 10.1–10.5 as planned, plus 10.2.4 (power-up and configuration loading), 10.6 (EOSAT-1's payload interface, holding WE10.1) and 10.7 (handover to S7 and O1); Table 10.1 allocates EOSAT-1 functions to software or FPGA; summary; 6 problems with answers.
- Script `ch10_fpga_trade.py`: payload data rates from `payload.yaml`, software feasibility screen, SRAM configuration-upset exposure, weighted trade with one-at-a-time ±20 % sensitivity, break-even weight and two Monte Carlo weight studies, Yosys LUT counts (`hdl_ch10/parity32.v`, `hdl_ch11/tmr_counter.v`).
- Figures: `fig_S6_10_1_fabric.png`, `fig_S6_10_2_config_tech.png`, `fig_S6_10_3_lifecycle.png`.
- Extension refinements in `EXTENSIONS_ch10.md` (E8 interface rate and selection rationale).

###### Design-review findings

- **S6-DR-92** — The configuration specifies a 96 Mbit/s focal-plane readout but no element that can receive it; the OBC has 8.1 instructions per pixel free and buses of at most 2 Mbit/s. Options: adopt E8 into the baseline (recommended); treat focal plane, interface and memory as one vendor payload unit; adopt an SRAM FPGA with the Chapter 11 analysis.
- Noted, not re-raised: `payload.yaml` records that the 244 Hz line rate was sized at 450 km (velocity-matched rate about 211 Hz at 513 km). The FPGA is sized at 244 Hz (conservative).

###### Deviations from PLAN.md

- The plan's WE10.1 listed "detector readout [ASSUMPTION from P1: pixel rate TBC]"; `payload.yaml` already defines the readout (8 192 px × 4 bands × 12 bit × 244 Hz), so no assumption was needed.
- Software-on-OBC appears as a feasibility screen that fails, not as a scored option; the scored trade is flash vs SRAM FPGA. ASIC excluded on cost and schedule with reason stated.
- The ECSS-E-ST-20-40C review mapping in Figure 10.3 is presented as a common small-mission tailoring because the standard's phase and review names could not be confirmed from the open landing page (see `SOURCES_ch09.md` notes).
- Yosys was run from the YoWASP build, which lacks ABC; all synthesis uses `synth_ice40 -noabc`, stated in the text. The 32-bit parity result (21 LUT4 vs bound 11) is used to make the point that tool settings belong in the design record.

### Chapter 11

#### S6 Chapter 11 — drafting log

##### 2026-12-01 — first full draft (agent pass S6c)

- Wrote `chapters/11_fpga_radiation_design.md` (about 6 300 words): sections 11.1–11.5 as planned, with 11.2.3 (scrub bandwidth) and 11.5.3 (campaign assembly) added; WE11.1 (scrub period for an SRAM alternative) and WE11.2 (TMR overhead from synthesis, place and route); fault-injection campaign on the same netlists; summary; 7 problems with answers.
- Scripts: `ch11_fpga_scrub.py` (scrub model with closed form and Monte Carlo check, bandwidth, injection sample sizes, beam planning, Poisson limits, sensitivity to the Chapter 7 physics rates) and `ch11_tmr_overhead.py` (Yosys + nextpnr on `hdl_ch11/tmr_counter.v`, five seeds; RTL fault-injection model, 4 000 injections per design).
- Figures: `fig_S6_11_1_upset_paths.png`, `fig_S6_11_2_scrub_fpga.png`, `fig_S6_11_3_tmr_overhead.png`, `fig_S6_11_4_fault_injection.png`.
- Extension proposals in `EXTENSIONS_ch11.md` (payload FPGA health telemetry; analysis-only values for the SRAM alternative).

###### Design-review findings

- **S6-DR-93** — No telemetry shows the health of the payload FPGA's mitigation (payload `param_ids` stop at 0x0609 `checksum_errors`). Options: add corrected/uncorrectable counts and reset cause with an S5 event (recommended, E11-1); diagnostic packet on request; rely on image checksums.
- Analysis observation for the editor (not a baseline violation): with the Chapter 7 large-cell SRAM rate (4.15e-7 /bit/day) an output-voted TMR design would need a 13.7 ms scrub, below the 31.25 ms readback; any SRAM FPGA proposal must use its own measured configuration cross section.

###### Deviations from PLAN.md

- `tools/seu-scrub` and `tools/fpga-lab` do not exist. The per-bit rate comes from the D1 range and the simulator's rate (S6 H3b), with Chapter 7's physics rates as a sensitivity case; synthesis and place-and-route used Yosys and nextpnr directly (YoWASP builds); the fault-injection campaign uses a Python RTL model of the same netlists instead of an fpga-lab cocotb run.
- WE11.1 reports simplex unavailability and TMR defeat probability against scrub period. The plan's metric, probability of a functional interrupt per orbit, does not depend on scrub period for a simplex design; it is given in the text (8.2e-4 per orbit, central case).
- F11.4 is a stacked bar chart, not a pie, for legibility.
- Design life three years (series baseline), not the plan's two-year active phase.
- Added Fmax and logic-cell counts from nextpnr to WE11.2 (not in the plan).

### Chapter 12

#### S6 — Change log, Chapters 12–14, appendices, front and back matter (last agent of the volume), 2026-12-01

This file covers Chapters 12, 13 and 14, Appendices A–E, `00_front_matter.md` and `99_back_matter.md`; CHANGES_ch13.md and CHANGES_ch14.md point here.

##### Files written

- Chapters: `12_open_fpga_toolchains.md` (7 012 words, 9 problems), `13_board_design.md` (7 438 words, 8 problems), `14_test_hil_handover.md` (6 645 words, 7 problems); `91_appendix_a_obdh_datasheet.md` (generated by `A_datasheet.py`), `92_appendix_b_codes_checks.md` (generated by `B_codes.py`), `93_appendix_c_tool_validation.md`, `94_appendix_d_glossary.md`, `95_appendix_e_design_review_register.md`; `00_front_matter.md`, `99_back_matter.md` (modelled on O1's).
- Analysis: `ch12_fpga_flow.py` with HDL, testbenches and proofs in `hdl_ch12/` (wdt.v, wdt.vhd, tb_wdt.vhd, secded.v, tmr.v, scrub.v, tb_scrub.v, tb_secded_speed.v, bench.v, *.sby, cocotb_secded/); `ch12_problems.py`; `ch13_junction_temp.py`, `ch13_derating.py`, `ch13_parts_count.py`, `ch13_heat_telemetry.py`, `ch13_problems.py`; `ch14_injection_campaign.py`, `ch14_memory_check.py`, `ch14_test_levels.py`, `ch14_problems.py`; `A_datasheet.py`, `B_codes.py`; `dr_renumber.py` (not run); results `results_ch12*.json`, `results_ch13_*.json`, `results_ch14_*.json`. Number logs `NUMBERS_ch12.md`, `NUMBERS_ch13.md`, `NUMBERS_ch14.md`; `SOURCES_ch13.md` (GR712RC data sheet); `EXTENSIONS_ch13.md`.
- Figures (scripts and 200 dpi PNG): fig_S6_12_1_flow, 12_2_wd_wave, 12_3_tmr_placement, 12_4_scrub_campaign, 13_1_thermal_path, 13_2_derating, 13_3_stackup, 13_4_parts_pareto, 14_1_vflow, 14_2_hil, 14_3_injection_trace; style helper `s6_ch12_14_style.py`.
- Tools installed in the container for Chapter 12 (not in the repository): GHDL 4.1.0, Icarus 12.0, Verilator 5.020 (apt); yowasp-yosys 0.71, yowasp-nextpnr-ice40 0.11, cocotb 2.1.0, z3-solver (pip). SymbiYosys needs `yosys` on PATH; the script makes shims in /tmp/hdlbin.

##### Read

DRAFTING_BRIEF, EOSAT1_SERIES_BASELINE, PLAN, SOURCES, NUMBERS, EOSAT1_EXTENSIONS, TOOLS, TOOL_MAP; O1 front/back matter and Ch 18 card list; D4 Ch 4 and Ch 10 (derating, parts count, GR712RC junction example), D4 NUMBERS H2; S2 NUMBERS; V1 NUMBERS H3; `tools/testlevels`; configs obdh, fdir, memory maps, tcs, eps, limits, tc_catalog, hk_structures, mission; `obdh_basic.py`, `engine.py` (bootloader handling), `service_dispatch.py` (S6); manual 04; every other chapter of the volume and its CHANGES/EXTENSIONS files. Skills: systems-engineering (with V&V and prototyping/HIL references), aerospace-finalyear-space-uk, aerospace-phd-space-uk.

##### Design-review findings: new, and final renumbering of the volume

New in this pass: **S6-DR-20** integrated simulator never auto-boots after a reset in the application (engine cancels the OBC model's pending boot; alternates with resets in the bootloader); **S6-DR-21** memory faults leave no event (single-slot event overwritten); **S6-DR-22** MEM_CHECK 16-bit length vs 1 MiB limit, and CRC-16 Hamming distance 2 beyond 4 093 bytes. Confirmed by test: S6-DR-02 (CAN), S6-DR-07 (watchdog held in SAFE), S6-DR-04 (heat telemetry, measured in all modes).

Final register (Appendix E), provisional → final: 01→01, 02→02, 25→02 (merged duplicate), 03→03, 04→04, 05→05, 06→06, 07→07, 21→08, 22→09, 23→10, 24→11, 26→12, 27→13, 28→14, 29→15, 90→16, 91→17, 92→18, 93→19; Chapter 14's new findings were written with final numbers 20, 21, 22. Chapters 12–14, the appendices and the front matter use final IDs. Chapters 5–11 still carry provisional IDs (I may not edit them); `python3 analysis/dr_renumber.py --apply` rewrites them per file (dry run lists 25 identifiers). Note the clash: Chapter 5's provisional S6-DR-21/22 are final 08/09, while final 21/22 are Chapter 14's.

##### Cross-chapter items for the editor

1. **R-OBC-03 recovery (Ch 1, Ch 4).** The 40 s recovery holds for the OBC model alone; the integrated simulator does not auto-boot after an in-application reset (S6-DR-20), so Ch 1 Table 1.3's "40 s" should read "40 s (OBC model); fails in the integrated simulator, S6-DR-20". Ch 8 §8.1 and §8.4 still say "about 50 s" (baseline H4b, corrected to 40 s by S6-DR-05).
2. **ABC in the YoWASP build (Ch 10).** Ch 10 says the YoWASP Yosys build lacks the ABC optimiser and uses `-noabc`. In this container the default `synth_ice40` (ABC9) runs and maps 32-bit parity to 12 LUT4 (21 with `-noabc`, bound 11) (`ch12_fpga_flow.py`). Ch 12 §12.4.1 reconciles the two; Ch 10's sentence about availability should be corrected.
3. **OBC failure rate.** Parts count gives 2 528 FIT per board (Ch 13), replacing the 2 000 FIT assumption of Ch 2 (cold pair with c = 0.99: 0.99706 instead of 0.99804) and lying above D4's 1 500 FIT planning value. R-OBC-03's ≥ 0.99 still holds.
4. **D4 parts policy X5 (Level 2 for the OBC)** conflicts with commercial SDRAM/flash in the Ch 13 parts list; a waiver or a Level 2 memory source is needed.
5. **Extension ID clash.** Ch 8 uses E11 for the power tree; Ch 11 uses E11-1/E11-2 for payload FPGA items. Renumber one.
6. **SDRAM code.** Ch 4 and the GR712RC data sheet give 16-bit Reed–Solomon on SDRAM (48 stored bits per word); Ch 8's H3 numbers use 39 bits. The (39,32) code stays the teaching derivation (Ch 5, Ch 12).
7. **TID requirement.** Ch 1 R-OBC-05 says ≥ 12 krad(Si); Ch 7 proposes ≥ 14 krad(Si) (S6-DR-12). Table 14.1 notes both.
8. **MIL-HDBK-217F URL.** everyspec refused automated download; Notice 2 read from the University of Florence copy (SOURCES_ch13.md).

##### Plan deviations

- Chapter slugs: 12_open_fpga_toolchains, 13_board_design, 14_test_hil_handover. Appendices numbered 91–95 per the brief's layout; an Appendix E (design-review register) added to the plan's A–D.
- `tools/fpga-lab`, `obc-budget`, `seu-scrub` do not exist (TOOL_MAP renames the FPGA tool T17 `fpga_flow`); scripts call the open tools directly; Appendix C lists the validation cases those tools must reproduce, plus the `testlevels` benchmarks actually used.
- WE11.2-style TMR overhead in Ch 12 uses its own counter; Ch 11's counters (hdl_ch11) give consistent simplex counts.
- WE13.1 uses θcb as a three-value sensitivity (no package-to-board data verified); WE13.2 uses generic part ratings (no specific parts named); WE13.3 uses a representative parts list (assumption).
- WE14.2 ran on the simulator's own OBC model (no EM exists); the HIL bench is described, not built.
- Problems: 9, 8, 7 (plan 9, 8, 7).

##### Style pass

Chapters 12–14, front matter and appendices reread against brief §6: reversal frames removed ("not just", "a verification step, not a coding trick", "convention, not a measurement", "the power budget, not the derating", "not on the netlist", "not on the design"); aphorisms removed ("a proof that cannot fail proves nothing", "that one habit made every example possible"); no em dashes in body prose (only the brief's heading, caption and finding formats); banned words checked.

##### Not resolved

- Junction temperature rests on an assumed θcb; S2's board model and a package data sheet value (θcb) are needed.
- Radiation test plan numbers use an illustrative device cross section and facility flux.
- Wall-clock simulator speed figures (Icarus/Verilator) vary between runs; the text quotes the recorded run and the ratio's order of magnitude.
- No web search was spent beyond the GR712RC data sheet and the MIL-HDBK-217F pages.

### Chapter 13

#### S6 — Change log, Chapter 13: see CHANGES_ch12.md (Chapters 12–14, appendices, front and back matter drafted in one pass on 2026-12-01).

### Chapter 14

#### S6 — Change log, Chapter 14: see CHANGES_ch12.md (Chapters 12–14, appendices, front and back matter drafted in one pass on 2026-12-01).

## 2026-12-04 — Independent review and integration

Reviewer pass (not a drafting agent); full record in `REVIEW.md`. All scripts rerun from a clean shell (all pass; four scripts changed to keep their scratch files inside the volume); 2 292 numbers compared by script with outputs and number logs, 27 independent recomputations (all pass); figures renumbered in order of first appearance with files renamed; Ch 13 worked examples reordered; findings renumbered to the final S6-DR-01…22 and the CAN duplicate merged; E2 settled (Reed–Solomon on SDRAM, SEC-DED as teaching case and bound) with the RS(12,8) rates added to Ch 8; extension IDs E11–E14 assigned; per-chapter NUMBERS, SOURCES, EXTENSIONS and CHANGES files merged into the volume files; PLAN updated to the volume as written; [AMD-PG036] verified; style scan hits rewritten; cross-chapter number mismatches fixed (Ch 1 store history, Ch 1/13/14 reliability, Ch 8 outage times, Ch 9 residual).

## 2026-12-04 — Export status of the RTG4 class (edit E9 of `docs/compliance/CGP_EXPORT_REVIEW.md`)

Chapter 10 §10.2.2 gains a paragraph: RTG4 is a class (extension E8), of US origin, with a published TID above 100 krad(Si) and SEL immunity above 103 MeV·cm²/mg (Microchip product page, re-read 2026-12-04), below the first ECL 5504.2.g threshold (5 × 10⁵ rad(Si)); the maker's published ECCN (or USML category) is to be recorded before procurement. Appendix A's payload-FPGA row and `analysis/A_datasheet.py` carry the same note; EOSAT1_EXTENSIONS E8 and SOURCES [RTG4] updated. Appendix A was edited by hand to match the script; the script was not rerun. `book.md` was not rebuilt.
