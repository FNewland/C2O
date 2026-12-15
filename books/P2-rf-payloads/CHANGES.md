# P2 — RF Payloads: changes

## 2026-12-01 — Research plan (pass 1)

- Read the drafting brief, the series README, O1 front and back matter, D1 Chapters 4 and 11, O1
  Chapter 2.8 and the payload position in Chapter 4, the EOSAT-1 configs (`orbit.yaml`,
  `geometry.yaml`, `subsystems/ttc.yaml`, `eps.yaml`, `payload.yaml`, `rfsim.yaml`,
  `simulation.yaml`) and the O1 number log; loaded the systems-engineering and aerospace skills and
  read the V&V, trade-study, satellite-comms and frontier-research references.
- Wrote `PLAN.md`: 15 chapters in four parts plus five appendices, outcomes, outlines, EOSAT-1 worked
  examples, figures, scripts, problems, sources, word estimates, interfaces with all other volumes,
  eight open questions.
- Defined the design-study variant EOSAT-1/AIS in `EOSAT1_EXTENSIONS.md` (E1–E7). No change to
  `sim/`.
- Wrote `SOURCES.md` with 48 references checked on 2026-12-01, a list of rejected items (one withdrawn
  SmallSat paper, one unresolved ITU identifier, one unreachable ISED page) and a list of sources
  still to find. The session's web-search allowance ran out during the pass; remaining items were
  checked by direct fetch of publisher pages and Crossref metadata.
- Wrote `TOOLS.md`: existing `sim/` modules and satlink-rx used; new `tools/rfpayload/`,
  `tools/geoloc/` and an SDR/GNU Radio lab set proposed, each with open benchmarks.
- Wrote and ran `analysis/00_baseline_check.py` (six headline numbers plus one supporting check);
  results and independent checks in `NUMBERS.md`, JSON in `analysis/00_baseline_check.json`.
- No chapters written.


## 2026-12-03 — Independent review and integration

- Reran all analysis and figure scripts from a clean shell (all pass); guarded `ch14_yfactor.py` against writing bytecode into `tools/`; added refined-capacity shares to `ch11_gnssr.py`.
- Replaced provisional findings P2-DR-51/61/62 by P2-DR-06/07/08; renumbered figures and worked examples in order of first reference (scripts and PNGs renamed); inserted Figures 10.1, 12.1 and 14.1; captioned appendix tables; harmonised headings.
- Merged per-chapter NUMBERS, SOURCES, EXTENSIONS and CHANGES files into the volume files; added PLAN section 0 (volume as written).
- Verified and corrected sources (ANTHES2008, UNWIN2016, ITU-M1371-6, RR 5.340, IS-GPS-200N, FLORES2019; added ITU-P453); removed a remark drawn from a closed source.
- Fixed house-style hits; corrected Chapter 11's downlink shares and Chapter 1's pointer to P2-DR-06; stated the altitude convention in WE2.4.
- Full log in REVIEW.md.

## 2026-12-04 — Iodine propulsion baseline (revision pass)

EOSAT-1's propulsion moved to an NPT30-I2-class iodine gridded-ion thruster (`docs/compliance/EOSAT1_IODINE_BASELINE.md`).
P2's two indexed passages (Chapter 1 face table, Chapter 9 velocity direction) name only the thruster's position on
the −X face and its +X thrust axis, which did not change; they stay. The mass passages did change.

- **Scripts.** `ch01_resource_envelope.py` reads the wet mass from `prop.yaml` (12.378 kg) and records the 1.10 kg
  outside the thermal model with the 0.33 kg iodine saving; `ch13_sar_feasibility.py` mass ratio 85 / 12.378 = 6.87;
  `fig_P2_13_1_needs_vs_bus.py` label. All three rerun 2026-12-04 (`ch01_resource_envelope.json` written with `--json`).
- **Numbers that moved.** Wet 12.40 → 12.378 kg; EOSAT-1/AIS wet 12.7 → 12.678 kg, 0.678 kg over the CDS figure;
  mass outside the thermal model 0.77 → 1.10 kg; ICEYE mass ratio 6.85 → 6.87.
- **Chapters.** Front matter; Ch 1 (§1.5 mass paragraph, Table 1.4, P2-DR-01); Ch 13 (Table 13.4 mass row); Appendix F.
- **Findings.** P2-DR-01 gains option (d): book the AIS mass against the 0.33 kg the iodine unit saved, which keeps
  the wet mass at 12.378 kg but spends margin that `prop.yaml` holds for the series; the recommendation stays (a)
  unless the author releases that margin.
- Draft PDF rebuilt 2026-12-04.

## Chapter drafting logs (merged at review, 2026-12-03)

Drafting logs of the chapter passes, appended by chapter. Provisional finding numbers in these logs map to the final identifiers as P2-DR-51 → P2-DR-06, P2-DR-61 → P2-DR-07, P2-DR-62 → P2-DR-08; worked-example labels in them are the drafting labels, before the review renumbering listed in REVIEW.md.

<!-- merged from analysis/CHANGES_ch01.md -->
### P2 Chapter 1 — changes log

#### 2026-12-01 — first draft (agent for chapters 1–4)

- Wrote `chapters/01_rf_payloads_small_satellites.md` (about 6200 words) following PLAN §3 Chapter 1:
  sections 1.1–1.5, WE1.1 (resource envelope) and WE1.2 (interface requirements with T/A/R/I matrix),
  8 problems with answers.
- Script `analysis/ch01_resource_envelope.py` (+ JSON); numbers in `NUMBERS_ch01.md`.
- Figures 1.1 taxonomy, 1.2 accommodation (from geometry.yaml + E2), 1.3 N² diagram; scripts in
  `figures/scripts/fig_P2_1_*.py`, shared style `figures/scripts/p2style.py`.
- New sources (SOURCES_ch01.md): ECSS-E-ST-10-02C Rev.1, ECSS-E-ST-10-24C Rev.1 (ECSS listing page).
- Design-review findings (provisional numbers, last agent renumbers):
  - **P2-DR-01** Mass: EOSAT-1/AIS wet 12.7 kg, 0.7 kg above the CDS 12.00 kg figure that the baseline
    already waives in the 6UXL slot; recommended: extend the waiver as a variant waiver (V2 slot figure).
  - **P2-DR-02** Downlink: decoded AIS at the assumed 10⁶ msg/day (48.0 MB/day) exceeds LOW-rung daily
    capacity (46.4 MB/day); recommended: HIGH-pass playback (13 % of HIGH) plus receive-duty control.
- Plan deviations: problem set differs slightly from the PLAN's ideas (added P1.5, P1.7, P1.8; PLAN's
  "five ADS-B requirements" kept as P1.2). Section 1.4.1 cites RR No. 5.340 by number (from the Radio
  Regulations; the footnote number should be confirmed against ITU-RR2024 at edit).
- Interface requirement IR-THM-01 temperature limits are placeholders for S2.

<!-- merged from analysis/CHANGES_ch02.md -->
### P2 Chapter 2 — changes log

#### 2026-12-01 — first draft (agent for chapters 1–4)

- Wrote `chapters/02_signals_noise_sensitivity.md` (about 5900 words): sections 2.1–2.6, WE2.1 footprint,
  WE2.2 AIS budget (Table 2.3), WE2.3 Doppler (three routes incl. SGP4 with Earth rotation), WE2.4 cascade;
  8 problems with answers.
- Scripts `ch02_link_budget.py`, `ch02_cascade.py`, `ch02_doppler.py` (+ JSON, Doppler curves NPZ);
  numbers in `NUMBERS_ch02.md`. All H1–H3 values reproduced.
- Figures 2.1 footprint geometry, 2.2 AIS budget, 2.3 cascade, 2.4 Doppler.
- New source (SOURCES_ch02.md): ITU-R P.372-18 (2026), cited qualitatively only.
- Plan deviation: PLAN named `02_doppler_pass.py` using `smo_common.orbit.propagator`; the script uses the
  `sgp4` library directly with a GMST rotation on the sim's 6371 km sphere, to avoid importing GPL sim code
  into the CC BY volume's analysis. Ship site 60° N 20° W chosen (North Atlantic).
- Added an antenna-temperature sensitivity (Table 2.1): horizon margin reaches zero at T_ant = 2848 K. Not a
  design-review finding; flagged as a risk to be closed by an orbital VHF noise measurement source.
- WE2.4 shows SAW-first costs 1.99 dB; Chapter 4 resolves the linearity side with a pre-LNA LC low-pass.

<!-- merged from analysis/CHANGES_ch03.md -->
### P2 Chapter 3 — changes log

#### 2026-12-01 — first draft (agent for chapters 1–4)

- Wrote `chapters/03_payload_antennas.md` (about 5900 words): sections 3.1–3.8, WE3.1 monopole sizing,
  WE3.2 FOV and coupling, WE3.3 footprint patterns and diversity; 10 problems with answers.
- Scripts `ch03_antennas.py` (footprint grid NPZ) and `ch03_fov_clearance.py` (+ JSON); numbers in
  `NUMBERS_ch03.md`. NUMBERS S1 reproduced by an independent implementation.
- Figures 3.1 monopole patterns over footprint, 3.2 isoflux vs patterns, 3.3 gain vs aperture, 3.4 FOV.
- Design-review finding (provisional number):
  - **P2-DR-03** Zenith monopole inside st1's 25° baffle exclusion cone (min 19.5°, top 0.112 m). No root
    position fixes a vertical element; tilt toward −X costs along-track coverage; recommended 12° tilt toward
    +Y (29.4°/29.8° from st1/st2, no coverage loss, 0.123 m from the +Y wing sweep), plus stray-light check.
    Proposed E2 change in `EXTENSIONS_ch03.md`.
- Modelling assumption: monopole = half-wave-dipole pattern along its axis (2.15 dBi); body effects need
  a NEC-class model (verification item, Table 3.4).
- Plan deviations: PLAN problem "effective area of the TROPICS reflector from its beamwidth" replaced (beam-
  width not in a verified source) by a 0.10 m, 183 GHz reflector what-if; helix sizing uses the end-fire
  approximation D ≈ 4L/λ instead of a closed-source helix formula. Script names `ch03_antennas.py` instead of
  `03_antenna_patterns.py` per the drafting instruction's chNN naming.
- Open item for S8: zenith monopole 0.091 m from the zenith S-band patch (pattern ripple not computed).

<!-- merged from analysis/CHANGES_ch04.md -->
### P2 Chapter 4 — changes log

#### 2026-12-01 — first draft (agent for chapters 1–4)

- Wrote `chapters/04_rf_front_ends.md` (about 5700 words): sections 4.1–4.8, WE4.2 spur search, WE4.1
  blocking with pre-LNA filter sizing and level diagram; 8 problems with answers.
- Script `ch04_front_end.py` (+ JSON); numbers in `NUMBERS_ch04.md`. IM3 formula checked against a
  numerical two-tone simulation (agreement 10⁻⁷ dB); spur search checked by brute force and by the 12.5 MHz
  gcd lattice argument.
- Figures 4.1 architectures, 4.2 SFDR, 4.3 spur chart.
- New source (SOURCES_ch04.md): ECSS-Q-ST-30-11C Rev.2 (derating). MC-PSA4 data sheet re-fetched for OP1dB,
  OIP3 and absolute maxima.
- Design-review findings (provisional numbers):
  - **P2-DR-04** UHF beacon (1.0 W, 20 dB assumed isolation) drives the unprotected AIS LNA 12.0 dB into
    compression 2880 times a day; S-band at 5 W within 2.3 dB of compression. Recommended: seventh-order LC
    low-pass (230 MHz) ahead of the LNA; costs 0.30 dB, T_sys 397.9 K (meets IR-RF-01's 400 K with 2.1 K
    to spare); proposed E3 change in `EXTENSIONS_ch04.md`; measure isolations.
  - **P2-DR-05** OBC 80 MHz clock 2nd harmonic at 160.000 MHz, 1.975 MHz from AIS 1 inside the preselector
    passband; recommended: radiated-emission limit IR-EMC-01, verified on the integrated spacecraft.
- Plan deviations: PLAN's WE4.1 check "two-tone simulation in smo_rfsim" done with an own numpy simulation
  (no GPL import). PLAN problem 6 ("lowest IM order within 2 MHz of 1090 MHz") has no answer below order 30;
  reframed as the lattice problem (nearest grid point 1087.5 MHz at order 100).
- Note for Chapter 1/IR-RF-01: with the recommended filter the T_sys margin to 400 K is only 2.1 K
  (max filter loss 0.32 dB); the editor may relax IR-RF-01 to 420 K.

<!-- merged from analysis/CHANGES_ch05.md -->
### P2 Chapter 5 — changes

#### 2026-12-01 — first draft (agent P2b, chapters 5–8)
- Wrote `chapters/05_adc_sdr_processing.md` (≈7200 words), 3 worked examples, 10 problems.
- Scripts: `analysis/ch05_orbit_util.py` (shared SGP4 helper for Ch. 5–8), `analysis/ch05_adc_sdr.py`; log `NUMBERS_ch05.md`.
- Figures: fig_P2_5_1_bandpass, 5_2_ddc, 5_3_cic, 5_4_data_ladder (scripts in figures/scripts/, use shared `p2style.py` read-only).
- Plan deviations: script names follow the chNN_ convention; added Fig 5.4 (CIC response); WE5.1 refines H5 with SGP4 union contact.
- **P2-DR-51 (provisional):** H5's HIGH capacity (370.8 MB/day) is an upper bound; with station overlap (3015 s/day), the 10° HIGH policy and frame/HK overhead the payload capacity is 196.4 MB/day; decoded AIS is 24.4 % of it (H5: 13 %). H5 check (b) compared two sums and could not detect the overlap. Recommend replacing the H5 figure and planning HIGH time between imager and AIS.
- Sources: AD9361 data sheet facts added (`SOURCES_ch05.md`, also covers Ch. 6–8). Extension notes in `EXTENSIONS_ch05.md`.

<!-- merged from analysis/CHANGES_ch06.md -->
### P2 Chapter 6 — changes

#### 2026-12-01 — first draft (agent P2b)
- Wrote `chapters/06_ais_from_orbit.md` (≈5700 words), 3 worked examples, 9 problems.
- Script `analysis/ch06_ais.py`; log `NUMBERS_ch06.md`. Figures 6_1_gmsk, 6_2_slots, 6_3_detection, 6_4_arctic.
- Collision model with delay spread and capture; benchmark: M.2084 own formula 1405 vs 1420 (−1.0 %), this model 1527 (+7.5 %); Monte Carlo check of the analytic model.
- Plan deviations: WE6.3 became a diversity Monte Carlo (two-antenna end-to-end discussed in §6.6.2); revisit target 70° N 135° W; GMSK done in numpy (no `smo_rfsim` import); reporting interval taken from M.2084 (7 s) instead of an assumed 10 s.
- **P2-DR-61 (provisional):** E2 misquotes ERIKSEN2019 ("roughly doubled ship count"); measured ×1.51 ships, ×1.83 messages (Med). Amend wording.
- **P2-DR-62 (provisional):** 80 % single-pass capacity at 513 km ≈ 1540 ships in view; busy seas exceed it. Recommend channels 75/76 in the baseline (message 27 success 0.80 at 1500 ships).
- Note: E5/A4's 10⁶ messages/day is consistent with NorSat-1's 1.47 M (6 Aug 2017).

<!-- merged from analysis/CHANGES_ch07.md -->
### P2 Chapter 7 — changes

#### 2026-12-01 — first draft (agent P2b)
- Wrote `chapters/07_adsb_from_orbit.md` (≈5000 words), 4 worked examples, 10 problems. What-if only; no extensions.
- Script `analysis/ch07_adsb.py`; log `NUMBERS_ch07.md`. Figures 7_1_ppm, 7_2_garbling, 7_3_adsb_cn.
- Plan deviations: WE7.3 replaced recorded-frame pyModeS lab by own CRC-24/CPR decoding of published example frames plus a PPM Monte Carlo (no recording available); Fig 7.3 footprint map replaced by garbling curves (no coastline data offline); GOMX-1 frame-count comparison problem dropped (mission duration not in source); added WE7.4 data volume and thinning.
- No design-review finding (what-if). Observation: keeping every frame needs 9.7× HIGH capacity; on-board thinning required.

<!-- merged from analysis/CHANGES_ch08.md -->
### P2 Chapter 8 — changes

#### 2026-12-01 — first draft (agent P2b)
- Wrote `chapters/08_spectrum_monitoring_geolocation.md` (≈5200 words), 5 worked examples, 10 problems.
- Script `analysis/ch08_geoloc.py`; log `NUMBERS_ch08.md`. Figures 8_1_roc, 8_2_tdoa_fdoa, 8_3_crlb.
- Plan deviations: `geoloc` tool does not exist; computed with own scripts. BARNES2017 benchmark not reproduced line by line (scenario details not read); compared in character only: single snapshot at 162 MHz is FDOA-limited (164 km), multi-snapshot TDOA reaches 73 × 14 m. Added AIS-position Doppler check (WE8.5) and per-burst TDOA CRLB (0.37 µs for AIS).
- No baseline finding. Requirement implications noted: emitter/receiver oscillator stability ≈10⁻⁸ over a pass for Doppler positioning; S5 orbit knowledge enters geolocation directly.

<!-- merged from analysis/CHANGES_ch09.md -->
### P2 Chapter 9 — changes log

#### 2026-12-01 — first draft (agent for chapters 9–12)

- Wrote `chapters/09_microwave_radiometry.md` (about 7500 words incl. tables): sections 9.1–9.10 following
  PLAN outcomes, WE9.1 NEΔT (0.197 K; TROPICS benchmark implies T_sys 3650 K and 0.48 K for the what-if),
  WE9.2 footprint and swath (2.86°, 25.6 km nadir, 1072 km swath), WE9.3 calibration budget (0.61 K RSS at
  250 K, Table 9.1), RS.2017 thresholds reproduced from 0.2 k ΔTe B within 0.42 dB (Table 9.2), scanner
  momentum vs EOSAT-1 wheels (0.29 %); 8 problems with answers.
- Scripts `ch09_radiometer.py`, `ch09_calibration_rfi.py` (+ JSON); numbers and checks in `NUMBERS_ch09.md`
  (Monte Carlo check of the radiometer equation; limiting cases of the calibration weights; RS.2017 table
  reproduction; flat vs spherical swath; Planck first-order offset).
- Figures 9.1 passive bands, 9.2 NEΔT vs τ and B, 9.3 calibration line and error.
- Plan deviations: (1) script names follow the `chNN_<topic>.py` convention instead of PLAN's
  `09_radiometer_equation.py` / `09_absorption.py` / `09_calibration_budget.py`. (2) Fig 9.1 is a schematic
  band chart (RS.2017 bands against line centres) and draws no opacity spectrum: a Liebe/P.676 line-by-line
  model needs a spectroscopic table that is not among the verified open sources, and SpaceCDF's P.676
  approximation covers only 1–40 GHz. Recommend adding ITU-R P.676 Annex 1 (free) as a source and redrawing.
  (3) Added Section 9.9 (radiometer verification outline, Table 9.3).
- Tools: no `tools/rfpayload` exists (TOOL_MAP assigns the link/receiver core to T14 `sclink`, S8); all
  numbers computed with the chapter scripts.
- EOSAT-1 values used: `orbit.yaml` (altitude, radius, mean motion), `geometry.yaml` (faces, velocity +X),
  `subsystems/aocs.yaml` (wheel rotor inertia, 5500 rpm), `subsystems/ttc.yaml` (437.5 / 2200 MHz).
  No new extensions (what-if inputs are ASSUMPTIONS in NUMBERS_ch09.md).
- Design-review findings: none against the EOSAT-1 baseline.
- House-style pass done (reversal frames, summary closers, stock words, em dashes: none in body text).

<!-- merged from analysis/CHANGES_ch10.md -->
### P2 Chapter 10 — changes log

#### 2026-12-01 — first draft (agent for chapters 9–12)

- Wrote `chapters/10_gnss_radio_occultation.md` (about 6000 words): sections 10.1–10.9, WE10.1 occultation
  count by SGP4 simulation (473 settings/day; 336 aft ±45°; 672 fore+aft) with a three-way check against the
  analytic count N n sinρ sin45° (exact agreement, 457/457, when GPS is frozen at infinity; Table 10.1),
  WE10.2 limb C/N0 (53.7 dB-Hz with a 10 dBic array above the atmosphere, 44.5 dB-Hz at the surface after
  defocusing; 28.7 dB-Hz at 10 km with the existing zenith patch); Abel forward/inverse round trip (0.013 %);
  defocusing, Fresnel resolution (1.34 km), clock requirement (5.6e-14) vs the 12 ppm TCXO; RO receiver gap
  table vs the EOSAT-1 GPS receiver; 8 problems.
- Scripts `ch10_occultation_count.py`, `ch10_abel_limb.py` (+ JSON); `NUMBERS_ch10.md`.
- Figures 10.1 RO geometry (schematic), 10.2 one day of tangent points, 10.3 bending profile and Abel round trip.
- Plan deviations: SGP4 via the `sgp4` package (same model and TLE as `smo_common.orbit.propagator`, not
  imported, as in Chapter 2); GPS is a nominal 31-satellite Keplerian constellation [ASSUMPTION]. The plan's
  check "analytic rate estimate" became the three-way decomposition in Table 10.1. Added accommodation and
  data-volume analysis (Section 10.8) and a verification table.
- Source issues (see SOURCES_ch10.md): ANTHES2008 statements not checked against full text (page failed to
  load); KURSINSKI1997 used as further reading only; no commercial CubeSat RO paper verified.
- Observations for a future RO variant (not baseline findings): a 10 dBic L1 limb array (0.048 m²) would
  take 58 % of the −X face, which carries 0.060 m² of body cells and the UHF dipole root; the zenith GPS
  patch cannot serve RO. RO data at 16.1 MB/day is 35 % of the LOW daily capacity.
- No new extensions; no design-review finding against the baseline. House-style pass done.

<!-- merged from analysis/CHANGES_ch11.md -->
### P2 Chapter 11 — changes log

#### 2026-12-01 — first draft (agent for chapters 9–12)

- Wrote `chapters/11_gnss_reflectometry.md` (about 5450 words): sections 11.1–11.8, WE11.1 specular points
  under EOSAT-1 for one orbit (3.34 mean with incidence < 45°, 2–5; analytic cap estimate 3.52; Snell residual
  0.0003°), iso-delay/iso-Doppler geometry (1-chip radius 17.34 km flat, 16.09 km spherical), glistening zone
  (145 km at mss 0.02), first-principles geometric-optics DDM, WE11.2 SNR (−5.6 dB per 1 ms, 9.4 dB after
  1000 looks with 6 dBi) with energy-conservation check (0.18 dB from the flat-mirror limit) and CYGNSS
  scaling check (+8.0 dB for 14 dBi at 510 km); altitude scaling (waveform −1.91 dB vs 1/h −1.93 dB; peak bin
  −1.10 dB); DDM calibration section (Table 11.1); accommodation and data volume; 8 problems.
- Script `ch11_gnssr.py` (+ JSON); `NUMBERS_ch11.md`.
- Figures 11.1 geometry and iso-delay/iso-Doppler contours, 11.2 simulated DDM, 11.3 specular tracks.
- Plan deviations: DDM computed for the nadir geometry only (flat local plane, receiver Doppler only); the
  ZV-type model is coded from the geometric-optics σ0 with Gaussian slopes, with |R|² and mss as assumptions.
  Added Section 11.5.1 (calibration) and verification table (Table 11.2).
- Observations for a future variant (not baseline findings): a 6 dBi L1 nadir antenna needs 85 % of the
  −Z face (imager, radiator and nadir S-band patch already there); full DDMs (258.5 MB/day) would take 70 %
  of the HIGH daily capacity.
- No new extensions; no design-review finding against the baseline. House-style pass done.

<!-- merged from analysis/CHANGES_ch12.md -->
### P2 Chapter 12 — changes log

#### 2026-12-01 — first draft (agent for chapters 9–12)

- Wrote `chapters/12_sar_fundamentals.md` (about 5300 words): sections 12.1–12.11, derivations of range and
  azimuth resolution (with the v_g/v_s spaceborne correction), the SAR radar equation and NESZ (derived in
  the text and checked by a second route), PRF limits, minimum antenna area, timing diagram, modes,
  range-Doppler processing with RCM, interferometry and polarimetry, data volume, verification table.
- WE12.1 (ICEYE-class radar from EOP-ICEYE at EOSAT-1's 513 km): NESZ −17.8 dB at 30° (published "better
  than −17 dB"); B_D 4760 Hz; PRF floor 5474 Hz; timing diagram leaves windows 5245–5295 and 5500–5545 Hz;
  selected 5520 Hz (oversampling 1.16, τ 27.2 µs); 30 km of the 52.5 km beam swath usable; A_min 1.07 m²
  vs 1.28 m². WE12.2 Sentinel-1 IW swath 274.3 km vs published 250 km (+9.7 %).
- Point-target simulation (`ch12_point_target.py`): range 1.328 m and azimuth 1.418 m −3 dB widths equal to
  0.886 c/2B and 0.886 L/2; PSLR −13.29 dB.
- Scripts `ch12_sar.py`, `ch12_point_target.py` (+ JSON); `NUMBERS_ch12.md`.
- Figures 12.1 SAR geometry (schematic), 12.2 timing (zebra) diagram, 12.3 point-target response.
- Plan deviations: PLAN's `12_sar_timing.py` / `12_point_target.py` / `12_nesz.py` merged into
  `ch12_sar.py` and `ch12_point_target.py`. The plan's check "azimuth resolution L/2 = 1.6 m" is given with the
  spaceborne correction (1.48 m). Transmit duty 15 % chosen to match Chapter 13's WE13.1 assumption.
- Note for the Chapter 13 author: the 513 km PRF windows are only about 45 Hz wide at 30° incidence and
  the raw rate (384 Mbit/s average for 100 MHz, 20 % window) is 3000 × EOSAT-1's HIGH rate.
- No new extensions; no design-review finding against the baseline (the radar is a what-if). House-style
  pass done.

<!-- merged from analysis/CHANGES_ch13.md -->
### P2 Chapter 13 — changes log

#### 2026-12-03 — first draft (agent P2d, chapters 13–15, appendices, front and back matter)

- Wrote `chapters/13_small_satellite_sar.md` (≈7200 words): sections 13.1–13.7 per PLAN, derivations (NESZ scaling
  with aperture, take energy, battery source resistance and maximum power transfer, pulse buffer, raw SAR rate,
  multipactor voltage), WE13.1 energy and power of a 60 s ICEYE-class take on the EOSAT-1 battery, WE13.2 one scene
  against the S-band downlink; verdict table; 8 problems with answers.
- Script `ch13_sar_feasibility.py` (+ JSON, NPZ); `NUMBERS_ch13.md`. Figures 13.1 needs-vs-bus ratios, 13.2 take timeline.
- Headline: energy fits (34.2 Wh, 1.2 orbits to recharge) but the 0.05 Ω internal resistance (`eps.yaml`) drops the bus
  below the 28.4 V load-shed level 5 s into a 2 kW take; 13.3 kW peak is 2.5× the battery's maximum transfer; one
  10 s scene = 843 MB = 4.3 days of HIGH; X-band ≈9.4 Mbit/s for 20 scenes/day.
- Plan deviations: Fig 13.1 "mass–power map of small SARs" replaced by a needs-vs-resources ratio chart (only one small
  SAR, ICEYE, is in the verified sources). Problem 4 made quantitative (peak RF voltages). Receive window computed from
  the swath's echo spread (70 %), not the 20 % assumed in Ch. 12 P12.5; the difference is explained in the text.
- No baseline finding (the radar is a what-if). No new sources or extensions.

<!-- merged from analysis/CHANGES_ch14.md -->
### P2 Chapter 14 — changes log

#### 2026-12-03 — first draft (agent P2d)

- Wrote `chapters/14_calibration_test_verification.md` (≈7800 words): sections 14.1–14.8; WE14.1 verification matrix
  for Table 1.5 (Table 14.1); WE14.2 Y-factor with uncertainty budget; WE14.3 PER curve from synthesised AIS with
  Doppler, oscillator error and IQ imbalance; antenna range, EMC/self-compatibility, TVAC via `tools/testlevels`,
  radiometer and radar calibration, in-orbit calibration; 9 problems with answers.
- Scripts `ch14_yfactor.py`, `ch14_per_curve.py` (+ JSON); `NUMBERS_ch14.md`. Figures 14.1 verification flow,
  14.2 Y-factor set-up, 14.3 PER curve.
- Closes assumption A3: 20 % PER at C/N 9.9 dB (sensitivity −118.8 dBm, horizon margin 8.7 dB).
- Plan deviations: PER simulation in numpy (no `smo_rfsim` GPL import), as Chapters 2, 4 and 6. Theoretical-GMSK check
  replaced by the MSK limiting case against Q(√(2Eb/N0)) plus a paired-error PER check. Tool used: `tools/testlevels`
  (T5) for TVAC ranges and cycle counts.
- New design-review findings (final numbers): **P2-DR-09** IR-RF-01 (400 K) unverifiable by Y-factor with the
  P2-DR-04 filter (2.1 K margin vs ±18 K for ±0.2 dB ENR); recommend 420 K + end-to-end sensitivity requirement.
  **P2-DR-10** protoflight TVAC range −30..+60 °C equals IR-THM-01 non-operating limits (zero margin); owner S2.
- No new sources (GEVS, MIL-STD-461, ECSS-E-10-02/-03, -20-07, AISCATCHER, PYMODES, BLACKWELL2018 already verified).

<!-- merged from analysis/CHANGES_ch15.md -->
### P2 Chapter 15 — changes log

#### 2026-12-03 — first draft (agent P2d)

- Wrote `chapters/15_operating_rf_payloads.md` (≈6400 words): sections 15.1–15.8; WE15.1 day plan (SGP4, five
  stations, HIGH ≥10°), WE15.2 commissioning card in the O1 procedure format, WE15.3 housekeeping list and limits;
  trending, contingency cards, latency, licences and data policy, hand-over; 8 problems with answers.
- Script `ch15_day_plan.py` (+ JSON, NPZ); `NUMBERS_ch15.md`. Figures 15.1 day timeline, 15.2 mode diagram.
- Headline: receive north of 45° N = 25 % duty, 12.0 MB/day, 6.1 % of HIGH (48.9 % with 20 images; 67 % with continuous
  AIS), 1.58 W orbit-average, median latency 1.5 min (p95 43.5, max 81.2 min).
- Plan deviations: `smo_planner` not imported (GPL); its budget tracker reimplemented. Regions of interest simplified to a
  latitude band (no coastline data offline). Proposed SID 13, `RFP_` commands, new line index and limits recorded in
  `EXTENSIONS_ch15.md`.
- No new finding; no new sources.

#### 2026-12-03 — volume close-out (agent P2d, last agent of the volume)

- Waited for chapters 1–12; read all CHANGES/NUMBERS/EXTENSIONS files.
- Wrote `chapters/00_front_matter.md` (title page, preface, "Using this book with the C2O tools"),
  `99_back_matter.md` (About, Licence, AI acknowledgement, Colophon, adapted from O1), appendices
  `91_appendix_a_noise_decibels.md`, `92_appendix_b_signal_formats.md`, `93_appendix_c_tools_validation.md`,
  `94_appendix_d_sdr_labs.md`, `95_appendix_e_glossary.md`, and **`96_appendix_f_design_review_findings.md`** (register).
  Script `app_reference_tables.py` for Appendices A–B.
- Plan deviations: Appendix C retitled: `tools/rfpayload` and `tools/geoloc` do not exist and TOOL_MAP assigns the work to
  T14 `sclink` (S8) with a P2 module; Appendix C documents the scripts as reference implementation and lists 29
  validation cases. Appendix F (findings register) added beyond PLAN's A–E. Appendix B adds message 18; AIS field tables
  are summaries checked only for internal bit sums (ITU-M1371 PDF could not be fetched to re-verify field names).
- **Findings renumbered (final IDs).** P2-DR-01…05 unchanged; P2-DR-51 → **P2-DR-06** (Ch. 5), P2-DR-61 → **P2-DR-07**
  (Ch. 6), P2-DR-62 → **P2-DR-08** (Ch. 6); new **P2-DR-09**, **P2-DR-10** (Ch. 14). Chapters 5 and 6 still carry the
  provisional numbers in their text: the editor should replace them (not edited here; files owned by another agent).
- Editor notes: chapter titles of 5–8 are in sentence case, 1–4 and 9–15 in title case; NUMBERS.md H5 HIGH figure and
  assumption A3 to be updated (P2-DR-06; A3 closed by WE14.3); PLAN.md open questions unchanged.

## 2026-12-15 — GenCube review, findings P2-101 to P2-107 and the shared legal notice

Applied from `research/15d_books_V1_V2_L1_L2_P1_P2_O1.md` under the change brief of 15 December 2026. English only (no French copy of this draft volume exists). No number in the volume changed and no script was touched.

- **Notice (P2-107, ruling 2).** Front matter: new "Regulatory statements" paragraph with the shared legal notice between `<!-- legal-notice:v1 -->` markers.
- **P2-101 (missing).** §1.4.2: receive-only payloads and the filings (the bus licence and ITU filing remain; a passive sensor or receiving assignment can be recorded; ISED's expectation to be confirmed).
- **Receive-only rules for AIS and ADS-B (owner question 8).** New §1.4.3 "Receiving and using other people's signals": sections 2, 4 and 9 of the *Radiocommunication Act* as read on 15 December 2026, with the application to AIS and ADS-B marked to be confirmed with ISED. The former §1.4.3 is now §1.4.4 (Problem 1.6 reference updated). Appendix D opening, §6.8 and §8.8 point to it.
- **P2-102 (check).** §1.4.4: the licensing periods given as figures (126 days, 180 days, IARU panel interval, 186 to 547 days before launch) with pointers to L1.
- **P2-105.** §1.4.4: the microwave radiometer and the GNSS reflectometer placed against the RSSSA definition, with GAC as the decider.
- **P2-104.** §1.3.1: a free PC/104 slot does not show electrical fit; pointer to S6 and §5.5.1.
- **P2-103 (missing).** New §5.5.1 "A bought SDR as the payload": the questions to put to the vendor and the status recorded for each answer; no vendor pin table.
- **P2-106.** New §10.5.4 "Export status of the receiver", with a pointer to L1 Chapter 8; it names Chapter 11's receiver as the same case.

To be confirmed: see SOURCES.md §J. Not done: Chapter 11 has no export paragraph of its own (covered by the last sentence of §10.5.4); Chapter 15 §15.8 was not changed; the second, GenCube-built example (ruling 8).
