# S8 — Changes

## 2026-12-01 — Pass 1: research plan

- Read the drafting brief, the series README, O1 front and back matter, D1 Chapter 11, O1 Chapters 2, 10, 17 and 18 (radio passages), O2's chapter list and bibliography, and the EOSAT-1 RF configuration (`subsystems/ttc.yaml`, `rfsim.yaml`, `planning/ground_stations.yaml`, `orbit.yaml`, `geometry.yaml`, `subsystems/eps.yaml`, `subsystems/tcs.yaml`, manual 05 and 11) and O1's NUMBER_LOG.
- Loaded the systems-engineering, aerospace PhD and aerospace final-year skills; read `methods/verification-validation.md`, `methods/specialty-engineering.md`, `satellite-comms.md` and `analytical-checks-final.md`.
- Wrote PLAN.md (15 chapters in four parts, five appendices, 100 500 chapter words planned; interfaces with every other volume; 8 open questions).
- Wrote SOURCES.md: 59 verified open references plus 3 closed further-reading entries; three entries flagged [RECHECK] (CCSDS 413.0-G-3 year, ITU-R SM.329 limit value, Balanis re-fetch). SFCG Rec 21-2, CCSDS 412.0-G-1 and FCC §25.122 could not be verified and are not cited. The research stopped when the shared web-search budget and then the hourly fetch limit were reached; remaining checks are listed in SOURCES.md.
- Wrote TOOLS.md: nine existing `sim/` capabilities mapped to chapters; three new C2O tools proposed (`tools/rflink`, `tools/antpat`, `tools/spurscan`), each with an open validation benchmark.
- Wrote EOSAT1_EXTENSIONS.md: E1–E12.
- Wrote and ran `analysis/00_baseline_check.py` (output in `analysis/00_baseline_check.out` and `.json`); recorded N1–N6 and S1–S3 with independent checks in NUMBERS.md. The script reproduces the simulator's published margins (26.0 / 38.0 / 50.0 dB) to 0.03 dB without importing simulator code.
- Findings passed to the author as open questions: deployable patches (Q1), two-patch feed and the meaning of 3.0 dBi (Q2), reference radio is GFSK (Q3), non-coherent frequency pair versus ranging telemetry (Q4), beacon in an amateur band (Q5), uplink margin 39.7 dB versus "> 6 dB" (Q6), PA ladder efficiency (Q7), beacon margin 29.1 dB versus "~27 dB" and the untraced 5 MHz limit (Q8).
- No chapter written. Nothing outside `books/S8-spacecraft-communications/` was changed. No git commit.


# Chapter drafting logs (merged from `analysis/CHANGES_chNN.md`, review pass 2026-12-03)

The logs are kept as written, so they use the provisional finding numbers of the drafting pass; Appendix F, Table F.2 maps them to the final S8-DR-nn identifiers that the chapters now carry.

## S8 Chapter 1 — Changes

### 2026-12-01 — Pass 1: first draft

- Wrote `chapters/01_spacecraft_radio.md` (about 6 500 words): sections 1.1–1.4 as PLAN.md, plus 1.3.4 (design-review finding) and 1.5 (verification); Worked Example 1.1 (16-line RF requirement set with T/A/R/I methods); single-point-of-failure screen (Table 1.2); 8 problems with answers.
- Script `analysis/ch01_requirements_table.py` (plan name `01_requirements_table.py` renamed to the chNN_ form); numbers in `NUMBERS_ch01.md`.
- Figures: `fig_s8_01_1_rf_chain.py` (values read from ttc.yaml/eps.yaml), `fig_s8_01_2_rvm.py`.
- Proposed extension E-ch01-1 (RF margin policy) in `EXTENSIONS_ch01.md`.
- Findings (provisional IDs, chapter range 1x; the last agent renumbers):
  - **S8-DR-11** Deployable S-band patches (manual: burn-wire release gating HIGH) versus body-mounted practice; options keep / burn wire releases UHF dipole with commissioning gate for HIGH / remove gate. Book follows option 2 in antenna chapters (plan Q1).
- Cross-references recorded, not owned: CDS 45-minute rule (V1/V2, O1 Ch 2/14); 5.0 W PA level (Ch 7, Q7).
- Plan deviation: none in content; chapter is 6 500 words against 5 500 planned.

## S8 Chapter 2 — Changes

### 2026-12-01 — Pass 1: first draft

- Wrote `chapters/02_spectrum_frequency_plan.md` (about 7 200 words): sections 2.1–2.5 as PLAN.md plus 2.6 verification; Worked Examples 2.1 (coherent check), 2.2 (Doppler from SGP4-propagated TLE, 103 passes in 48 h), 2.3 (oscillator and acquisition budget, added), 2.4 (occupied bandwidth by two definitions); eligibility test for the beacon in §2.2.4/§2.5; 8 problems with answers.
- Scripts: `ch02_doppler.py` (sgp4; skyfield is not installed, so TEME→Earth-fixed is done by GMST rotation), `ch02_frequency_plan.py`. Numbers in `NUMBERS_ch02.md`.
- Figures: `fig_s8_02_1_allocations.py` (simplified Article 5, with a zoom on the 2200 MHz edge), `fig_s8_02_2_doppler.py`, `fig_s8_02_3_rung_spectra.py` (analytic raised-cosine spectra rather than smo_rfsim samples, to keep the analysis independent of simulator code).
- Findings (provisional, range 2x):
  - **S8-DR-21** Both S-band carriers sit on the lower edges of their allocations (2200.0 MHz downlink: HIGH emission 49.8 kHz below the band, 54.2 kHz with TCXO; 2025.0 MHz uplink: 2.7 kHz below, 50.6 kHz with Doppler pre-compensation). Options: coherent pair moved inside (e.g. 2205.0 / 2030.4375 MHz), non-coherent pair moved inside, or keep for teaching with caveat. New finding not in PLAN.md; touches L1 and Ch 15.
  - **S8-DR-22** Non-coherent 2025.0/2200.0 pair with ranging telemetry (= plan Q4, E6).
  - **S8-DR-23** UHF beacon in the amateur-satellite band for a non-amateur mission (= plan Q5, E12; shared with L1).
- Noted: the configured "occupied bandwidth" (1+α)Rs is not the ITU 99 % occupied bandwidth (0.864 of it at α = 0.35); the manual's "symbol rate" column is the uncoded rate. TCXO ageing of 1 ppm/yr is an assumption; with it the ±60 kHz window of E5 has 2.0 kHz left at end of life.
- SFCG recommendations and the 5 MHz per-mission figure remain uncited (not verifiable), as SOURCES.md says.

## S8 Chapter 3 — Changes

### 2026-12-01 — Pass 1: first draft

- Wrote `chapters/03_link_budget_spacecraft_side.md` (about 7 500 words): sections 3.1–3.7 as PLAN.md plus 3.8 verification; Worked Examples 3.1 (EIRP chain, two bookkeepings), 3.2 (antenna temperature from the E2 pattern and NF cascade at two reference planes), 3.3 (full design-control table and margins per rung/station/elevation), 3.4 (pattern margin over a nadir pass), 3.5 (worst case, RSS, statistical and Monte Carlo per YUEN82, correlated case), 3.6 (uplink, sensitivity, dynamic range, dish check), 3.7 (UHF beacon by differences); 9 problems with answers.
- Scripts: `ch03_downlink_budget.py`, `ch03_tsys_cascade.py`, `ch03_uplink_budget.py`, `ch03_pattern_margin.py`, `ch03_margin_statistics.py`, `ch03_problems.py`. Numbers in `NUMBERS_ch03.md`. Downlink margins reproduce manual/05_ttc.md and NUMBERS.md N2 to 0.05 dB.
- Figures: `fig_s8_03_1_eirp_waterfall.py`, `fig_s8_03_2_margin_elevation.py`, `fig_s8_03_3_margin_sphere.py` (plotted against angle from +Z since the E2 model is symmetric about Z; a full Mollweide map is Ch 11's), `fig_s8_03_4_mc_margin.py`.
- Findings (provisional, range 3x):
  - **S8-DR-31** Uplink margin stated three ways: 39.7 dB from the manual's inputs, "> 6 dB" in the manual, 25 dB fixed Eb/N0 in rfsim.yaml (= plan Q6). Options listed; book uses "> 6 dB" as a requirement floor and 39.7 dB as prediction.
  - Minor: manual §3.1 quotes 164.0 dB FSL at 10° for the uplink; correct value at 2025 MHz is 163.3 dB.
  - Minor: E5's 649 K is referred to the receiver input; at the antenna port it is 728 K, and the manual's 800 K is then 0.41 dB (not 0.9 dB) more pessimistic. Suggest E5 state its reference plane.
  - Minor, for Ch 12 / E4: 0.3 dB mismatch corresponds to VSWR 1.70, not 1.5 (0.18 dB).
  - Minor: ttc.yaml comment beacon "~27 dB" and LOW "~46 dB" are stale (computed 29.1 and 38.0 dB) (= plan Q8).
  - Teaching result: the nadir patch pattern widens the margin spread over a pass (21.2 vs 16.2 dB) because it peaks at nadir; the worst case stays at 5° (24.4 dB with pattern).
- Tolerance tables 3.4/3.5 are assumptions to be replaced by measured spreads.

## S8 Chapter 4 — Changes

### 2026-12-01 — Pass 1: first draft

- Wrote `chapters/04_modulation_transmitter.md` (about 6 000 words): sections 4.1–4.6 as PLAN.md (4.5 extended to cover the PA as part of the modulator, carrier suppression and other CCSDS parameters; 4.4.1 mask checking and 4.4.2 envelope and PA sizing added) plus 4.7 verification; Worked Examples 4.1 (occupied bandwidth incl. BPSK and GMSK alternatives for HIGH), 4.2 (QPSK/OQPSK/GMSK through a Rapp PA and a hard limiter), 4.3 (I/Q imbalance against CCSDS 401 §2.4.12A); 7 problems with answers.
- Scripts: `ch04_occupied_bw.py` (independent numpy modulator; smo_rfsim not imported), `ch04_pa_regrowth.py`, `ch04_iq_imbalance.py`, `ch04_problems.py`. Numbers in `NUMBERS_ch04.md`.
- Figures: `fig_s8_04_1_constellations.py`, `fig_s8_04_2_psd.py`, `fig_s8_04_3_regrowth.py`.
- Correction to PLAN.md worked example 4.3: the CCSDS 401 §2.4.12A Category A limit is 5° phase / 0.5 dB amplitude (confirmed from the Blue Book), so the rfsim example (2°, 0.5 dB) is inside it; 2°/0.2 dB is the Category B subcarrier limit (§2.4.13B).
- Result that differs from common teaching: with a soft Rapp (p = 2) PA and SRRC α 0.35, OQPSK regrows almost as much as QPSK at equal output back-off; OQPSK's advantage appears in hard limiting (ACPR −19.1 vs −16.6 dB, out-of-band power 2.4 vs 5.7 %). Stated with the model's limits (no AM/PM).
- Findings (provisional, range 4x):
  - **S8-DR-41** HIGH-rung QPSK at the PA's rated 2.0 W: ACPR −22.8 dB if the rating is 1 dB below saturation (assumption); −30 dB needs 1.74 dB of back-off (1.34 W; HIGH Troll 5° margin 24.2 dB). Options: back off / OQPSK / GMSK (152 kHz at 99 %) / specify PA linearity. Linked to plan Q3 (reference radio is GFSK) and Ch 7.
  - Noted: ttc.yaml's statement that BPSK "keeps the PA in constant envelope" holds only for unfiltered BPSK; filtered BPSK has PAPR 3.98 dB.
- Assumptions to be replaced by Ch 7 PA data listed in `EXTENSIONS_ch04.md`.
- Sources: no new references; clause confirmations for CCSDS401 and YUEN82 in `SOURCES_ch04.md`. CCSDS413 cited by identifier only (still [RECHECK] for year).

## S8 Chapter 5 — drafting log

### 2026-12-01 — first full draft (agent S8b)

- Wrote `chapters/05_coding_and_framing.md` (about 7 000 words): sections 5.1–5.7 per PLAN, three worked examples, 8 problems with answers.
- Scripts: `ch05_frame_expansion.py` (uses smo_rfsim.ccsds encoders as route 2), `ch05_coding_gain.py` (union bound, own soft-decision Viterbi Monte Carlo, RS formula, BI-AWGN capacity), `ch05_cltu.py`, `ch05_problems.py`. Numbers in NUMBERS_ch05.md.
- Figures: `fig_s8_05_1_tm_path.py`, `fig_s8_05_2_cltu_rejection.py` (added beyond PLAN), `fig_s8_05_3_ber_curves.py` (PLAN figure 5.2, renumbered by order of first reference).
- Plan deviations: analysis file names follow the `chNN_` convention; LDPC/turbo BER curves are not computed (no decoder simulated); capacity limits shown instead.
- No new references (all keys from SOURCES.md). BALDI13 abstract re-fetched to confirm the claim made about it.

#### Design-review finding
- **S8-DR-50 (provisional)** — HIGH-rung coding gain. `ttc.yaml` credits RS(255,223) alone with 6.0 dB; computed hard-decision gain at 1e-5 is 3.43 dB (required 6.16 dB vs 3.6 dB). HIGH worst margin (Troll, 5°) 26.0 → 23.4 dB. Options: (a) set 3.4 dB and regenerate manual §3.2 / link_budget_ladder (recommended); (b) fly conv+RS on HIGH (199.6 kHz QPSK, +3.91 dB); (c) LDPC. Concatenated gain agrees (7.34 vs 7.5 dB).

#### Notes for the volume editor
- NUMBERS.md S1 omits the 4-byte ASM: symbol rates are 0.31 % higher (2310.7 / 36 972.0 / 73 944.0 sym/s; 3.12 / 49.91 / 99.82 kHz). Chapter 4's values unaffected at its precision.
- Open check: overlay concatenated curve on CCSDS130_1 published I = 5 curve.

#### Notes for the simulator owner (not spacecraft findings)
- rfsim.yaml `convolutional_enabled: false`: simulated bit stream is RS-only on SAFE/LOW while ttc_basic credits the concatenated gain.
- tx_chain encodes the 5 RS codewords sequentially (no I = 5 interleaving); no pseudo-randomiser applied; RS field is reedsolo default (not CCSDS generator / dual basis); conv encoder lacks the CCSDS G2 output inversion. Each would fail a compatibility test against a CCSDS ground decoder.

## S8 Chapter 6 — drafting log

### 2026-12-01 — first full draft (agent S8b)

- Wrote `chapters/06_transceivers.md` (about 6 600 words): sections 6.1–6.6, five worked examples (6.1–6.5 as PLAN), 8 problems with answers, specification table 6.2.
- Scripts: `ch06_receiver_spec.py`, `ch06_acquisition.py`, `ch06_phase_noise.py` (also ranging and redundancy numbers), `ch06_problems.py`. Numbers in NUMBERS_ch06.md.
- Figures: `fig_s8_06_1_architectures.py`, `fig_s8_06_2_level_diagram.py`, `fig_s8_06_3_acquisition.py`, `fig_s8_06_4_phase_noise_loss.py` (fourth figure added).
- No new references. Proposed extensions in EXTENSIONS_ch06.md (E5a–E5d).

#### Findings / notes (no new DR)
- E5 quotes the TCXO offset as ±4.4 kHz (2200 MHz); the receiver-window figure is ±4.05 kHz at 2025 MHz. With 1 ppm/yr ageing the ±60 kHz window guard is 2.49 kHz at 3 years and negative at 5 years: recommend EOL specification, ageing requirement, or ±65 kHz.
- NUMBERS.md N3's 649 K is the receiver-input value (728.5 K at antenna port); same G/T −25.6 dB/K.
- rfsim 10 Hz Wiener linewidth requires B_L ≳ 300 Hz at 4 kbit/s (0.15 dB loss); 100 Hz loop costs 1.39 dB; small-angle formula under-predicts (0.34 dB).
- Non-coherent pair (E6, N5) retained; coherent option documented (2025.833 MHz).
- For Ch 13 author: E11 quotes −135 dBm as −10 dB below the receiver noise floor in 4 kHz; the floor computed here is −134.46 dBm, so −10 dB would be −144.5 dBm (ch13_desense.py appears to address this).

## S8 Chapter 7 — drafting log

### 2026-12-01 — first full draft (agent S8b)

- Wrote `chapters/07_power_amplifiers.md` (about 5 500 words): sections 7.1–7.8, four worked examples (7.1–7.4 per PLAN), 8 problems with answers.
- Scripts: `ch07_pa_operating_point.py` (own QPSK/OQPSK generator + Rapp/AM-PM model), `ch07_pa_thermal.py`, `ch07_tx_energy.py` (runs sim/tools/power_budget.py; output kept in `ch07_power_budget_run.json`), `ch07_problems.py`.
- Figures: `fig_s8_07_1_amam.py`, `fig_s8_07_2_regrowth.py` (added), `fig_s8_07_3_efficiency.py`, `fig_s8_07_4_thermal_transient.py` (transient plot replaces the PLAN schematic thermal-path drawing); numbered by order of first reference.
- No new references; the ITU-R SM.329 space-service limit remains [RECHECK] and is not quoted; −60 dBc used as a stated project requirement.
- Proposed extensions in EXTENSIONS_ch07.md (E9a–E9d).

#### Design-review findings
- **S8-DR-70 (provisional)** — 5.0 W PA level (`pa_max_power_w`): implies 45.5 % chain efficiency, exceeds the reference part's 33 dBm; a real 25 %-final stage needs ~23 W DC, 18 W into the node (40.6 °C after a 600 s pass from 20 °C structure; reaches 55 °C in 295 s with a 40 °C structure), 15 W final dissipation vs 10.6 W limit. Options: (a) E9 ladder 0.25/1/2 W (recommended); (b) higher-power PA with eps/tcs updates; (c) cap at 2 W in hardware. = PLAN Q7.
- **S8-DR-71 (provisional)** — eps_basic bills ttc_tx by data rate (11 W only above 32 kbit/s, else 5 W) while RF power follows PA level: LOW at NOMINAL 2 W implies 40 % efficiency vs 18.2 % at HIGH; under-billing 6.0 W while transmitting, up to 1.99 W orbit average. Sizing tool already bills ~10.84 W (nominal profile), so EOL sizing safe; running-simulator SoC optimistic. Options: (a) DC by PA level 4/7/11/23 W (recommended); (b) LOW = 11 W. **Flag S3, simulator owner.**

#### Notes
- Simulation result worth keeping: filtered OQPSK gives no ACPR benefit over QPSK through a backed-off smooth SSPA (needs 0.14 dB more back-off), but 2.7 dB better ACPR through a hard limiter.

## S8 Chapter 8 — drafting log

### 2026-12-01 — first full draft (agent S8b)

- Wrote `chapters/08_antenna_fundamentals.md` (about 6 000 words): sections 8.1–8.9, three worked examples per PLAN, 8 problems with answers.
- Scripts: `ch08_directivity.py`, `ch08_polarisation_loss.py` (closed form + Jones vectors; Faraday per ITU-R P.531; VSWR), `ch08_far_field.py`, `ch08_patch_bandwidth.py` (transmission-line patch model, added), `ch08_problems.py`.
- Figures: `fig_s8_08_1_patch_vs_hemisphere.py` (added), `fig_s8_08_2_dipole_pattern.py`, `fig_s8_08_3_polarisation.py`, `fig_s8_08_4_smith.py` (drawn with matplotlib; scikit-rf not installed); numbered by order of first reference.
- No new references.

#### Design-review finding
- **S8-DR-80 (provisional)** — E1 single-layer patch (RO4003C, 1.524 mm) has ~1.6 % impedance bandwidth (VSWR ≤ 2), resonance 2220 MHz in the TL model; each patch must serve 2025 and 2200 MHz (8.28 % span). At 2025 MHz: VSWR 73, mismatch 12.75 dB; uplink margin 39.7 → 26.9 dB, and the uplink gain/polarisation values lose their basis. Even 6.35 mm single-layer gives 5.5 %. Options: (a) stacked / dual-band / thick-foam patch covering 2025–2290 MHz (recommended; Ch 10 to design); (b) separate RX and TX patches per face; (c) accept and verify by test. **Flag Ch 10–12 authors, E1 owner.**

#### Notes for other chapters
- E4: 0.3 dB mismatch corresponds to VSWR 1.70 at one interface (VSWR 1.5 gives 0.177 dB; two 1.5 interfaces in worst phase give 0.695 dB). Ch 12 to clarify.
- E2: adding the −10 dBi back floor to a 6.5 dBi cos^q pattern without renormalising is inconsistent; renormalised boresight is 6.28 dBi. Ch 11 coverage statistics should renormalise.
- S-band 0.3 dB polarisation allowance holds for spacecraft AR ≤ 3.64 dB vs 1 dB ground AR; off-boresight AR growth should be carried in Ch 11 as angle-dependent loss.
- Cross-check: `ch10_patch_design.py` (Ch 10 agent) independently finds 1.2 % bandwidth and 15.0 dB mismatch at 2025 MHz for the same patch. S8-DR-80 and any Ch 10 finding on the same issue should be merged under one ID when renumbered.

## CHANGES — Chapters 9–12 drafting pass (2026-12-01)

Applies to `chapters/09_wire_deployable_antennas.md` (≈8 100 words), `10_patches_helices_horns_arrays.md` (≈6 100), `11_accommodation.md` (≈6 100), `12_feeds.md` (≈5 700). Extensions for all four are in `EXTENSIONS_ch09.md`. No new references were added (no SOURCES_chNN file); all citations are keys already in SOURCES.md. Nothing outside the volume folder was edited; no git commit.

### Scripts and checks
- `ch09_mom.py`: thin-wire moment-method solver written for this volume (numpy only). Validated by power balance (0.9998), short-dipole limit (1.77 dBi), induced-EMF resonant length (0.6 mm), two-element Yagi benchmark (6.4 dBi), grid refinement on the body model.
- `ch09_dipole.py`, `ch09_body_dipole.py`, `ch09_beacon_coverage.py`, `ch09_body_match.py`, `ch09_deploy_energy.py`, `ch09_problems.py`.
- `ch10_patch_design.py` (closed form + transmission-line model, Q-route efficiency check), `ch10_helix.py`, `ch10_array.py`, `ch10_apertures.py`, `ch10_problems.py`.
- `ch11_two_patch.py` (vector CP superposition, energy-conservation check), `ch11_pass_switching.py` (rebuilds N2: 25.97 dB), `ch11_coverage_stats.py`, `ch11_problems.py`.
- `ch12_feed_cascade.py` (T and ABCD cascades agree to 1e-16; Monte Carlo of mismatch phases), `ch12_matching.py`, `ch12_diplexer_isolation.py`, `ch12_multipactor.py` (closed form checked by trajectory integration), `ch12_problems.py`.
- Figures: 14 scripts `figures/scripts/fig_s8_09_*`–`fig_s8_12_*`, PNG at 200 dpi in `figures/out/` (DejaVu Sans; the installed Montserrat is a variable font that matplotlib renders at weight 100).

### Plan deviations
- Ch 9 body pattern computed with the in-volume MoM (NEC not installed). Ch 10 openEMS check not run (not installed); replaced by the transmission-line model as second method. scikit-rf not installed; cascades written directly (Ch 12).
- Ch 10 Fig 10.4 plots aperture gain against area with published gains as reference lines instead of NASA_SOA9 Table 9-2 data (table values not fetched).
- Ch 12 worked example 12.3 uses Chapter 13's criteria (−60 dBm blocking, −118 dBm/Hz TX noise, −144.5 dBm) so the two chapters agree.

### Design-review findings (provisional numbers; last agent renumbers)
- S8-DR-31 UHF dipole on the body presents ~10 Ω (VSWR 4.9, 2.5 dB); needs a match tuned on the spacecraft.
- S8-DR-32 Beacon pattern depends on the array drive angle (nadir gain +4.6 to −14.7 dBi); worst pass margin 14.9 dB (closes). Wing hinge position missing from geometry.yaml (S1/S3).
- S8-DR-33 Which antenna the single burn wire releases (patches vs UHF tape spring) — author Q1.
- S8-DR-41 One thin patch cannot serve 2025 and 2200 MHz (1 % BW vs 8.3 % separation; 16.2 dB uplink mismatch). Stacked patch recommended.
- S8-DR-42 E1 rectangle cannot be dual-fed for CP (orthogonal mode 1767 MHz); 36.0 mm square.
- S8-DR-51 Specify the two-patch feed as a latching switch with nadir default (splitter: 3 dB loss, nulls, HIGH fails in 1 % of attitudes) — author Q2.
- S8-DR-52 Replace "attitude-independent 3.0 dBi" by a verifiable coverage requirement (≥3.0 dBi over ≥45 %, ≥−10 dBi over 100 %).
- S8-DR-53 Dipole-to-zenith-patch coupling at the beacon's 5th harmonic ≈ −23.5 dB (Friis), 6.5 dB worse than Ch 13's 30 dB assumption.
- S8-DR-61 E4 omits the diplexer (0.48–1.93 dB) and its 0.3 dB mismatch is a mean (exceeded in 44 % of phase cases).
- S8-DR-62 E5's 0.5 dB front-end loss too small (1.68–3.73 dB); sensitivity at antenna port −123.7/−121.7 dBm.
- S8-DR-63 Closed-form patch is 22.6 MHz off resonance in the line model (1.72 dB at 2200 MHz); trim by measurement.

### Notes for other chapters
- Ch 13 §13.7.3 assumed 30 dB dipole-to-patch coupling; Ch 11 estimates ~23.5 dB (S8-DR-53).
- Ch 8 / Ch 3: E2's 6.5 dBic peak is ~1.5 dB above the two-slot model's realised ~5.0 dBic; the 3.0 dBi cone is insensitive (58.6° → 63.1°).

## CHANGES_ch10

Logged with Chapter 9 (one pass for Chapters 9–12).

## CHANGES_ch11

Logged with Chapter 9 (one pass for Chapters 9–12).

## CHANGES_ch12

Logged with Chapter 9 (one pass for Chapters 9–12).

## S8 Chapter 13 — Changes

### 2026-12-01 — Pass 1: first draft (agent S8d, last agent of the volume)

- Wrote `chapters/13_emc_rfi_self_compatibility.md` (about 7 750 words): sections 13.1–13.7 as PLAN.md; Worked examples 13.1 (desense criterion), 13.2 (spur screen to 7th order incl. 80 MHz OBC clock and 500 kHz DC/DC), 13.3 (UHF beacon 5th harmonic), 13.4 (conducted emission on `ttc_tx`); 8 problems with answers.
- Scripts: `ch13_desense.py`, `ch13_spur_scan.py`, `ch13_conducted_emission.py`, `ch13_problems.py` (plan names `13_*.py` renamed to the chNN_ form). Numbers in `NUMBERS_ch13.md`.
- Figures: `fig_s8_13_1_emc_matrix.py`, `fig_s8_13_2_desense.py`, `fig_s8_13_3_spur_chart.py` (plan figures 13.2/13.3 swapped to follow order of first reference).
- Sources: added ISGPS200 (verified in S5) in `SOURCES_ch13.md`; MIL-STD-461G title and date re-confirmed; no MIL-STD-461 or ECSS limit values quoted (not transcribable within the search quota).
- Finding: **S8-DR-20** (drafted as S8-DR-13) — E11's −135 dBm equals the noise floor (−134.5 dBm); corrected criterion −144.5 dBm (`EXTENSIONS_ch13.md`).
- Reconciled after Chapters 6, 11, 12 appeared: transmit-arm 62.5 dB and receive-arm 93 dB requirements adopted by Ch 12 WE 12.3; Ch 11's 23.5 dB dipole–patch coupling (S8-DR-16) folded into WE 13.3 (66.5 / 26.5 dBc); Ch 12's front-end loss (S8-DR-18) noted against the criterion.
- Results: no two-transmitter product to 7th order within ±15 MHz of 2025 MHz, GPS L1 or L2; clock harmonic 2080 MHz and product 2200 − 2×80 = 2040 MHz fall inside the receiver preselector (passed to S6); bus-ripple allocation for `ttc_tx` passed to S3.

## S8 Chapter 14 — Changes

### 2026-12-01 — Pass 1: first draft (agent S8d)

- Wrote `chapters/14_rf_verification.md` (about 7 900 words): sections 14.1–14.7 as PLAN.md; Worked examples 14.1 (RVM using Chapter 1's RF-01…RF-16 plus derived requirements), 14.2 (conducted sensitivity chain, uncertainty ±0.46 dB, guard-banded levels −120.5 / −125.3 dBm), 14.3 (far-field distances and chamber size), 14.4 (compatibility test: levels, symbol rates, numpy BPSK test-set check); 8 problems with answers.
- Scripts: `ch14_test_uncertainty.py`, `ch14_chamber_size.py`, `ch14_problems.py`. Numbers in `NUMBERS_ch14.md`.
- Figures: `fig_s8_14_1_test_flow.py`, `fig_s8_14_2_sensitivity_setup.py`, `fig_s8_14_3_chamber.py`, `fig_s8_14_4_compat.py`.
- Reconciled with Chapter 8: adopted its far-field rule max(2D²/λ, 10λ, 10D) (first draft used 3λ); whole-6U S-band 4.42 m (chamber ≈ 6.4 m), UHF 6.85 m; script cross-checks ch08_far_field.json to 1 mm. Frequency spare cited from Chapter 2 (8.1 kHz BOL, 2.0 kHz EOL).
- Plan deviations: compatibility test demodulation with satlink-rx / gr-satellites described, not run (satlink-rx absent; gr-satellites not installed); test-set check simulated instead. CCSDS 412.0-G-1 not cited (unverified).
- No new finding.

## S8 Chapter 15, front and back matter, appendices — Changes

### 2026-12-01 — Pass 1 (agent S8d, last agent of the volume)

- Wrote `chapters/15_licensing_handover.md` (about 6 300 words): sections 15.1–15.6; Worked examples 15.1 (PFD vs RR Table 21-4), 15.2 (licence data extract), 15.3 (operations data set), 15.4 (commissioning tests vs O1 cards); 6 problems with answers. Scripts `ch15_pfd.py`, `ch15_ops_dataset.py`, `ch15_problems.py`; figures `fig_s8_15_1_dataflow.py`, `fig_s8_15_2_pfd.py`, `fig_s8_15_3_rssi_agc.py` (added).
- Findings: **S8-DR-21** PFD exceeds Table 21-4 by 24.8 / 15.2 / 12.2 dB at 2 W (agrees with L1 H3 to 0.03 dB; adds that the reference radio's 24 dBm floor needs a ≈16 dB attenuator step, and that boresight gain adds 3.5 dB); **S8-DR-22** RSSI is an isotropic level (−117.5 dBm zenith), so the −105 / −100 dBm thresholds always trip and AGC yellow-low trips below 16.5°; **S8-DR-23** COM-006 margin table 0.7–1.2 dB above manual and `link_budget_ladder.py`.
- Front matter `00_front_matter.md` (title page, How to Use This Book, Using This Book with the C2O Tools) and back matter `99_back_matter.md` (About, Licence, AI acknowledgement, Colophon) written from O1's model and aligned with the drafted chapters (burn wire per S8-DR-01; worst margin after proposed corrections ≈10 dB).
- Appendices: A units (`a_units.py`), B data sheet generated by `b_datasheet.py`, C validation cases (`c_validation.py`, 21/21 PASS; the three C2O tools do not exist yet), D standards map, E glossary, **F design-review register** (S8-DR-01…23, merged duplicates: Ch1/Ch9 burn wire; Ch8/Ch10/Ch12 patch bandwidth).
- **Renumbering not applied to Chapters 1–12** (outside this agent's files). Mapping in Appendix F Table F.2; apply with `python3 analysis/ch15_dr_renumber.py --apply` (dry run verified). Chapters 13–15 and appendices already use final IDs.
- Editor notes: chapter titles 1–8 are sentence case, 9–15 title case; Ch 5 notes NUMBERS.md S1 omits the 4-byte ASM (symbol rates +0.31 %); the book's figures use DejaVu Sans (variable Montserrat renders thin).

## 2026-12-03 — Review and integration pass (independent reviewer)

- Reran all 115 drafting scripts (analysis and figures) from a clean shell with `review/run_all.py`: all pass and every `.json`/`.out` output and every figure PNG reproduced bit for bit. No script writes outside the volume. Two scripts added (`analysis/rv_independent_checks.py`, `analysis/ch13_spurious_limit.py`); final rerun 117/117 PASS.
- Applied the final finding identifiers S8-DR-01…23 to Chapters 1–12 (Table F.2 mapping), removed every "(provisional)" mark, linked findings in the chapters the register lists, and corrected the register's chapter list for S8-DR-01.
- Merged the per-chapter NUMBERS, SOURCES, EXTENSIONS and CHANGES files into the volume files (per-chapter files kept); added the extension reconciliation (E13–E15 and amendments) and PLAN.md's "volume as written" section.
- Technical corrections: atmospheric-loss law described as configured (0.5 dB at ≥ 30°, scaled below; not a zenith value); acquisition-window guard reconciled between Ch 2 (propagated, 8.1 / 2.0 kHz) and Ch 6 (closed form, 8.56 / 2.49 kHz); RR Appendix 3 spurious limits applied in Ch 7 and Ch 13 (46.0 dBc at 2 W, 43 dBc for the 1 W beacon, so a 40 dBc beacon harmonic would fail); DC/DC sidebands placed in the spurious domain (Ch 13); Ch 4/Ch 7 back-off figures reconciled (2.73 dB without AM/PM, 2.94 dB with); Ch 3/Ch 6 received-power bookkeeping reconciled; ASM omission in the configured symbol rates noted in Ch 4; untraced "5 MHz channel" removed from Ch 5; answer added to Problem 2.6; reference lists added to Chapters 9–12.
- Cross-references: Figures 9.2/9.3 renumbered (scripts and PNGs renamed) to the order of first reference; Figure 2.1 moved to its first reference; early forward references in Ch 5 and Ch 7 reworded; Tables 4.1, 4.3, 4.5 and 3.4–3.5 referenced in the text; `\text{}` removed from two equations; chapter titles 1–8 set in title case and "Learning objectives" headings harmonised.
- House style: about 40 sentence rewrites (announced counts, reversal frames, emphatic ", not" contrasts, one stock word); em-dash density now 0.16–0.97 per 1 000 words in every chapter.
- Sources: CCSDS413 and ITU_SM329 [RECHECK] items settled or bounded (see SOURCES.md); RR Appendix 3 limit added under ITU_RR; ISGPS200 merged. Full log in REVIEW.md.

## 2026-12-15 — GenCube review pass (findings file 15c, rulings of 15 December)

Applied the S8 rows of `15c_books_S5_S6_S7_S8.md` under the change brief of 15 December 2026. No file under `sim/` was changed and the PDF was not rebuilt.

- **Legal notice (S8-20, ruling 2).** `00_front_matter.md`: series notice under `# Notice` between the `legal-notice:v1` markers; pointers at the head of Chapter 15 and in §2.1.2.
- **Wet mass (S8-19, ruling 6).** Front matter 12.40 kg to 12.378 kg.
- **Supply range (S8-06, S8-01, ruling 1).** The reference transceiver's 11 to 28 V range is stated in the Chapter 6 opening, Table 6.2 and Appendix B (two generated rows: bus range 24.0 to 33.6 V, stated supply range) and taught as finding **S8-DR-24** in new §6.7.2, with no design fix. Cross-referenced to S3-DR-29, D2-DR-22 and D4-DR-18. 41.7 % = (28.0 − 24.0)/(33.6 − 24.0).
- **New §6.7 (S8-N1, S8-07, S8-16).** Radios and antennas as purchased items: interface classes, Table 6.3 of published headline values (no pin tables), the reading of the reference part (supply, CAN FD with the vendor's CSP variant, GFSK). Chapter 4 remark extended to the control and data interface; Chapter 9 names the antenna system's supply and bus. Outcome 6, Problem 9 and its answer added.
- **RF inhibits (S8-10, ruling 3).** New §1.3.5 with Table 1.4: three independent inhibits on each transmitter from the series chain (SW-A, SW-B in the positive line, SW-C in the return), the beacon on its unswitchable `ttc_rx` line, finding **S8-DR-25** (after separation only a timer holds the beacon silent), no option chosen. New §14.4.4 on inhibit, timer and day-in-the-life tests; §15.4.1 updated.
- **45-minute rule (S8-11).** S8 now uses V2's timeline: first transmission at 1900 s = 31.67 min, 13.33 min early, finding V2-DR-16 (was 31.2 and 13.8 min from a sum that left out the 30 s power-up state). `ch09_deploy_energy.py` changed and rerun; Figure 9.2 redrawn; Chapters 1, 9, 15 and the number logs aligned. Chapter 1 no longer reads the early transmission as coming "before the limit" without saying it breaks the wait.
- **Launch provider's table (S8-12).** §15.4.1: turn-on table, no transmission while attached, six blocked S-band windows, pointer to V2 Chapter 10, and the recheck needed if the downlink moves to 2205.0 MHz under S8-DR-02.
- **Ranging (S8-18, ruling 6).** The configuration commands ranging (`TTC_RANGING_START/STOP`, `ranging_status`) and S5 X2 uses two-way range with no range-rate. E6 revised from "no turnaround ranging" to a non-coherent transceiver with a ranging channel; WE2.1, S8-DR-03 (text, register row and entry), §6.4, Table 6.2, the Chapter 6 summary, the glossary, Appendix B (generator changed) and PLAN.md's S5 row aligned. Open: a transponder delay budget for S5's 10 m and 5 m.
- **Thruster EMC (S8-14).** §13.7.2 takes up S5's hand-over: RF discharge at a few megahertz and kilovolt converters as emitters, supplier data needed, Table 13.2 unchanged; §13.7.5 and the summary limit the compatibility statement to the thruster off; §14.5 adds the firing case (S5 row PR-19).
- **Spectrum and licensing (S8-03, -04, -05, -08, -09).** §2.1.2 and §15.1.1: the operator prepares and enters the ITU filing, the administration sends it; Resolution 32 route to be asked of ISED; §2.1.2: SMSE-008-22 and the two 2026 consultations as dated notes; §2.2.4: responsible amateur, signals in clear, licence still needed; §2.3.1: Space Explorer, IARU status pages and SatNOGS before proposing a channel. Each carries a to-be-confirmed marker where research note 02 was unconfirmed or secondary.
- **Grounding and test-set citations (S8-02, S8-15).** §13.5.1: the coax-bonded RF chain as a deliberate multi-point ground (NASA-HDBK-4001A); §13.2.2: GSFC-HDBK-8007 and the SUNSAT and RAX cases.
- **Housekeeping rate (S8-17, ruling 6).** 1378.5 / 1588 bit/s and 9.9 % (the `ttc.yaml` comment) replaced by 1759.4 / 2026 bit/s and 12.7 %, summed from `telemetry/hk_structures.yaml` as in S7; `ch01_requirements_table.py` and `ch05_frame_expansion.py` now compute it (2026.4 and 2032.8 bit/s with the ASM). Chapters 1 and 5 and the number logs updated. Conclusions unchanged.
- **Scripts run (all exit 0).** `ch01_requirements_table.py`, `ch05_frame_expansion.py`, `ch09_deploy_energy.py`, `b_datasheet.py` (regenerates Appendix B; only the three intended rows differ), `fig_s8_09_2_deploy_sequence.py`.
- **Sources.** Section J of `SOURCES.md`: seven entries with status "GenCube note".
- **Not changed.** S8-13 (PFD, fine); S8-21 (0.366 m is the settled 366.0 mm rail length; no 6.8 kg or J-SSOD value occurs in S8). The SID 11 packet is 28 bytes in S8 (the `ttc.yaml` comment) and 29 octets in S7 (from the structures); left for the owner.

- **CANopen (owner decision, second pass).** §6.7.2 paragraph on the reference radio no longer says that S6 gives EOSAT-1's buses a CANopen layer: the baseline defines no higher layer on the CAN buses (S6 §6.2.3), so the sentence now sends the radio's CSP variant to the interface control document.
