# S8 — *Spacecraft Communications: Transceivers and Antennas* — Plan

Status: drafted (pass 1, 2026-12-01) and reviewed (review pass 2026-12-03, see REVIEW.md). All 15 chapters, six appendices (A–F), front and back matter exist. The research plan below is kept as written on 2026-12-01; where it differs from the chapters, the section "The volume as written" and the chapters govern (brief §9). Companion files: SOURCES.md (60 verified references and 3 closed further-reading entries), NUMBERS.md (baseline N1–N6, S1–S3, then every chapter's numbers), EOSAT1_EXTENSIONS.md (E1–E12 plus E13–E15 and the amendments reconciled on 2026-12-03), TOOLS.md, CHANGES.md, REVIEW.md.

## Purpose and audience

S8 teaches the engineer who owns a small spacecraft's radio how to specify, design, analyse, build, test and hand over its telemetry, tracking and command (TT&C) chain: the frequency plan and licence data, the transmitter and receiver, the modem and on-board coding, the power amplifier, the antennas and their accommodation on the body, the feed chain, electromagnetic compatibility and the RF verification campaign. It is written for final-year undergraduates, graduate students and early-career engineers who have met link budgets at the level of D1, *Concurrent Spacecraft Design*, Chapter 11, and want to do the spacecraft-side work.

Boundary with O2, *Signals from Orbit*: O2 receives the signal on the ground (noise, ground antennas and G/T, demodulation, synchronisation, decoding, measuring a receiver). S8 stops at the spacecraft's antenna aperture on the downlink and starts there on the uplink. Where both need the same equation (FSPL, Eb/N0), S8 states it in one line and cites O2 for the derivation; S8 derives what O2 does not: EIRP chains, spacecraft G/T and receiver sensitivity, encoders and modulators as hardware, PA linearity and spectral regrowth, spacecraft antennas and patterns on a body, matching and feed networks, EMC and RF test.

The flight example is EOSAT-1: cold-redundant S-band transceiver (2025.0 MHz up at 4 kbit/s, 2200.0 MHz down at 1/16/128 kbit/s), two hemispherical patches on ±Z, and a separate 437.5 MHz UHF beacon on a tape-spring dipole. The baseline numbers are in NUMBERS.md: every rung closes at the 5° mask with 26.0 dB (HIGH, Troll) to 52.0 dB (SAFE, Inuvik) of margin; the uplink closes with 39.7 dB; the beacon with 29.1 dB. A link this comfortable shifts the design questions to bandwidth, power, heat, antenna coverage, compatibility and licensing, which is where S8 spends most of its pages.

Target (2026-12-01): 15 chapters + 5 appendices, 100 000–113 500 words. As written: 15 chapters + 6 appendices, about 114 000 words.


## The volume as written (review pass 2026-12-03)

Chapter files `chapters/01_…` to `15_…`, appendices `91_…` to `96_…`, front matter `00_front_matter.md`, back matter `99_back_matter.md`. About 114 000 words in all, of which about 102 000 in the fifteen chapters, inside the brief's 70 000–120 000.

**Table P.1** — Chapters as written: words, worked examples, problems (all with answers), figures (in order of placement) and the analysis scripts each chapter cites.

| Chapter | Words | Worked examples | Problems | Figures | Scripts cited |
|---|---|---|---|---|---|
| Chapter 1 — The Spacecraft Radio: Functions, Requirements and the EOSAT-1 Baseline | 6,591 | 1 | 8 | fig_s8_01_1_rf_chain, fig_s8_01_2_rvm | ch01_requirements_table |
| Chapter 2 — Spectrum: Bands, Allocations and the Frequency Plan | 7,354 | 4 | 8 | fig_s8_02_2_doppler, fig_s8_02_3_rung_spectra, fig_s8_02_1_allocations | ch02_doppler, ch02_frequency_plan |
| Chapter 3 — The Link Budget from the Spacecraft Side | 7,559 | 7 | 9 | fig_s8_03_1_eirp_waterfall, fig_s8_03_2_margin_elevation, fig_s8_03_3_margin_sphere, fig_s8_03_4_mc_margin | ch03_downlink_budget, ch03_margin_statistics, ch03_pattern_margin, ch03_tsys_cascade, ch03_uplink_budget |
| Chapter 4 — Modulation for the Spacecraft Transmitter | 6,066 | 3 | 7 | fig_s8_04_1_constellations, fig_s8_04_2_psd, fig_s8_04_3_regrowth | ch02_frequency_plan, ch04_iq_imbalance, ch04_occupied_bw, ch04_pa_regrowth, ch04_problems |
| Chapter 5 — Channel Coding and Framing on Board | 7,062 | 3 | 8 | fig_s8_05_1_tm_path, fig_s8_05_2_cltu_rejection, fig_s8_05_3_ber_curves | ch05_cltu, ch05_coding_gain, ch05_frame_expansion, ch05_problems |
| Chapter 6 — Transceiver Architectures and Software-Defined Radios | 6,690 | 5 | 8 | fig_s8_06_1_architectures, fig_s8_06_2_level_diagram, fig_s8_06_3_acquisition, fig_s8_06_4_phase_noise_loss | ch06_acquisition, ch06_phase_noise, ch06_problems, ch06_receiver_spec |
| Chapter 7 — Power Amplifiers and the Transmit Chain | 5,621 | 4 | 8 | fig_s8_07_1_amam, fig_s8_07_2_regrowth, fig_s8_07_3_efficiency, fig_s8_07_4_thermal_transient | ch07_pa_operating_point, ch07_pa_thermal, ch07_problems, ch13_spurious_limit |
| Chapter 8 — Antenna Fundamentals for the Spacecraft Engineer | 6,065 | 3 | 8 | fig_s8_08_1_patch_vs_hemisphere, fig_s8_08_2_dipole_pattern, fig_s8_08_3_polarisation, fig_s8_08_4_smith | ch08_directivity, ch08_far_field, ch08_patch_bandwidth, ch08_polarisation_loss, ch08_problems, ch10_patch_design |
| Chapter 9 — Wire and Deployable Antennas | 8,267 | 4 | 7 | fig_s8_09_2_deploy_sequence, fig_s8_09_1_dipole_impedance, fig_s8_09_3_body_pattern | ch09_beacon_coverage, ch09_body_dipole, ch09_body_match, ch09_dipole, ch09_mom, ch09_problems |
| Chapter 10 — Patches, Helices, Horns, Arrays and Reflectarrays | 6,596 | 3 | 8 | fig_s8_10_1_patch_geometry, fig_s8_10_3_array_factor, fig_s8_10_4_deployables, fig_s8_10_2_patch_patterns | ch10_apertures, ch10_array, ch10_helix, ch10_patch_design, ch10_problems |
| Chapter 11 — Accommodation: Antennas on the Spacecraft Body | 6,178 | 4 | 7 | fig_s8_11_1_gain_map_switch, fig_s8_11_2_gain_map_splitter, fig_s8_11_3_exceedance, fig_s8_11_4_layout | ch11_coverage_stats, ch11_pass_switching, ch11_problems, ch11_two_patch |
| Chapter 12 — Feeds: Transmission Lines, Connectors, Filters and Matching | 5,775 | 4 | 7 | fig_s8_12_1_feed_chain, fig_s8_12_2_matching, fig_s8_12_3_diplexer | ch12_diplexer_isolation, ch12_feed_cascade, ch12_matching, ch12_multipactor, ch12_problems |
| Chapter 13 — EMC, RFI and Self-Compatibility | 7,898 | 4 | 8 | fig_s8_13_1_emc_matrix, fig_s8_13_2_desense, fig_s8_13_3_spur_chart | ch13_conducted_emission, ch13_desense, ch13_problems, ch13_spur_scan, ch13_spurious_limit |
| Chapter 14 — RF Verification: From Unit Test to Compatibility Test | 7,970 | 4 | 8 | fig_s8_14_1_test_flow, fig_s8_14_2_sensitivity_setup, fig_s8_14_3_chamber, fig_s8_14_4_compat | ch08_far_field, ch13_desense, ch14_chamber_size, ch14_problems, ch14_test_uncertainty, ch15_ops_dataset |
| Chapter 15 — Licensing Interface and Hand-over to Operations | 6,333 | 4 | 6 | fig_s8_15_1_dataflow, fig_s8_15_2_pfd, fig_s8_15_3_rssi_agc | ch15_ops_dataset, ch15_pfd, ch15_problems |

**Table P.2** — Appendices and back matter as written.

| Appendix | File | Words |
|---|---|---|
| Appendix A — Decibels, Constants and Units | `91_appendix_a_units.md` | 1,381 |
| Appendix B — EOSAT-1 RF Data Sheet | `92_appendix_b_datasheet.md` | 1,693 |
| Appendix C — Tool Validation Cases | `93_appendix_c_validation.md` | 1,381 |
| Appendix D — Standards Map | `94_appendix_d_standards.md` | 1,238 |
| Appendix E — Glossary | `95_appendix_e_glossary.md` | 1,660 |
| Appendix F — Register of Design-Review Findings | `96_appendix_f_design_review_register.md` | 3,287 |
| About This Book | `99_back_matter.md` | 1,624 |

Deviations from the plan below, all accepted at review:

- Analysis scripts are named `chNN_<topic>.py` (plan: `NN_<topic>.py`); several chapters added scripts (`ch03_problems.py`, `ch08_patch_bandwidth.py`, `ch09_mom.py`, `ch09_body_*`, `ch10_apertures.py`, `ch12_multipactor.py`, `ch13_problems.py`, `ch15_problems.py` and others). The review added `ch13_spurious_limit.py` (RR Appendix 3 limits) and `rv_independent_checks.py`.
- Figures were added or replaced: Fig 2.3 uses analytic raised-cosine spectra (not smo_rfsim samples); Fig 5.2 (CLTU rejection) added, so the BER curves are Fig 5.3; Fig 6.4 (phase-noise loss) added; Fig 7.2 (regrowth) added and Fig 7.4 is a thermal transient in place of the planned thermal-path schematic; Fig 8.1 (patch against hemisphere) added; Fig 9.2/9.3 renumbered at review to the order of first reference (deployment sequence 9.2, body pattern 9.3); Fig 10.4 plots aperture-limited gain against area instead of NASA_SOA9 Table 9-2 data; Fig 13.2/13.3 swapped to the order of first reference; Fig 15.3 (RSSI and AGC) added and the data-flow diagram is Fig 15.1.
- Tools not installed in the drafting environment were replaced by in-volume scripts: NEC by a thin-wire moment-method solver (`ch09_mom.py`), openEMS by a transmission-line patch model, scikit-rf by direct T/ABCD cascades, skyfield by sgp4 with a GMST rotation. The compatibility-test demodulation of Ch 14 is described, and a numpy BPSK test-set check is simulated, because satlink-rx and gr-satellites were not available.
- Appendix F (register of design-review findings S8-DR-01 to S8-DR-23) was added to the five planned appendices.
- Chapter 1 runs to about 6 600 words (plan 5 500) and Chapter 9 to about 8 300 (plan 6 500); Chapter 7 is about 5 600 (plan 6 500).

Open questions Q1–Q8 below are now carried as findings: Q1 → S8-DR-01, Q2 → S8-DR-14 and S8-DR-15, Q3 → S8-DR-06 (with E7), Q4 → S8-DR-03, Q5 → S8-DR-04, Q6 → S8-DR-05, Q7 → S8-DR-08, Q8 → NUMBERS N4 (29.1 dB used) and the 5 MHz figure, which stays out of the text.

## Conventions for every chapter

Opening paragraph and learning outcomes; sections as below; at least one EOSAT-1 worked example with inputs from `sim/configs/eosat1/` (path and key) or from EOSAT1_EXTENSIONS.md; a verification paragraph (how the result is checked by analysis, test, inspection or review); summary; 5–10 problems; references by key. Figures are drawn by `figures/scripts/fig_s8_<ch>_<n>_<slug>.py` writing to `figures/out/`; every computed number comes from an `analysis/` script and is logged in NUMBERS.md.

---

## Part I — The radio and its spectrum

### Chapter 1 — The spacecraft radio: functions, requirements and the EOSAT-1 baseline (5 500 words)

Learning outcomes:
1. List the TT&C functions (telecommand reception, telemetry transmission, tracking) and map each to a unit of the RF chain.
2. Write verifiable RF requirements (frequency, EIRP, G/T, sensitivity, data rate, BER, occupied bandwidth, coverage) and assign a verification method to each.
3. Read the EOSAT-1 RF configuration (`ttc.yaml`, `rfsim.yaml`, `ground_stations.yaml`) and reconstruct its requirement set.
4. Explain why EOSAT-1 carries a second, independent UHF beacon chain, in terms of single points of failure.

Sections:
- 1.1 What the radio does
  - 1.1.1 Telecommand, telemetry and tracking
  - 1.1.2 The RF chain from modem to aperture
  - 1.1.3 The radio in the mission: power, data, attitude, thermal
- 1.2 From mission need to RF requirements
  - 1.2.1 Requirement types and the communication-system activities of ECSS-E-ST-50
  - 1.2.2 Margin policy for RF budgets
  - 1.2.3 The RF verification matrix
- 1.3 EOSAT-1's radios
  - 1.3.1 The S-band prime chain and its rate ladder
  - 1.3.2 The UHF beacon and why it is a separate box
  - 1.3.3 The power arrangement: always-on receiver, switched transmitter
- 1.4 Reading the rest of the book

Worked example 1.1: reconstruct EOSAT-1's RF requirement table from `ttc.yaml` (`ul_freq_mhz` 2025.0, `dl_freq_mhz` 2200.0, `tm_rate_tiers`, `tc_uplink_rate_bps` 4000, `eirp_dbw` 3.0, `sc_gain_dbi` 3.0), `eps.yaml` (`transponder_power_w` 5, `transponder_hi_power_w` 11, `transponder_rx_power_w` 1.5) and manual/05_ttc.md; assign test/analysis/inspection to each line. Method: requirement-writing rules from ECSS_E10_02.

Figures: 1.1 functional block diagram of the EOSAT-1 RF chain (both radios, EPS lines `ttc_rx`/`ttc_tx`, OBC interfaces) — `fig_s8_01_1_rf_chain.py`, drawn from ttc.yaml/eps.yaml keys; 1.2 requirement-to-verification flow — `fig_s8_01_2_rvm.py` (schematic).

Analysis: `analysis/01_requirements_table.py` (extracts and tabulates the configured values).

Problems (6): write three RF requirements for a 3U UHF mission; find the untestable requirement in a given list; single-point-of-failure analysis of a one-radio design; redo the requirement table for the beacon; classify verification methods; identify which O1 contingency card exercises which RF unit.

Sources: ECSS_E50, ECSS_HB50, ECSS_E10_02, NASA_SOA9, YUEN82, CDS.

### Chapter 2 — Spectrum: bands, allocations and the frequency plan (7 000 words)

Learning outcomes:
1. Identify the ITU services and allocations a small spacecraft uses (space operation, space research, Earth exploration-satellite, amateur-satellite) and the bands for each.
2. Decide whether a mission qualifies for amateur-satellite frequencies, using RR 1.56/1.57 and the IARU coordination rules.
3. Build a frequency plan: channel choice, coherent turnaround ratio, Doppler and oscillator budget, occupied bandwidth against the allocation.
4. Compute the Doppler shift and rate for a LEO pass and size the receiver acquisition range.
5. Prepare the technical data the licensing engineer needs (L1 interface).

Sections:
- 2.1 Who owns the spectrum
  - 2.1.1 The ITU Radio Regulations: services, allocations, Article 5
  - 2.1.2 Regional and national administrations; ISED in Canada
  - 2.1.3 SFCG and CCSDS frequency guidance
- 2.2 Bands for small spacecraft
  - 2.2.1 VHF and UHF
  - 2.2.2 S-band 2025–2110 / 2200–2290 MHz
  - 2.2.3 X- and Ka-band for payload data
  - 2.2.4 Amateur-satellite bands and who may use them
- 2.3 The frequency plan
  - 2.3.1 Choosing channels inside an allocation
  - 2.3.2 Coherent and non-coherent transponders; the 221/240 ratio
  - 2.3.3 Doppler and Doppler rate in LEO
  - 2.3.4 Oscillator accuracy, drift and the acquisition window
  - 2.3.5 Occupied bandwidth and unwanted emissions
- 2.4 What the RF engineer gives the licensing engineer
- 2.5 EOSAT-1's frequency plan, checked

Worked examples: 2.1 Doppler profile of an overhead and a 10° pass for EOSAT-1 at 2025.0, 2200.0 and 437.5 MHz (orbit.yaml TLE; N5: ±47.4/±51.5/±10.2 kHz at 5°); 2.2 coherent check: 2025.0 × 240/221 = 2199.095 MHz, so the configured pair is non-coherent (N5, E6); 2.3 occupied bandwidth of each rung against the downlink allocation (S1); 2.4 amateur-band eligibility of the UHF beacon (IARU_INFO; E12).

Figures: 2.1 allocation chart 400 MHz–2.3 GHz with EOSAT-1 channels — `fig_s8_02_1_allocations.py`, data typed from ITU_RR Article 5 table (redrawn); 2.2 Doppler and Doppler rate across passes — `fig_s8_02_2_doppler.py` (skyfield + orbit.yaml TLE); 2.3 spectra of the three rungs on one axis — `fig_s8_02_3_rung_spectra.py` (smo_rfsim modulator, SRRC 0.35).

Analysis: `02_doppler.py`, `02_frequency_plan.py` (turnaround, oscillator budget, occupied bandwidth).

Problems (8): service classification of five missions; Doppler at X-band; acquisition range with a ±2 ppm TCXO; coherent uplink for a chosen downlink channel; occupied bandwidth for 1 Mbit/s QPSK with LDPC; IARU eligibility case; licensing data checklist; frequency plan for a two-radio 3U.

Sources: ITU_RR, ITU_HBSS, ITU_SMALLSAT, ITU_SA2312, ISED_CPC, IARU_SAT, IARU_INFO, CCSDS401, ECSS_E50_05, ITU_SM1541, NASA_SOA9.

### Chapter 3 — The link budget from the spacecraft side (7 500 words)

Learning outcomes:
1. Build the EIRP chain from PA output to radiated power, including feed, switch and mismatch losses.
2. Compute spacecraft G/T and receiver sensitivity from a noise-figure cascade and an antenna temperature.
3. Compute downlink and uplink margins against elevation and identify the worst case.
4. Replace a scalar antenna gain by a pattern and compute attitude-dependent margin.
5. Apply worst-case and statistical (RSS, Monte Carlo) margin methods and state when each is acceptable.

Sections:
- 3.1 The budget in one line, and where O2 takes over
- 3.2 Transmit side
  - 3.2.1 PA output, back-off and the EIRP chain
  - 3.2.2 Feed and mismatch losses
- 3.3 Receive side on the spacecraft
  - 3.3.1 Antenna temperature of an Earth-facing antenna
  - 3.3.2 Noise-figure cascade and T_sys
  - 3.3.3 Sensitivity and dynamic range
- 3.4 Geometry: slant range, elevation and the cosec law
- 3.5 Attitude-dependent margin
- 3.6 Margin philosophy: worst case, RSS, Monte Carlo
- 3.7 EOSAT-1's budgets

Worked examples: 3.1 downlink margins per rung and station at 5° (ttc.yaml, ground_stations.yaml; N2: worst 26.0 dB HIGH at Troll); 3.2 uplink (manual/05_ttc.md §3.1 inputs; N3: G/T −26.0 dB/K, margin 39.7 dB) and the inconsistency with the manual's "> 6 dB" and rfsim's 25 dB; 3.3 T_sys from E5 (649 K) against the manual's 800 K; 3.4 margin over a nadir-pointed pass with the E2 pattern; 3.5 UHF beacon budget (N4: 29.1 dB) and its line-by-line contrast with S-band.

Figures: 3.1 EIRP chain waterfall — `fig_s8_03_1_eirp_waterfall.py` (E4 breakdown); 3.2 margin versus elevation per rung, five stations — `fig_s8_03_2_margin_elevation.py`; 3.3 margin map over spacecraft body angles for the two-patch pair — `fig_s8_03_3_margin_sphere.py` (antpat + rflink); 3.4 Monte Carlo margin histogram — `fig_s8_03_4_mc_margin.py`.

Analysis: `03_downlink_budget.py`, `03_uplink_budget.py`, `03_tsys_cascade.py`, `03_pattern_margin.py`, `03_margin_statistics.py`.

Problems (9): budget for a 3U UHF beacon to a SatNOGS station; sensitivity of a receiver with NF 5 dB; effect of 1 dB extra cable loss on both directions; elevation of worst margin when atmospheric loss follows cosec; RSS of a given tolerance table; pattern null fraction for a single patch; why HIGH needs a 10° ground rule though it closes at 5°; uplink with a 2 m portable station; Monte Carlo with correlated tolerances.

Sources: YUEN82, CCSDS401, ITU_P618, ITU_P676, ECSS_E50, ECSS_HB50, DESCANSO8, NASA_SOA9.

## Part II — Signals and the transceiver

### Chapter 4 — Modulation for the spacecraft transmitter (7 000 words)

Learning outcomes:
1. Compare residual-carrier (PCM/PM) and suppressed-carrier (BPSK, QPSK, OQPSK, GMSK) schemes for TT&C by power efficiency, bandwidth and PA tolerance.
2. Compute occupied bandwidth from bit rate, coding and pulse shaping and check it against masks.
3. Explain why constant-envelope modulation suits a saturated PA, and quantify spectral regrowth for filtered QPSK.
4. Specify modulator impairments (I/Q phase and amplitude imbalance, carrier suppression) to CCSDS 401 limits.

Sections:
- 4.1 What the modulator must deliver
- 4.2 Residual-carrier modulation and subcarriers
- 4.3 Suppressed-carrier PSK
  - 4.3.1 BPSK and QPSK
  - 4.3.2 OQPSK and its envelope
  - 4.3.3 GMSK and GFSK
- 4.4 Pulse shaping and occupied bandwidth
- 4.5 Modulator impairments and their limits
- 4.6 The EOSAT-1 rungs: why BPSK low, QPSK high

Worked examples: 4.1 occupied bandwidth of the three rungs (S1: 3.11/49.76/99.51 kHz); 4.2 QPSK versus OQPSK envelope through a saturating PA model (smo_rfsim modulator + Rapp model, E9 operating point); 4.3 I/Q imbalance of 0.5 dB / 2° (rfsim `iq_imbalance` example) against CCSDS401 §2.4.12.

Figures: 4.1 constellations and envelopes BPSK/QPSK/OQPSK/GMSK — `fig_s8_04_1_constellations.py`; 4.2 PSD and SM.1541-style out-of-band roll-off — `fig_s8_04_2_psd.py`; 4.3 spectral regrowth versus back-off — `fig_s8_04_3_regrowth.py`.

Analysis: `04_occupied_bw.py`, `04_pa_regrowth.py`, `04_iq_imbalance.py`.

Problems (7): bandwidth of GMSK BT 0.5 at 9.6 kbit/s; envelope variation of filtered QPSK; choose modulation for a 2 W saturated SSPA; image rejection from imbalance; why the SAFE rung keeps BPSK; PCM/PM modulation index trade; 8PSK for an X-band payload.

Sources: CCSDS401, CCSDS413, DESCANSO3, ECSS_E50_05, ITU_SM1541, DEVARAJ19, ES_SBAND, GS_AX100.

### Chapter 5 — Channel coding and framing on board (6 500 words)

Learning outcomes:
1. Describe the CCSDS TM coding options (convolutional, RS, concatenated, turbo, LDPC) and the mandatory pseudo-randomiser, as functions implemented in the spacecraft.
2. Compute coded symbol rate and coding gain for a given scheme and BER target from CCSDS curves.
3. Describe on-board telecommand decoding (BCH and LDPC CLTUs) and its failure modes.
4. Choose where coding runs (radio FPGA, OBC, software) given rate, power and radiation constraints.

Sections:
- 5.1 The data path from packet to symbol
- 5.2 TM coding as hardware
  - 5.2.1 Convolutional encoder
  - 5.2.2 Reed–Solomon and interleaving
  - 5.2.3 Turbo and LDPC encoders
  - 5.2.4 Pseudo-randomiser and attached sync marker
- 5.3 Telecommand decoding on board
- 5.4 Coding gain in the budget
- 5.5 EOSAT-1's coding by rung

Worked examples: 5.1 encode one EOSAT-1 1115-byte frame (rfsim.yaml `ccsds.tm_frame_length`) through RS + conv with `smo_rfsim.ccsds` and count the expansion (×1.1518 × 2; S1); 5.2 coding gains 7.5/6.0 dB (ttc.yaml) checked against CCSDS130_1 curves at BER 10⁻⁵; 5.3 CLTU length and BCH correction capability for a 32-byte TC (rfsim CLTU format).

Figures: 5.1 TM path packet→frame→RS→randomiser→conv→symbols — `fig_s8_05_1_tm_path.py`; 5.2 BER versus Eb/N0 for uncoded, conv, concatenated, LDPC — `fig_s8_05_2_ber_curves.py` (computed from closed forms and simulation with smo_rfsim; CCSDS130_1 points used only as a check).

Analysis: `05_frame_expansion.py`, `05_coding_gain.py`, `05_cltu.py`.

Problems (7): expansion for RS E=8 I=5; LDPC 1/2 versus concatenated at 128 kbit/s; TC LDPC versus BCH (BALDI13); randomiser and transition density; SEU in an encoder — what the ground sees; coding gain needed to close a stowed-antenna case; frame length choice.

Sources: CCSDS131, CCSDS130_1, CCSDS132, CCSDS231, CCSDS232, BALDI13.

### Chapter 6 — Transceiver architectures and software-defined radios (7 500 words)

Learning outcomes:
1. Compare superheterodyne, direct-conversion and direct-sampling transceiver architectures for a small spacecraft.
2. Specify a receiver: noise figure, sensitivity, selectivity, dynamic range, acquisition and tracking.
3. Explain coherent transponders, turnaround ranging and Doppler, and when a non-coherent transceiver suffices.
4. Specify frequency generation: reference oscillator, synthesiser, phase noise and its effect on demodulation.
5. Evaluate an SDR against a fixed-function radio for mass, power, flexibility and radiation risk.

Sections:
- 6.1 Architectures
  - 6.1.1 Superheterodyne
  - 6.1.2 Direct conversion and its impairments
  - 6.1.3 Direct sampling and the SDR
- 6.2 The receiver
  - 6.2.1 Front end, LNA and selectivity
  - 6.2.2 Acquisition and carrier tracking
  - 6.2.3 Dynamic range and AGC
- 6.3 Frequency generation
  - 6.3.1 TCXO and OCXO
  - 6.3.2 Synthesisers and phase noise
- 6.4 Transponders and ranging
- 6.5 Redundancy, cross-strapping and the always-on receiver
- 6.6 EOSAT-1's transceiver specification

Worked examples: 6.1 receiver specification from E5 (NF 3.5 dB → T_sys 649 K, sensitivity −124.9 dBm, input −84 dBm at 5°); 6.2 acquisition window: ±47.4 kHz Doppler (N5) + ±4.4 kHz TCXO → ±60 kHz; 6.3 phase-noise loss for a 10 Hz linewidth (rfsim `phase_noise_linewidth_hz`) at 4 kbit/s; 6.4 what coherent ranging would need on EOSAT-1 (uplink 2025.833 MHz; CCSDS414_1, DSN214); 6.5 cold redundancy and the 24 h command-loss switch (ttc.yaml `cmd_loss_switch_timeout_s` 86400).

Figures: 6.1 three architectures — `fig_s8_06_1_architectures.py` (schematic); 6.2 receiver level diagram from antenna to ADC — `fig_s8_06_2_level_diagram.py`; 6.3 acquisition window and Doppler envelope — `fig_s8_06_3_acquisition.py`.

Analysis: `06_receiver_spec.py`, `06_phase_noise.py`, `06_acquisition.py`.

Problems (8): image frequency for a given IF; NF budget with a lossy diplexer; blocking by the own transmitter through finite diplexer isolation; acquisition sweep time; SDR versus fixed radio trade matrix; turnaround ranging error from group delay; TCXO ageing over 5 years; cross-strapping options.

Sources: DESCANSO9, DESCANSO13, YUEN82, CCSDS401, CCSDS414_1, DSN214, ECSS_E50_02, NASA_SOA9, ES_SBAND, GS_AX100.

### Chapter 7 — Power amplifiers and the transmit chain (6 500 words)

Learning outcomes:
1. Compare PA classes and technologies (GaAs, GaN, LDMOS) by efficiency, linearity and thermal behaviour.
2. Use P1dB, saturation, AM/AM and AM/PM to choose an operating point and back-off.
3. Compute DC power, dissipation and junction temperature for a PA operating point and apply derating.
4. Specify harmonic and spurious suppression and the output filter.

Sections:
- 7.1 What the PA must do
- 7.2 Classes and technologies
- 7.3 Linearity: compression, AM/AM, AM/PM, back-off
- 7.4 Efficiency, heat and derating
- 7.5 Harmonics, spurious and the output filter
- 7.6 PA control: power levels, telemetry and protection
- 7.7 EOSAT-1's PA ladder

Worked examples: 7.1 EOSAT-1 efficiency and heat: 2.0 W / 11 W → 18.2 %, 9.0 W dissipated (S2; eps.yaml, ttc.yaml, tcs.yaml `ttc_tx: {ttc: 0.85}`); 7.2 the 5.0 W level and the 45.5 % it implies (S2, E9); 7.3 orbit-average transmitter energy from `sim/tools/power_budget.py` (33.2 % duty, O1 NUMBER_LOG); 7.4 junction temperature of a 2 W GaN stage with the `ttc` node at the 55 °C yellow limit (mcs/limits.yaml `ttc.pa_temp`) and ECSS_Q30_11 derating.

Figures: 7.1 AM/AM and AM/PM of a Rapp/Saleh model — `fig_s8_07_1_amam.py`; 7.2 efficiency versus output power for class A/AB/E — `fig_s8_07_2_efficiency.py`; 7.3 PA thermal path to the structure — `fig_s8_07_3_thermal_path.py` (tcs.yaml conductance `ttc–structure` 0.8 W/K).

Analysis: `07_pa_operating_point.py`, `07_pa_thermal.py`, `07_tx_energy.py`.

Problems (7): back-off for OQPSK versus QPSK; DC power for 1 W at 25 % PAE; harmonic filter order for a −60 dBc requirement; thermal runaway check; power-level ladder for a 3U; PA telemetry set; effect of supply droop on output.

Sources: ECSS_Q30_11, ECSS_E20, ITU_SM329, ES_SBAND, GS_AX100, YUEN82, CCSDS401.

## Part III — Antennas

### Chapter 8 — Antenna fundamentals for the spacecraft engineer (6 500 words)

Learning outcomes:
1. Define and compute directivity, gain, efficiency, effective aperture and beamwidth.
2. Describe polarisation states, axial ratio and mismatch loss between two elliptical polarisations.
3. Relate input impedance, VSWR, return loss and bandwidth.
4. Distinguish near field and far field and state the far-field distance for a test.

Sections:
- 8.1 Radiation in one page
- 8.2 Directivity, gain and aperture
- 8.3 Patterns and how to read them
- 8.4 Polarisation and axial ratio
- 8.5 Impedance, matching and bandwidth
- 8.6 Near field, far field and reciprocity
- 8.7 What a spacecraft adds: the body, the ground plane and coverage

Worked examples: 8.1 uniform hemisphere 3.01 dBi and what EOSAT-1's 3.0 dBi means (N6); 8.2 polarisation loss of a linear dipole against a circular ground antenna, and Faraday rotation at 437.5 MHz (ttc.yaml `beacon.polarization_loss_db` 3.0; ITU_P531); 8.3 far-field distance for the S-band patch and the UHF dipole in a test range.

Figures: 8.1 pattern cuts and 3D pattern of a short dipole — `fig_s8_08_1_dipole_pattern.py` (antpat); 8.2 polarisation ellipse and mismatch loss versus axial ratios — `fig_s8_08_2_polarisation.py`; 8.3 Smith chart with VSWR circles — `fig_s8_08_3_smith.py` (scikit-rf).

Analysis: `08_directivity.py`, `08_polarisation_loss.py`, `08_far_field.py`.

Problems (8): gain from measured pattern integration; aperture of a 6.5 dBi patch at 2.2 GHz; mismatch loss at VSWR 2; polarisation loss for AR 3 dB vs AR 1 dB; far-field distance of a 0.3 m X-band patch array; beamwidth–gain rule; Faraday rotation through a pass; reciprocity in a test argument.

Sources: DESCANSO8, YUEN82, CCSDS401, ITU_P531, SKRF, OPENEMS.

### Chapter 9 — Wire and deployable antennas (6 500 words)

Learning outcomes:
1. Design monopoles, dipoles and turnstiles for VHF/UHF: length, impedance, balun, pattern.
2. Explain tape-spring, burn-wire and thermal-knife deployment and specify its verification.
3. Estimate the effect of the spacecraft body on a wire antenna's pattern and impedance.
4. Choose between linear and circular polarisation for a beacon on a tumbling spacecraft.

Sections:
- 9.1 The half-wave dipole and the quarter-wave monopole
- 9.2 Turnstiles and circular polarisation from wires
- 9.3 Baluns and feed networks for wires
- 9.4 Deployment mechanisms and their failure modes
- 9.5 The body as part of the antenna
- 9.6 EOSAT-1's UHF beacon dipole

Worked examples: 9.1 EOSAT-1 dipole: λ = 0.685 m, arm 0.170 m (geometry.yaml; E8), impedance and pattern on the 6U body (NEC); 9.2 deployment budget: burn-wire energy and timing against CDS rules (30 min timer in O1/ttc docs; CDS); 9.3 tumbling beacon: fraction of attitudes with gain above −10 dBi for dipole versus turnstile.

Figures: 9.1 dipole impedance versus length — `fig_s8_09_1_dipole_impedance.py`; 9.2 dipole pattern on the 6U body (NEC export) — `fig_s8_09_2_body_pattern.py`; 9.3 deployment sequence diagram — `fig_s8_09_3_deploy_sequence.py` (schematic from manual/05_ttc.md §2.3).

Analysis: `09_dipole.py`, `09_turnstile_coverage.py`, `09_deploy_energy.py`.

Problems (7): monopole length on a 10 × 10 cm face at 145.9 MHz; turnstile phasing network; burn-wire redundancy; detuning by the solar wing; coverage statistic for a random attitude; balun loss; deployment telemetry design.

Sources: ES_UHFANT, ISIS_ANT, CASTRO23, CDS, NEC4, DESCANSO8, ITU_P531.

### Chapter 10 — Patches, helices, horns, arrays and reflectarrays (7 500 words)

Learning outcomes:
1. Design a rectangular microstrip patch (dimensions, feed, circular polarisation) and predict its bandwidth and gain.
2. Size an axial-mode helix and a pyramidal horn for a given gain.
3. Compute array factor, grating lobes and scan loss for a small planar array.
4. Compare deployable high-gain options (helix, reflectarray, mesh, inflatable) for a 6U by gain, volume and pointing demand.

Sections:
- 10.1 The microstrip patch
  - 10.1.1 Cavity model and design equations
  - 10.1.2 Feeding and circular polarisation
  - 10.1.3 Bandwidth, substrate and temperature
- 10.2 Helices
- 10.3 Horns
- 10.4 Arrays and electronic steering
- 10.5 Reflectarrays, meshes and inflatables
- 10.6 EOSAT-1's S-band patch

Worked examples: 10.1 EOSAT-1 patch on RO4003C: W 45.2 mm, L 35.8 mm, εeff 3.35 (N6, E1), checked with the openEMS patch tutorial; 10.2 helix for 7 dBi at 2.2 GHz versus CASTRO23's UHF helix; 10.3 what an X-band payload downlink would need (2×2 patch array, DEVARAJ19 as reference class) and the pointing it demands from S4.

Figures: 10.1 patch geometry and fields — `fig_s8_10_1_patch_geometry.py`; 10.2 patch E- and H-plane patterns, cavity model vs openEMS — `fig_s8_10_2_patch_patterns.py`; 10.3 array factor and scan loss — `fig_s8_10_3_array_factor.py`; 10.4 gain versus stowed volume for deployables — `fig_s8_10_4_deployables.py` (data from NASA_SOA9 Table 9-2 and cited papers, redrawn).

Analysis: `10_patch_design.py`, `10_helix.py`, `10_array.py`.

Problems (8): patch on FR-4 versus RO4003C; resonance shift with temperature; truncated-corner CP design; helix turns for 10 dBi; grating-lobe limit; scan loss at 45°; reflectarray versus patch array trade; horn size at Ka.

Sources: DESCANSO8, YUEN82, OPENEMS, NASA_SOA9, DEVARAJ19, LEVEQUE19, CASTRO23, SUDO23, MAZINGUE22, CHANDRA22.

### Chapter 11 — Accommodation: antennas on the spacecraft body (6 000 words)

Learning outcomes:
1. Predict the combined pattern of two or more antennas on a body, including interference where patterns overlap.
2. Compute coverage statistics and attitude-dependent margin for nominal and tumbling attitudes.
3. Identify blockage, multipath and coupling from solar arrays, booms and payload apertures.
4. Choose an antenna layout and feed scheme (switch or splitter) from a coverage requirement.

Sections:
- 11.1 Why accommodation decides coverage
- 11.2 Superposition of antennas on a body
- 11.3 Switch or splitter
- 11.4 Blockage, scattering and coupling
- 11.5 Coverage statistics
- 11.6 EOSAT-1's two patches

Worked examples: 11.1 two patches on ±Z (geometry.yaml positions, E2 pattern): coverage map, nulls in the equatorial belt, gain exceedance; 11.2 splitter versus switch: 3.01 dB per patch and the interference ripple (N6, E3); 11.3 nadir-pointed pass: which patch sees which station and when to switch; 11.4 tumbling after separation: probability that the HIGH rung closes, and why LOW and SAFE close regardless.

Figures: 11.1 Mollweide gain map of the two-patch pair (switch) — `fig_s8_11_1_gain_map_switch.py`; 11.2 same with splitter showing ripple — `fig_s8_11_2_gain_map_splitter.py`; 11.3 gain-exceedance curves — `fig_s8_11_3_exceedance.py`; 11.4 antenna layout on the 6U (from geometry.yaml) — `fig_s8_11_4_layout.py`.

Analysis: `11_two_patch.py`, `11_coverage_stats.py`, `11_pass_switching.py`.

Problems (7): ripple period versus patch separation; third patch on +X; blockage by a deployed wing; coverage for a sun-pointing safe mode; switching logic from attitude; coupling between UHF dipole and S-band patch; coverage requirement wording.

Sources: DESCANSO8, OPENEMS, NEC4, YUEN82, NASA_SOA9.

## Part IV — Feeds, compatibility and verification

### Chapter 12 — Feeds: transmission lines, connectors, filters and matching (6 000 words)

Learning outcomes:
1. Compute loss, mismatch and phase of a feed chain from S-parameters.
2. Design a matching network (L-section, stub) for an antenna.
3. Specify diplexers, filters, switches and hybrids, including TX-to-RX isolation.
4. Screen a low-power chain for multipactor and passive intermodulation.

Sections:
- 12.1 Lines and connectors in a small spacecraft
- 12.2 S-parameters and cascades
- 12.3 Matching networks
- 12.4 Diplexers, filters, switches and hybrids
- 12.5 Multipactor and passive intermodulation at low power
- 12.6 EOSAT-1's feed chain

Worked examples: 12.1 E4 breakdown of the 2.0 dB implementation loss (`ttc.yaml` `implementation_loss_db`) as a scikit-rf cascade; 12.2 matching the E1 patch from a simulated impedance; 12.3 diplexer isolation needed so the 2 W downlink does not desensitise the receiver at 175 MHz separation (E5, E11); 12.4 multipactor screening at 2 W, S-band (ECSS_E20_01).

Figures: 12.1 feed chain block diagram with losses — `fig_s8_12_1_feed_chain.py`; 12.2 return loss of patch before and after matching — `fig_s8_12_2_matching.py`; 12.3 diplexer response and isolation — `fig_s8_12_3_diplexer.py`.

Analysis: `12_feed_cascade.py`, `12_matching.py`, `12_diplexer_isolation.py`.

Problems (7): cascade of three lossy mismatched sections; quarter-wave transformer; filter order for 80 dB isolation; switch versus hybrid loss; cable length error and phase; multipactor margin check; connector choice.

Sources: SKRF, ECSS_E20_01, ECSS_HB20_01, ECSS_E20, YUEN82.

### Chapter 13 — EMC, RFI and self-compatibility (7 000 words)

Learning outcomes:
1. Write an EMC control plan for a small spacecraft based on ECSS-E-ST-20-07 and MIL-STD-461 test methods.
2. Quantify receiver desensitisation from in-band interference and set a self-compatibility criterion.
3. Screen harmonic and intermodulation products of on-board emitters against receivers.
4. Identify external RFI risks (ground emitters, other satellites) and their mitigation.

Sections:
- 13.1 EMC as an interface requirement
- 13.2 Emission and susceptibility: conducted and radiated
- 13.3 Receiver desensitisation and the self-compatibility margin
- 13.4 Harmonics, intermodulation and frequency planning
- 13.5 Grounding, shielding, harness and DC/DC converters
- 13.6 External interference
- 13.7 EOSAT-1's compatibility analysis

Worked examples: 13.1 desense criterion −135 dBm in the 4 kHz TC bandwidth (E11, from E5's noise floor); 13.2 harmonic/IM screen (S3: no product within 15 MHz to fifth order), extended to seventh order and to GPS L2 and DC/DC frequencies from S3/S6 volumes; 13.3 UHF beacon 5th harmonic at 2187.5 MHz and its required suppression relative to the S-band downlink; 13.4 conducted emission on the `ttc_tx` line at 11 W.

Figures: 13.1 emission and susceptibility test matrix — `fig_s8_13_1_emc_matrix.py` (table-figure); 13.2 spur chart: emitters, products and victim bands — `fig_s8_13_2_spur_chart.py` (spurscan); 13.3 desense versus interference-to-noise ratio — `fig_s8_13_3_desense.py`.

Analysis: `13_desense.py`, `13_spur_scan.py` (spurscan), `13_conducted_emission.py`.

Problems (8): desense from a −130 dBm spur; harmonic suppression needed at GPS L1; IM3 from two transmitters; tailoring RE102 for an S-band receiver; DC/DC switching harmonic in the TC band; shielding effectiveness; ground station RFI at 2025 MHz; EMC test sequence.

Sources: ECSS_E20_07, ECSS_HB20_07, MIL461G, GEVS, ITU_SM329, CCSDS401, ECSS_E20.

### Chapter 14 — RF verification: from unit test to compatibility test (8 000 words)

Learning outcomes:
1. Plan an RF verification campaign across unit, subsystem and system levels with conducted and radiated tests.
2. Specify antenna pattern measurements (anechoic chamber, compact range, near-field scanning) and their uncertainty.
3. Define functional and performance RF tests in thermal vacuum and the end-to-end test with flight software.
4. Plan the RF compatibility test with the ground station and the network, using recorded signals.

Sections:
- 14.1 Verification philosophy for the RF chain
- 14.2 Unit tests: conducted measurements
  - 14.2.1 Power, spectrum, spurious, frequency
  - 14.2.2 Receiver sensitivity and BER
  - 14.2.3 Modulation quality
- 14.3 Antenna measurements
  - 14.3.1 Anechoic and compact ranges
  - 14.3.2 Near-field scanning
  - 14.3.3 Measuring the antenna on the spacecraft
- 14.4 System RF tests and thermal vacuum
- 14.5 EMC test campaign
- 14.6 RF compatibility with the ground station
- 14.7 EOSAT-1's RF test plan

Worked examples: 14.1 EOSAT-1 RF verification matrix (requirements from Ch 1, methods T/A/I/R); 14.2 sensitivity test: attenuator chain from signal generator to −124.9 dBm with uncertainty budget; 14.3 pattern test of the patch: far-field distance and chamber size (Ch 8 numbers); 14.4 compatibility test: SAFE/LOW/HIGH demodulation with satlink-rx and gr-satellites on recorded `smo_rfsim` IQ, plus the UHF beacon (SID 11).

Figures: 14.1 test flow from unit to launch site — `fig_s8_14_1_test_flow.py`; 14.2 conducted sensitivity set-up — `fig_s8_14_2_sensitivity_setup.py`; 14.3 chamber geometry and quiet zone — `fig_s8_14_3_chamber.py`; 14.4 compatibility-test configuration — `fig_s8_14_4_compat.py`.

Analysis: `14_test_uncertainty.py`, `14_chamber_size.py`.

Problems (8): uncertainty budget for an EIRP measurement; chamber size at UHF; TVAC frequency drift acceptance; BER test duration for 10⁻⁶ at 90 % confidence; antenna measured on a mock-up versus flight; RF inhibits and CDS rules during test; compatibility test checklist; anomaly from a failed compatibility test.

Sources: ECSS_E10_03, ECSS_HB10_03, ECSS_E10_02, GEVS, MIL461G, ECSS_E20_07, CASTRO23, CDS, GRSAT, SKRF.

### Chapter 15 — Licensing interface and hand-over to operations (5 500 words)

Learning outcomes:
1. Assemble the RF technical data a licence application and ITU filing need (frequencies, bandwidths, powers, antenna patterns, PFD at the Earth's surface).
2. Compute power flux density at the Earth's surface and compare it with the limit that applies.
3. Produce the RF section of the spacecraft user manual and the parameters operations needs (RSSI definition, margins, calibrations, FDIR thresholds).
4. Plan in-orbit RF commissioning and the first contact.

Sections:
- 15.1 From design data to licence data
- 15.2 Power flux density at the Earth
- 15.3 The RF user manual and the operations data set
- 15.4 First contact and RF commissioning
- 15.5 Lessons from flight
- 15.6 EOSAT-1 hand-over

Worked examples: 15.1 PFD at the surface from 6.0 dBW EIRP at 513 km and 5°, per 4 kHz and per MHz (limit value to be taken from ITU_RR Article 21 when fetched); 15.2 EOSAT-1 RF data sheet for ISED (ISED_CPC); 15.3 operations data set: RSSI definition (O1 Table 10.5 gives −118 dBm overhead, which matches isotropic received power at the station rather than power at the receiver input; to be confirmed against `ttc_basic`), margins by rung, `cmd_loss_rssi_threshold_dbm` −105; 15.4 commissioning sequence against O1 LEOP and commissioning cards.

Figures: 15.1 PFD versus elevation — `fig_s8_15_1_pfd.py`; 15.2 data flow from design to licence and to the MCS database — `fig_s8_15_2_dataflow.py`.

Analysis: `15_pfd.py`, `15_ops_dataset.py`.

Problems (6): PFD for a 1 W UHF beacon; filing data checklist; RSSI definition reconciliation; first-contact margin with antenna stowed; commissioning test list; interference complaint response.

Sources: ITU_RR, ITU_HBSS, ITU_SMALLSAT, ISED_CPC, IARU_SAT, IARU_INFO, CDS, ECSS_E50, GRSAT.

## Appendices

- **Appendix A — Decibels, constants and units** (2 000 words): dB forms, k = −228.6 dBW/(K·Hz), FSPL forms; `91_appendix_a_units.md`.
- **Appendix B — EOSAT-1 RF data sheet** (3 000 words): every configured RF value with config path, plus E1–E12; generated by `analysis/b_datasheet.py` so it cannot drift from the configs.
- **Appendix C — Tool validation cases** (3 500 words): rflink, antpat, spurscan benchmark reproductions (TOOLS.md).
- **Appendix D — Standards map** (2 000 words): CCSDS/ECSS/ITU clause index by chapter.
- **Appendix E — Glossary** (2 500 words).
- **Appendix F — Register of design-review findings** (added during drafting): S8-DR-01 to S8-DR-23 with options and recommendations; `96_appendix_f_design_review_register.md`.

Word total: chapters 100 500 (5 500 + 7 000 + 7 500 + 7 000 + 6 500 + 7 500 + 6 500 + 6 500 + 6 500 + 7 500 + 6 000 + 6 000 + 7 000 + 8 000 + 5 500) + appendices 13 000 = 113 500 words before editing, aiming to land near 100 000.

## Interfaces with other volumes

| Volume | S8 takes | S8 gives |
|---|---|---|
| D1 *Concurrent Spacecraft Design* | Link-budget basics (Ch 11), band selection, EOSat-3U example | Detailed spacecraft-side methods behind D1's TT&C sizing |
| D2 *Space Systems Engineering* | Requirements, verification and margin policy | RF requirement set and verification matrix as a worked case |
| D3 *Space Environment* | Radiation (TID/SEE) for transceiver parts, ionosphere | Radiation-sensitive RF parts list; Faraday effect on UHF |
| D4 *Product Assurance and Reliability* | Derating, parts, FMEA method | RF chain FMEA inputs; EMC plan (E11) |
| S1 *Spacecraft Structures* | Face panels, deployable hinges, harness routing | Antenna mass, keep-out zones, deployment loads (E1, E8, E10) |
| S2 *Spacecraft Thermal Control* | `ttc` node, radiator, limits | PA dissipation 9.0 W while transmitting (S2, E9); patch temperature range |
| S3 *Spacecraft Power Systems* | `ttc_rx`/`ttc_tx` lines, load-shed order | DC power by mode (1.5 / 5 / 11 W), conducted-emission limits |
| S4 *Attitude Determination and Control* | Attitude modes, pointing accuracy, tumble rates | Attitude-dependent margin, patch-switching logic, pointing needs of high-gain options |
| S5 *Orbit Determination, Control and Propulsion* | GPS-based OD, TLE; two-way range through the transponder (S5 X2) | Doppler profiles; the non-coherent ranging channel and its delay calibration (E6 as revised 2026-12-15); thruster emission check received from S5 |
| S6 *On-board Computers and FPGAs* | FPGA resources, interfaces, clocks | Encoder/decoder placement (E7), clock frequencies for the spur screen |
| S7 *Flight Software* | TC handling, FDIR, command-loss timer | RF parameters, TX hold, rate-ladder gates as software requirements |
| P1 *Optical Payloads* | Imager data volume (4 MB image) | Downlink capacity per pass; X-band option for a payload-heavy successor |
| P2 *RF Payloads* | Payload RF bands and powers | Platform TT&C as a victim/emitter in payload EMC; shared antenna practice |
| V1 *Assembly, Integration and Test* | AIT sequence, facilities | RF test plan, chamber needs, compatibility test |
| V2 *Launch Interfaces and Procurement* | Launcher RF inhibits, CDS timing | RF inhibit design, transmission timing, radio procurement specification |
| O1 *Spacecraft Mission Operations* | Rate ladder in use, contingency cards (CTG-003/014/019/020, EMG-004), NUMBER_LOG | RF user-manual data, RSSI definition, commissioning tests |
| O2 *Signals from Orbit* | Ground reception, decoding, satlink-rx | Spacecraft emission parameters, recorded EOSAT-1 signals, shared station YAML |
| O3 *Space Situational Awareness Analysis* | — (minor) | RF characteristics usable for passive identification |
| L1 *Space Law, Licensing and Export* | Licensing procedure, ITU filing, export control of radios | Technical licence data (Ch 15), beacon band question (E12) |
| L2 *Space Sustainability* | Spectrum as a shared resource | Spectrum-efficiency figures (occupied bandwidth per bit) |

S1–S8 and P1–P2 titles above are working titles from the folder names; the series register (`books/series.yaml`) lists only D1, O1, O2 and O3 so far.

## Open questions for the author (8)

1. **Q1 Deployable patches.** The manual and O1 say the two S-band patches are released by a burn wire and that deployment gates the HIGH rung. Body-mounted patches are usual; the deployable on a CubeSat is normally the UHF dipole. Should S8 treat the burn wire as releasing the UHF dipole (and keep the HIGH gate as a commissioning flag), or keep deployable patches?
2. **Q2 Two-patch feed and the 3.0 dBi.** Are the patches switched (one at a time, full EIRP) or split (−3.01 dB each, interference ripple)? And may S8 present 3.0 dBi as the gain inside a 58° cone (E2) rather than an attitude-independent constant?
3. **Q3 Reference radio.** The EnduroSat S-band Transceiver is GFSK at 10–125 kbit/s; EOSAT-1 flies BPSK/QPSK with convolutional coding up to 128 kbit/s. Keep the EnduroSat part for mass and power and treat the modem as generic (E7), or name a CCSDS BPSK/QPSK radio instead?
4. **Q4 Ranging.** 2025.0/2200.0 MHz is not a 221/240 coherent pair (N5), but the parameter list has `ranging_status` and `range_km`. Is EOSAT-1 non-coherent with ground-derived range (E6), or should the uplink move to 2025.833 MHz?
5. **Q5 UHF beacon band.** IARU coordinates a non-amateur mission only on an administration's written direction; an EO mission with an operator does not fit RR 1.56. Keep 437.5 MHz for teaching with this caveat stated, or move the beacon to a space-operation band (decision shared with L1)?
6. **Q6 Uplink budget.** Manual §3.1's own inputs give 39.7 dB of uplink margin at 5°, against "> 6 dB" in the manual and a fixed 25 dB Eb/N0 in `rfsim.yaml`. Which figure is canonical, and should the ground EIRP of 53 dBW stay?
7. **Q7 PA levels.** The 1.0/2.0/5.0 W ladder implies 45.5 % efficiency at the top level, outside the 20–35 % range ttc.yaml cites. May S8 use the researched 0.25/1.0/2.0 W ladder in problems while budgets stay at 2.0 W (E9)?
8. **Q8 Comment values and the 5 MHz limit.** The beacon margin is 29.1 dB (comment says ~27 dB), and the "NASA S-band table: 5.00 MHz per mission" behind `max_symbol_rate` has no traced source. May S8 report 29.1 dB and omit the 5 MHz figure until a source is found?
