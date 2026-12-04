# P2 — RF Payloads: research plan

Volume P2 of the open space book series. Author and editor: Franz Newland. Licence: CC BY 4.0.
Plan drafted 2026-12-01 against C2O commit `77a9368` (sim configuration unchanged since the O1
number-log baseline `2373ae0`). Source keys refer to `SOURCES.md`; numbers to `NUMBERS.md`;
proposed values to `EOSAT1_EXTENSIONS.md`; tools to `TOOLS.md`.

## 0. The volume as written (updated at review, 2026-12-03)

The chapters were drafted in parallel and, where they differ from the plan below, the chapters win (brief §9). This section records the volume as written; sections 1–7 are the original research plan, kept for traceability.

**Structure.** 15 chapters in four parts, as planned, and **six** appendices (the plan had five): A Noise, decibels and link-budget reference; B Signal-format reference; C Analysis scripts, the payload tool module and validation cases; D Labs with software-defined radios and GNU Radio; E Glossary and acronyms; F Register of design-review findings (added: the ten findings P2-DR-01 to P2-DR-10). Front matter (preface, using the book with the C2O tools) and back matter (About, Licence, Acknowledgement of Generative AI, Colophon) are present. Total about 103000 words including tables (planned 95 000).

| File | Title | Words (approx.) |
|---|---|---|
| `00_front_matter.md` | --- | 1626 |
| `01_rf_payloads_small_satellites.md` | Chapter 1 — RF Payloads on Small Satellites | 6324 |
| `02_signals_noise_sensitivity.md` | Chapter 2 — Signals, Noise and Receiver Sensitivity | 5869 |
| `03_payload_antennas.md` | Chapter 3 — Antennas for RF Payloads | 5801 |
| `04_rf_front_ends.md` | Chapter 4 — RF Front Ends: LNAs, Filters, Mixers and Oscillators | 5597 |
| `05_adc_sdr_processing.md` | Chapter 5 — ADCs, Software-Defined Radio and On-Board Processing | 7092 |
| `06_ais_from_orbit.md` | Chapter 6 — AIS from Orbit | 5634 |
| `07_adsb_from_orbit.md` | Chapter 7 — ADS-B from Orbit | 4989 |
| `08_spectrum_monitoring_geolocation.md` | Chapter 8 — Spectrum Monitoring and RF Geolocation | 5161 |
| `09_microwave_radiometry.md` | Chapter 9 — Microwave Radiometry | 6798 |
| `10_gnss_radio_occultation.md` | Chapter 10 — GNSS Radio Occultation | 5758 |
| `11_gnss_reflectometry.md` | Chapter 11 — GNSS Reflectometry | 5020 |
| `12_sar_fundamentals.md` | Chapter 12 — Synthetic Aperture Radar Fundamentals | 4770 |
| `13_small_satellite_sar.md` | Chapter 13 — Small-Satellite SAR | 7125 |
| `14_calibration_test_verification.md` | Chapter 14 — Calibration, Test and Verification of RF Payloads | 7824 |
| `15_operating_rf_payloads.md` | Chapter 15 — Operating RF Payloads and Handing Over to Operations | 6438 |
| `91_appendix_a_noise_decibels.md` | Appendix A — Noise, Decibels and Link-Budget Reference | 1513 |
| `92_appendix_b_signal_formats.md` | Appendix B — Signal-Format Reference | 1654 |
| `93_appendix_c_tools_validation.md` | Appendix C — Analysis Scripts, the Payload Tool Module and Validation Cases | 1934 |
| `94_appendix_d_sdr_labs.md` | Appendix D — Labs with Software-Defined Radios and GNU Radio | 1546 |
| `95_appendix_e_glossary.md` | Appendix E — Glossary and Acronyms | 1238 |
| `96_appendix_f_design_review_findings.md` | Appendix F — Register of Design-Review Findings | 1282 |
| `99_back_matter.md` | About This Book | 1545 |

**Worked examples as numbered in the chapters.** At review the worked examples were renumbered in order of appearance (Chapter 2: plan WE2.4 → WE2.1, WE2.1 → WE2.2, WE2.2 → WE2.3, WE2.3 → WE2.4; Chapter 3: WE3.2 ↔ WE3.3; Chapter 4: WE4.1 ↔ WE4.2; Chapter 8: 8.4 ↔ 8.5; Chapter 15: WE15.2 ↔ WE15.3). The plan text below has been updated to the new labels; the drafting logs in CHANGES.md keep the old ones.

| ID | Worked example |
|---|---|
| WE1.1 | resource envelope for the hosted AIS payload |
| WE1.2 | interface requirements and their verification |
| WE2.1 | the EOSAT-1/AIS front end |
| WE2.2 | the EOSAT-1 footprint |
| WE2.3 | AIS ship-to-EOSAT-1 budget at nadir and horizon |
| WE2.4 | Doppler at AIS and ADS-B frequencies |
| WE3.1 | sizing the AIS monopoles |
| WE3.2 | what two monopoles give across the footprint |
| WE3.3 | field-of-view clearance and coupling checks |
| WE4.1 | spur search for EOSAT-1/AIS |
| WE4.2 | blocking by the spacecraft's transmitters |
| WE5.1 | Decoded AIS versus raw IQ on the EOSAT-1 downlink |
| WE5.2 | ADC dynamic range for the AIS channels |
| WE5.3 | Power budget of the SDR |
| WE6.1 | Ships in view and detection probability over the North Atlantic and the Canadian Arctic |
| WE6.2 | Diversity gain of two orthogonal monopoles |
| WE6.3 | Revisit of the Beaufort Sea and detection latency |
| WE7.1 | Reproducing ITU-R M.2413 |
| WE7.2 | What-if: a 3 dBi nadir patch on EOSAT-1 |
| WE7.3 | Frame success against C/N by simulation |
| WE7.4 | ADS-B data volume on the EOSAT-1 downlink |
| WE8.1 | Detecting an AIS burst at the edge of coverage |
| WE8.2 | Survey of a 100 MHz band with a 56 MHz SDR |
| WE8.3 | Doppler positioning of a VHF emitter from one EOSAT-1 pass |
| WE8.4 | Consistency check of a reported AIS position |
| WE8.5 | What-if: EOSAT-1 and a trailing twin, TDOA and FDOA |
| WE9.3 | Calibration error budget for the 183 GHz what-if channel |
| WE9.2 | Footprint and swath of a 4 cm, 183 GHz scanner at 513 km |
| WE9.1 | NEΔT of the 183 GHz what-if channel |
| WE10.1 | Occultations per day from EOSAT-1 |
| WE10.2 | C/N₀ of a setting GPS L1 C/A signal at the limb |
| WE11.1 | Specular points under EOSAT-1 over one orbit |
| WE11.2 | SNR of an ocean specular reflection seen by EOSAT-1 |
| WE12.2 | Sentinel-1 IW swath from its published geometry |
| WE13.1 | energy and power of a SAR take on EOSAT-1 |
| WE13.2 | one SAR scene against the EOSAT-1 downlink |
| WE14.1 | verification matrix for EOSAT-1/AIS |
| WE14.2 | Y-factor measurement of the EOSAT-1/AIS front end |
| WE14.3 | PER against input power with synthesised AIS signals |
| WE15.1 | a day of EOSAT-1/AIS operations |
| WE15.2 | the EOSAT-1/AIS housekeeping list and its limits |
| WE15.3 | the AIS payload commissioning card |

**Figures as written** (numbered in order of first reference; scripts renamed to match at review).

| Figure | Script | Caption (start) |
|---|---|---|
| 1.1 | `figures/scripts/fig_P2_1_1_taxonomy.py` | Four classes of RF payload, what each measures, and small-satellite examples treated in this book. The first t… |
| 1.2 | `figures/scripts/fig_P2_1_2_accommodation.py` | EOSAT-1/AIS accommodation, to scale, from `geometry.yaml` with the two VHF monopoles of extension E2. The star… |
| 1.3 | `figures/scripts/fig_P2_1_3_n2.py` | N² interface diagram of the hosted AIS payload. Each element's outputs run along its row and its inputs down i… |
| 2.1 | `figures/scripts/fig_P2_2_1_cascade.py` | Noise temperature of the EOSAT-1/AIS front end referred to the antenna terminal, by contribution. With the SAW… |
| 2.2 | `figures/scripts/fig_P2_2_2_footprint.py` | Footprint geometry of EOSAT-1 at 513 km: slant range, elevation at the emitter and nadir angle at the satellit… |
| 2.3 | `figures/scripts/fig_P2_2_3_ais_budget.py` | Received AIS power at EOSAT-1 from nadir to the horizon for Class A (12.5 W) and Class B (2 W) ships, with the… |
| 2.4 | `figures/scripts/fig_P2_2_4_doppler.py` | Doppler shift (left) and Doppler rate (right) at 161.975 MHz through EOSAT-1 passes of different maximum eleva… |
| 3.1 | `figures/scripts/fig_P2_3_1_gain_aperture.py` | Aperture-limited gain at 60 % efficiency versus aperture area for the frequencies of this book, with EOSAT-1's… |
| 3.2 | `figures/scripts/fig_P2_3_2_isoflux.py` | (a) Gain an antenna would need, relative to nadir, to equalise received power across the footprint, compared w… |
| 3.3 | `figures/scripts/fig_P2_3_3_monopole_patterns.py` | Gain of the EOSAT-1/AIS monopoles towards points of the 513 km footprint. Radius is ground range from the sub-… |
| 3.4 | `figures/scripts/fig_P2_3_4_fov.py` | Angle from each star-tracker boresight to points along the zenith monopole, for the E2 vertical layout and for… |
| 4.1 | `figures/scripts/fig_P2_4_1_architectures.py` | Three receiver architectures for a VHF payload. The superheterodyne converts to a fixed intermediate frequency… |
| 4.2 | `figures/scripts/fig_P2_4_2_sfdr.py` | Spurious-free dynamic range of the EOSAT-1/AIS LNA at 162 MHz, with the input levels of the strongest (Class A… |
| 4.3 | `figures/scripts/fig_P2_4_3_spurs.py` | Spur chart of EOSAT-1's transmitters: harmonics (teal) and mixing products (purple) of the 437.5 MHz beacon an… |
| 5.1 | `figures/scripts/fig_P2_5_1_bandpass.py` | Bandpass sampling of the 156–163 MHz band at 42.66 MS/s. Top: the band at the antenna sits in the eighth Nyqui… |
| 5.2 | `figures/scripts/fig_P2_5_2_ddc.py` | Digital down-converter and channeliser of EOSAT-1/AIS for one antenna. Rates are those of the design in Worked… |
| 5.3 | `figures/scripts/fig_P2_5_3_cic.py` | Response of the fourth-order CIC decimator (R = 10) at 1.92 MS/s. The blue band is the 25 kHz channel; orange … |
| 5.4 | `figures/scripts/fig_P2_5_4_data_ladder.py` | Daily volume of four AIS data products at 10⁶ messages per day, against the payload capacity of LOW on every c… |
| 6.1 | `figures/scripts/fig_P2_6_1_gmsk.py` | Simulated AIS burst, GMSK with BT = 0.4 at 9600 bit/s. Left: spectrum without Doppler and with the largest EOS… |
| 6.2 | `figures/scripts/fig_P2_6_2_slots.py` | Top: the 256-bit AIS slot carrying a 168-bit position report. Bottom: arrival times at EOSAT-1 of three transm… |
| 6.3 | `figures/scripts/fig_P2_6_3_detection.py` | Probability of detecting a ship in one pass, against the number of ships in view, at 513 km and at 950 km, wit… |
| 6.4 | `figures/scripts/fig_P2_6_4_arctic.py` | EOSAT-1 ground track for 24 h north of 40° N (polar azimuthal projection), the visibility circle of the Beaufo… |
| 7.1 | `figures/scripts/fig_P2_7_1_ppm.py` | The 1090ES DF17 frame. Top: preamble and the first 16 data bits of the example frame 8D4840D6202CC371C32CE0576… |
| 7.2 | `figures/scripts/fig_P2_7_2_garbling.py` | Probability that one squitter is ungarbled, and that at least one position report is received in 1, 4 or 8 s, … |
| 7.3 | `figures/scripts/fig_P2_7_3_adsb_cn.py` | C/N in 2.6 MHz against slant range for the M.2413 case (11 dBi) and the EOSAT-1 what-if (3 dBi), with M.2413's… |
| 8.1 | `figures/scripts/fig_P2_8_1_roc.py` | ROC of the energy detector in a 25 kHz band, for one AIS slot (solid) and a 100 ms dwell (dashed) at in-band S… |
| 8.2 | `figures/scripts/fig_P2_8_2_tdoa_fdoa.py` | TDOA hyperbolae (solid, microseconds) and FDOA isodops at 161.975 MHz (dashed, hertz) on the ground for EOSAT-… |
| 8.3 | `figures/scripts/fig_P2_8_3_crlb.py` | Single-pass Doppler positioning of a fixed VHF emitter from EOSAT-1: 300 Monte Carlo solutions and the CRLB 1σ… |
| 9.1 | `figures/scripts/fig_P2_9_1_calibration.py` | Two-point calibration of the 183 GHz what-if channel. Left: the linear transfer function through the cold-sky … |
| 9.2 | `figures/scripts/fig_P2_9_2_passive_bands.py` | Passive-sensing bands of ITU-R RS.2017 Table 2 (bars) and the absorption lines that determine their use (dashe… |
| 9.3 | `figures/scripts/fig_P2_9_3_nedt.py` | NEΔT versus integration time for bandwidths of 0.5 to 4 GHz at $T_{sys}$ = 1500 K (solid), and for 2 GHz with … |
| 10.1 | `figures/scripts/fig_P2_10_1_ro_geometry.py` | Radio-occultation geometry (not to scale; the atmosphere and the bending are exaggerated). The ray from a sett… |
| 10.2 | `figures/scripts/fig_P2_10_2_occ_tracks.py` | Tangent-point locations of one day of EOSAT-1 occultations: 336 aft settings and 336 fore risings within ±45° … |
| 10.3 | `figures/scripts/fig_P2_10_3_bending.py` | Left: bending angle versus tangent height for the exponential reference atmosphere ($N_0$ = 315, $H$ = 7 km). … |
| 11.1 | `figures/scripts/fig_P2_11_1_specular_tracks.py` | Specular-point tracks with incidence below 45° (coloured by incidence) under EOSAT-1 for one orbit from the TL… |
| 11.2 | `figures/scripts/fig_P2_11_2_specular_geometry.py` | Left: bistatic geometry of a GNSS reflection (schematic). Right: iso-delay circles (solid, labelled in C/A chi… |
| 11.3 | `figures/scripts/fig_P2_11_3_ddm.py` | Simulated delay-Doppler map of an ocean reflection seen by EOSAT-1 at 513 km (nadir geometry, $mss$ = 0.02, 6 … |
| 12.1 | `figures/scripts/fig_P2_12_1_sar_geometry.py` | SAR geometry. Left, cross-track: look angle $\theta_l$ at the satellite, incidence angle $\theta_i$ at the gro… |
| 12.2 | `figures/scripts/fig_P2_12_2_point_target.py` | Point-target response of the what-if SAR. Left: range compression of a 100 MHz, 27.2 µs chirp (−3 dB width 1.3… |
| 12.3 | `figures/scripts/fig_P2_12_3_timing.py` | Timing diagram of the ICEYE-class what-if SAR at 513 km: incidence angles whose echoes arrive during transmiss… |
| 13.1 | `figures/scripts/fig_P2_13_1_needs_vs_bus.py` | Ratio of what an ICEYE-class SAR needs to what the EOSAT-1 bus provides, for six budgets (log scale). Only the… |
| 13.2 | `figures/scripts/fig_P2_13_2_energy.py` | A 60 s ICEYE-class take on the EOSAT-1 battery. Left: bus voltage through the battery's 0.05 Ω internal resist… |
| 14.1 | `figures/scripts/fig_P2_14_1_verification_flow.py` | Verification flow for an RF payload: interface and performance requirements (Table 1.5) are allocated methods,… |
| 14.2 | `figures/scripts/fig_P2_14_2_yfactor.py` | Y-factor measurement of the EOSAT-1/AIS front end with the pre-LNA low-pass filter of P2-DR-04. The noise sour… |
| 14.3 | `figures/scripts/fig_P2_14_3_per.py` | Simulated packet-error rate of EOSAT-1/AIS against C/N in the 25 kHz channel, 1500 packets per point. The real… |
| 15.1 | `figures/scripts/fig_P2_15_1_modes.py` | EOSAT-1/AIS payload modes and transitions. OFF is the `rf_payload` line switched off; every other mode has the… |
| 15.2 | `figures/scripts/fig_P2_15_2_day_plan.py` | One day of EOSAT-1/AIS operations. Top: receive periods (sub-satellite point north of 45° N), contact above 5°… |

**Deviations from the plan.**

- Scripts are named `chNN_<topic>.py` (Appendix C, Table C.1), not `NN_<topic>.py`; the planned `02_doppler_pass.py` became `ch02_doppler.py` with its own SGP4 propagation (the scripts do not import simulator code, which is GPL).
- The planned tools `tools/rfpayload/` and `tools/geoloc/` were not built; the chapter scripts are the reference implementation and Appendix C lists the validation cases the payload module of T14 `sclink` (owned by S8) must pass. Chapter 14 uses the existing T5 `tools/testlevels`.
- Appendix F (findings register) was added; Chapters 5 and 6 drafted findings under provisional numbers 51, 61 and 62, now P2-DR-06, -07 and -08.
- Chapter 5 refined the downlink capacity of NUMBERS H5 (finding P2-DR-06): 196.4 MB/day at HIGH for payload data instead of the 370.8 MB/day upper bound. Chapters 7, 11, 13 and 15 use the refined value; Chapter 1 quotes H5 and points to the refinement.
- Chapter 9's what-if is a 183 GHz humidity sounder; Chapters 10–13 are what-ifs on the EOSAT-1 bus and raise no findings against the baseline.
- Three figures drawn by the chapter authors but not placed in the text (RO geometry, SAR geometry, verification flow) were inserted at review as Figures 10.1, 12.1 and 14.1.

## 1. Purpose and audience

*RF Payloads* teaches a reader to design, analyse, build, test and hand to operations the
radio-frequency payloads that small satellites fly: receivers that listen to signals other
people transmit (AIS, ADS-B, spectrum monitoring and geolocation, GNSS radio occultation and
reflectometry), passive instruments that measure thermal emission (microwave radiometers), and
active radar (synthetic aperture radar). It treats the electronics and antennas these payloads
share, and the calibration and test that turn a receiver into an instrument.

Readers are final-year undergraduates, graduate students and early-career engineers who know
basic spacecraft design (D1, *Concurrent Spacecraft Design*) and link budgets at the level of
D1 Chapter 11. The book does not re-teach the TT&C link (S8, *Spacecraft Communications*) or
the demodulation chain in depth (O2, *Signals from Orbit*); it uses them and points to them.
Each chapter derives the equations a payload engineer uses, works at least one numerical
example on EOSAT-1, shows how the result is verified, and ends with problems.

The flight example is EOSAT-1, the 6U optical CubeSat of the series. Because EOSAT-1 carries no
RF payload, the book defines one design-study variant, **EOSAT-1/AIS**: the same bus, orbit,
TT&C, power system and operations, hosting a software-defined AIS receiver with two deployable
VHF monopoles (EOSAT1_EXTENSIONS.md E1–E7). AIS is chosen because it is the most-flown small-sat
RF payload with open signal standards (ITU-M1371) and open satellite-detection studies
(ITU-M2084, ITU-M2169), it fits a 6U in mass, power and volume, and its demands (wide-angle
antenna, message collisions, Doppler, data volume) exercise every chapter's method. Other payload
classes are worked as what-if studies on the same bus (ADS-B, radiometer, RO, SAR feasibility),
never as changes to the EOSAT-1 baseline.

Target: 15 chapters plus 5 appendices, about 95 000 words. (As written: 15 chapters plus 6 appendices A–F; see section 0.)

## 2. Book structure at a glance

| Part | Chapters | Content |
|---|---|---|
| I Foundations | 1–5 | Payload classes and the payload–bus contract; receiver noise and sensitivity; payload antennas; RF front ends; ADCs, SDR and on-board processing |
| II Signals of opportunity | 6–8 | AIS; ADS-B; spectrum monitoring and RF geolocation |
| III Remote sensing with radio | 9–13 | Microwave radiometry; GNSS radio occultation; GNSS reflectometry; SAR fundamentals; small-satellite SAR |
| IV From bench to orbit | 14–15 | Calibration, test and verification; operating RF payloads and handing over |
| Appendices | A–F | Noise and decibel reference; signal-format reference; tool guide and validation cases; SDR/GNU Radio labs; glossary; register of design-review findings (F, added in drafting) |

Running worked example: the EOSAT-1/AIS variant threads Chapters 1–7 and 14–15, so a reader who
follows only those chapters designs, budgets, verifies and operates one complete payload.

## 3. Chapters

Conventions used below. *Inputs* name a config path (relative to `sim/configs/eosat1/`) and its
value, an O1 number-log row, or an extension number (E#). *Figures* are drawn by
`figures/scripts/fig_P2_<ch>_<n>_<slug>.py` into `figures/out/`. *Scripts* are in `analysis/`.
Every computed value goes to NUMBERS.md before it enters the text.

---

### Chapter 1 — RF payloads on small satellites

**Learning outcomes.** The reader will be able to:
1. Classify an RF payload as passive receiver, passive radiometer, bistatic or monostatic radar, and name the observable each class measures.
2. List the bus resources an RF payload draws on (mass, power, volume, antenna real estate, pointing, data storage, downlink, EMC environment, frequency licence) and quantify each for EOSAT-1.
3. Write a payload–bus interface requirement set for a hosted RF payload and allocate verification methods to it.
4. Explain how ITU allocations, national licensing and remote-sensing law constrain the choice of payload.

**Sections.**
- 1.1 What makes a payload "RF"
  - 1.1.1 Receivers of opportunity, passive sensors and radars
  - 1.1.2 Observable, signal, noise: the common chain
- 1.2 The small-satellite RF payload family
  - 1.2.1 Flown examples by class (NTS, AISSat, NorSat, GOMX-1, PROBA-V ADS-B, TROPICS, TEMPEST-D, CYGNSS, COSMIC, ICEYE)
  - 1.2.2 What scales down and what does not (aperture, power, thermal noise)
- 1.3 The payload–bus contract
  - 1.3.1 Resources: mass, power, volume, accommodation
  - 1.3.2 Antenna real estate on a 6U
  - 1.3.3 Data: storage, downlink and latency
  - 1.3.4 Self-compatibility: the bus as an interferer
- 1.4 Spectrum and law
  - 1.4.1 ITU allocations for receive-only and passive services
  - 1.4.2 Licensing a payload that transmits (SAR) versus one that only listens
  - 1.4.3 Remote-sensing licences (Canada's RSSSA as an example)
- 1.5 EOSAT-1 and the EOSAT-1/AIS variant
  - 1.5.1 The bus as flown
  - 1.5.2 The variant: what is added and what is not changed
  - 1.5.3 Interface requirements and their verification

**EOSAT-1 worked examples.**
- WE1.1 Resource envelope for a hosted RF payload. Inputs: `subsystems/eps.yaml` payload_power_w 5.5 W, payload_standby_power_w 2.4 W; O1 number log "nominal — worst-beta" gen 45.1 / load 22.9 / margin 22.2 W; `subsystems/payload.yaml` total_storage_mb 20000, num_memory_segments 8; `geometry.yaml` bus.size_m [0.100, 0.226, 0.366] and antennas list; E1 (3.5 W), E4 (segment 7). Method: tabulate available vs requested; power margin after the AIS payload. Result (NUMBERS H6): margin 18.7 W, ratio 1.71. Check: same increment as the O1 "nominal_imaging" profile (26.5 − 22.9 = 3.6 W, ratio 1.70).
- WE1.2 Interface requirement set for EOSAT-1/AIS (power, data, antenna deployment, EMC, thermal, mode commanding) with a verification matrix (TADI). Inputs: E1–E7; `simulation.yaml` eps.load_shed.order.

**Figures.**
- Fig 1.1 Taxonomy of RF payloads (class, observable, flown small-sat examples). `fig_P2_1_1_taxonomy.py`, schematic, data from SOURCES rows.
- Fig 1.2 EOSAT-1/AIS accommodation sketch: bus, wings, S-band patches, UHF dipole, VHF monopoles, star-tracker and imager fields of view. `fig_P2_1_2_accommodation.py`, data `geometry.yaml` + E2.
- Fig 1.3 Payload–bus N² interface diagram. `fig_P2_1_3_n2.py`, schematic.

**Scripts.** `analysis/00_baseline_check.py` (H6); `analysis/01_resource_envelope.py`.

**Problems (ideas).** (1) Repeat WE1.1 for the max-eclipse profile. (2) Write five verifiable interface requirements for a 1090 MHz ADS-B receiver hosted on EOSAT-1. (3) Which EOSAT-1 face could carry a 2 × 2 L-band patch array, and what does it displace? (4) Classify ten flown payloads by class and observable. (5) Decide whether a receive-only AIS payload needs a frequency assignment; argue from the Radio Regulations. (6) Does a small SAR on EOSAT-1 fall under a remote-sensing licence in Canada? Argue from the RSSSA definitions.

**Sources.** NASA-SOA2026, ITU-RR2024, RSSSA, PRANAJAYA2009, NARHEIM2011, ERIKSEN2019, ALMINDE2014, DELOVSKI2014, BLACKWELL2018, REISING2019, RUF2016, ANTHES2008, EOP-ICEYE, ECSS-E-10-03.

**Estimated words.** 6 000.

---

### Chapter 2 — Signals, noise and receiver sensitivity

**Learning outcomes.**
1. Compute antenna noise temperature for a spacecraft antenna that sees Earth, sky or both, and the system noise temperature of a cascade with the Friis formula.
2. Derive receiver sensitivity from noise bandwidth, required C/N and implementation loss, and convert between dBm, C/N₀, Eb/N₀ and C/N.
3. Build an uplink-direction (ground emitter to satellite) link budget, the inverse of the TT&C downlink of D1 and S8.
4. Compute Doppler shift and Doppler rate for a LEO receiver and state their effect on channelisation and acquisition.
5. Quantify dynamic range and the near–far problem across a satellite footprint.

**Sections.**
- 2.1 Thermal noise and noise temperature
  - 2.1.1 kTB and its decibel form
  - 2.1.2 Antenna temperature: Earth at about 290 K, cold sky and the limb
  - 2.1.3 Man-made noise at VHF and UHF
- 2.2 Cascaded receivers
  - 2.2.1 Noise figure and noise temperature
  - 2.2.2 The Friis cascade and why the LNA comes first
  - 2.2.3 Losses before the LNA
- 2.3 Sensitivity
  - 2.3.1 From required C/N to minimum detectable power
  - 2.3.2 Implementation loss and collision loss
- 2.4 The emitter-to-satellite link budget
  - 2.4.1 Footprint geometry: slant range, nadir angle, Earth central angle
  - 2.4.2 Path loss from nadir to horizon
  - 2.4.3 Polarisation mismatch with linear antennas
- 2.5 Doppler and Doppler rate
- 2.6 Dynamic range and the near–far problem

**EOSAT-1 worked examples.**
- WE2.2 Footprint of EOSAT-1. Inputs: `orbit.yaml` altitude_km 513.0, earth_radius_km 6371.0. Method: Earth central angle λ = arccos(Rₑ/(Rₑ+h)), cap area 2πRₑ²(1 − cos λ). Result (H2): λ 22.26°, ground radius 2475 km, 1.90 × 10⁷ km², 3.73 % of Earth. Check: numerical integration of the cap.
- WE2.3 AIS ship-to-satellite budget at nadir and horizon. Inputs: `orbit.yaml` altitude_km; E1 (161.975 MHz), E2 (0 dBi), E3 (NF 0.75 dB, 25 kHz); ship assumptions (12.5 W, 3 dB feeder, 0 dBi, 3 dB polarisation). Method: dB budget plus kTB noise. Result (H1): −95.9 dBm / −110.0 dBm, C/N 33.4 / 19.3 dB, T_sys 345 K. Checks: FSPL by Friis in linear units (0.00 dB difference); nadir–horizon difference equals 20 log of the range ratio (14.12 dB); the same model on the 950 km geometry of ITU-M2084 gives −111.2 dBm against the published −111.7 dBm.
- WE2.4 Doppler at AIS and ADS-B frequencies. Inputs: `orbit.yaml` tle_line2 mean motion 15.24 rev/day, altitude_km. Method: v·Rₑ/(Rₑ+h) at the horizon. Result (H3): ±3.81 kHz at 161.975 MHz (30 % of the 25 kHz channel), ±25.6 kHz at 1090 MHz. Check: finite-difference range rate of a simulated overhead pass (agreement 4 × 10⁻¹¹).
- WE2.1 Cascade of the EOSAT-1/AIS front end (antenna, 0.3 dB cable [ASSUMPTION], SAW filter 2 dB [ASSUMPTION], LNA NF 0.75 dB / 18 dB gain at 1 GHz from MC-PSA4, AD9361 NF 2 dB from AD9361). Method: Friis cascade, filter-before-LNA versus LNA-before-filter. Check: limiting case with an ideal filter.

**Figures.**
- Fig 2.2 Footprint geometry: slant range, nadir angle and elevation versus Earth central angle at 513 km. `fig_P2_2_2_footprint.py`, data `orbit.yaml`.
- Fig 2.3 Received AIS power and path loss from nadir to horizon. `fig_P2_2_3_ais_budget.py`, data H1 inputs.
- Fig 2.1 Noise temperature build-up through the cascade (bar chart). `fig_P2_2_1_cascade.py`.
- Fig 2.4 Doppler and Doppler rate through an overhead pass at 162 MHz and 1090 MHz. `fig_P2_2_4_doppler.py`.

**Scripts.** `00_baseline_check.py` (H1–H3); `02_cascade.py`; `02_doppler_pass.py` (uses `smo_common.orbit.propagator` for a real EOSAT-1 pass over a chosen sea area).

**Problems.** (1) Repeat WE2.3 for a Class B transponder (2 W). (2) How much does putting the SAW filter after the LNA improve T_sys, and what does it cost in blocking? (3) Compute the dynamic range a receiver needs to hear a ship at nadir and one at the horizon at once. (4) Doppler rate at closest approach for a 30° maximum-elevation pass. (5) Antenna temperature of a zenith-pointing UHF antenna versus a nadir-pointing one. (6) Convert a published sensitivity of −112 dBm in 25 kHz to C/N₀ and to an equivalent T_sys. (7) Show that the nadir–horizon spread is independent of frequency.

**Sources.** ITU-M2084, ITU-M2169, MC-PSA4, AD9361, STAELIN2003 (further reading, NC licence), ECSS-E-50-05, ECSS-E-50-02, D1 Ch. 11 (internal).

**Estimated words.** 7 500.

---

### Chapter 3 — Antennas for RF payloads

**Learning outcomes.**
1. Compute gain, beamwidth, effective area and pattern of monopoles, dipoles, patches, helices, arrays, horns and reflectors at payload frequencies from 150 MHz to 40 GHz.
2. Choose an antenna pattern that equalises received power across a footprint (shaped or isoflux coverage) and quantify the benefit.
3. Assess accommodation on a 6U: deployment, field-of-view conflicts, coupling to bus antennas and solar arrays.
4. Specify antenna verification (pattern measurement, return loss, deployment test) to ECSS terms.

**Sections.**
- 3.1 Antenna parameters a payload engineer uses
  - 3.1.1 Gain, directivity, efficiency, effective area
  - 3.1.2 Polarisation and axial ratio
  - 3.1.3 Bandwidth and return loss
- 3.2 Wire antennas at VHF/UHF/L-band
  - 3.2.1 Monopoles and dipoles on small bodies
  - 3.2.2 Helices and the GOMX-1 deployable helix
  - 3.2.3 Diversity: two antennas instead of one (NorSat-1)
- 3.3 Patches and arrays (L- to X-band)
- 3.4 Horns and reflectors for radiometers
- 3.5 SAR antennas: deployable panels and phased arrays
- 3.6 Shaping coverage for a footprint
- 3.7 Accommodation on EOSAT-1
  - 3.7.1 Where the faces are already spoken for
  - 3.7.2 Deployment and stowage
  - 3.7.3 Field-of-view and coupling checks

**EOSAT-1 worked examples.**
- WE3.1 Sizing the AIS monopoles. Inputs: E1 161.975 MHz; λ/4 = 0.463 m; `geometry.yaml` UHF dipole length_m 0.17 (437.5 MHz from `subsystems/ttc.yaml` beacon.dl_freq_mhz) as the comparison. Method: wavelength scaling; pattern of a monopole along +X and one along +Z (E2). Check: λ/4 at 437.5 MHz reproduces the 0.17 m dipole element.
- WE3.3 Field-of-view clearance of the zenith-deployed monopole from the star trackers. Inputs: `geometry.yaml` star_trackers st1/st2 positions, boresights, fov_deg 12.0; E2 root position. Method: vector geometry. Check: minimum angle from each boresight versus half-FOV 6°.
- WE3.2 Isoflux gain needed to equalise AIS received power nadir-to-horizon: 14.1 dB (from H1). Method: required gain versus nadir angle; compare with a monopole along +Z (null at nadir, maximum toward the limb).

**Figures.**
- Fig 3.1 Patterns of a short monopole along +X and along +Z in the EOSAT-1 body frame, projected on the footprint. `fig_P2_3_3_monopole_patterns.py`, analytic dipole pattern.
- Fig 3.2 Isoflux requirement versus monopole patterns. `fig_P2_3_2_isoflux.py`, data H1.
- Fig 3.3 Antenna gain versus aperture and frequency for payload classes (with flown examples marked). `fig_P2_3_1_gain_aperture.py`.
- Fig 3.4 EOSAT-1 FOV clearance plot (star trackers, imager, monopoles). `fig_P2_3_4_fov.py`, data `geometry.yaml` + E2.

**Scripts.** `03_antenna_patterns.py`; `03_fov_clearance.py`.

**Problems.** (1) Gain of a 2 × 2 patch array at 1575 MHz on the 100 × 226 mm nadir face. (2) Axial-ratio loss between a linear monopole and a circular ship antenna. (3) Helix length for 10 dBi at 1090 MHz. (4) Effective area of the TROPICS reflector from its beamwidth. (5) Coupling path between the UHF beacon dipole and a VHF monopole; what filtering does the AIS receiver need while the beacon keys? (6) Choose an antenna for a GNSS-RO payload and justify its pointing.

**Sources.** NASA-SOA2026, ALMINDE2014, ERIKSEN2019, BLACKWELL2018, EOP-ICEYE, MOREIRA2013, ECSS-E-50-05, D1 Ch. 11.

**Estimated words.** 7 000.

---

### Chapter 4 — RF front ends: LNAs, filters, mixers and oscillators

**Learning outcomes.**
1. Specify an LNA by noise figure, gain, linearity (IP3, P1dB) and power, and select one from public datasheets.
2. Design a preselect filter against known strong out-of-band signals (the spacecraft's own S-band and UHF transmitters).
3. Compute image rejection, LO phase-noise reciprocal mixing and intermodulation products for a superheterodyne or zero-IF receiver.
4. Compute spurious-free dynamic range and blocking margin for a receiver in a crowded band.
5. State the environmental derating of COTS RF parts (temperature, radiation, outgassing) and the ECSS rules that govern them.

**Sections.**
- 4.1 Receiver architectures: superheterodyne, zero-IF, direct sampling
- 4.2 Low-noise amplifiers
  - 4.2.1 Noise figure, gain and stability
  - 4.2.2 Linearity: P1dB, IP3, spurious-free dynamic range
- 4.3 Filters: SAW, cavity, LC, and where to put them
- 4.4 Mixers and image rejection
- 4.5 Oscillators: stability, phase noise and reciprocal mixing
- 4.6 Self-interference on a small spacecraft
  - 4.6.1 Harmonics and intermodulation of on-board transmitters
  - 4.6.2 Switching regulators and digital clocks
- 4.7 Parts for orbit: COTS, derating, radiation

**EOSAT-1 worked examples.**
- WE4.2 Blocking analysis for the AIS receiver while the UHF beacon (437.5 MHz, 1.0 W, `subsystems/ttc.yaml` beacon.rf_power_w) and S-band PA (2.0 W at 2200 MHz, pa_nominal_power_w) transmit. Inputs: E2 antenna separation [ASSUMPTION: 20 dB isolation at 437.5 MHz]; MC-PSA4 OIP3 33.5 dBm. Method: input level at LNA, compression and IM3 check. Check: hand IM3 estimate versus two-tone simulation in `smo_rfsim` sample domain.
- WE4.1 Harmonic search: does any harmonic or IM product of 437.5 MHz and 2200 MHz land in 161.975–162.025 MHz or 1087.7–1092.3 MHz? Method: enumerate |m·f₁ ± n·f₂| up to order 7.

**Figures.** Fig 4.1 Architectures compared (block diagrams); Fig 4.2 SFDR diagram for the AIS front end (`fig_P2_4_2_sfdr.py`); Fig 4.3 Spur chart of on-board transmitters versus payload bands (`fig_P2_4_3_spurs.py`, data `ttc.yaml` + E1).

**Scripts.** `04_blocking.py`; `04_spur_search.py`.

**Problems.** (1) Reciprocal-mixing limit for a −100 dBc/Hz LO at 25 kHz offset. (2) Image frequency of a 10.7 MHz IF AIS receiver and filter rejection needed. (3) Select between two LNAs on NF and IP3 for an ADS-B receiver. (4) Effect of a 0.3 dB cable before the LNA at 160 MHz and at 1.6 GHz. (5) Which ECSS standard governs use of a COTS LNA, and what does it require before flight? (6) Order of the lowest IM product of the EOSAT-1 transmitters that falls within 2 MHz of 1090 MHz.

**Sources.** MC-PSA4, AD9361, KESTER-MT003, ECSS-Q-60-13, ECSS-Q-60-15, ECSS-E-20-07, MIL-STD-461.

**Estimated words.** 6 500.

---

### Chapter 5 — ADCs, software-defined radio and on-board processing

**Learning outcomes.**
1. Size an ADC for a payload by sample rate, ENOB, SFDR and full-scale level, using SNR = 6.02N + 1.76 dB and processing gain.
2. Design a digital down-converter and channeliser for a multichannel payload.
3. Budget FPGA/SoC resources, power and thermal dissipation for on-board demodulation versus raw IQ capture.
4. Decide what to process on board and what to downlink, from data volume and downlink capacity.
5. Plan radiation mitigation (scrubbing, watchdogs, TMR) for COTS SDR hardware.

**Sections.**
- 5.1 Sampling: Nyquist, bandpass sampling and aliasing
- 5.2 Quantisation: ENOB, SINAD, SFDR, dither and processing gain
- 5.3 RF transceiver ICs (AD9361 class) and direct-RF sampling
- 5.4 Digital front end: DDC, decimation, channelisation, AGC
- 5.5 On-board processing platforms: FPGA, SoC, GPU-class
- 5.6 Process on board or downlink IQ?
  - 5.6.1 Data volume per mode
  - 5.6.2 Matching to the EOSAT-1 downlink ladder
- 5.7 Reconfigurability and software updates in orbit
- 5.8 Radiation effects and mitigations for COTS SDRs

**EOSAT-1 worked examples.**
- WE5.1 Decoded AIS versus raw IQ. Inputs: `subsystems/ttc.yaml` tm_rate_tiers LOW 16000 / HIGH 128000 bit/s; O1 number log 51.5 passes/day, 7.5 min mean; `subsystems/payload.yaml` total_storage_mb 20000; E5 (48 B per decoded message; IQ snapshots 384 kB/s); 10⁶ messages/day [ASSUMPTION]. Result (H5): daily capacity 46.4 MB at LOW, 371 MB at HIGH; decoded AIS 48 MB/day (104 % of LOW, 13 % of HIGH); raw IQ 2177 MB per orbit fills the store in 9.2 orbits. Check: per-pass × passes; 51.5 × 450 s = 23 175 s/day equals the O1 contact duty of 26.8 % (23 155 s).
- WE5.2 ADC sizing for the AIS channels: required dynamic range from WE2.3 plus collision headroom; AD9361 12-bit with decimation processing gain.
- WE5.3 Power budget of the SDR (bottom-up of E1: RFIC, FPGA, 2 LNAs at 5 V × 56 mA).

**Figures.** Fig 5.1 Spectrum of a bandpass-sampled AIS channel pair; Fig 5.2 Data-volume ladder (decoded, demodulated soft bits, IQ) against LOW/HIGH daily capacity (`fig_P2_5_2_data_ladder.py`, data H5); Fig 5.3 DDC/channeliser block diagram.

**Scripts.** `00_baseline_check.py` (H5); `05_adc_sizing.py`; `05_sdr_power.py`.

**Problems.** (1) Minimum sample rate to capture both AIS channels with Doppler margin. (2) Processing gain of decimating from 61.44 MS/s to 48 kS/s. (3) How many orbits of decoded AIS fit one memory segment (2500 MB)? (4) Duty cycle of raw-IQ snapshots that fits within 20 % of the HIGH capacity. (5) SEU rate effect on a configuration memory and the scrub interval. (6) Compare a 16-bit 10 MS/s ADC and a 12-bit 61 MS/s ADC for a spectrum monitor.

**Sources.** AD9361, KESTER-MT003, GNURADIO, ECSS-Q-60-13, ECSS-Q-60-15, NASA-SOA2026, ECSS-E-50.

**Estimated words.** 7 000.

---

### Chapter 6 — AIS from orbit

**Learning outcomes.**
1. Describe the AIS physical and link layers (GMSK, 9600 bit/s, 2 channels, SOTDMA, message types) from ITU-R M.1371.
2. Model message collisions in a satellite footprint and compute detection probability versus ship count.
3. Design an AIS satellite receiver chain (antenna, front end, demodulator, collision mitigation) and its link budget.
4. Estimate ship-detection performance for EOSAT-1/AIS over a chosen sea area and compare with published missions.
5. Define AIS payload products and their latency.

**Sections.**
- 6.1 AIS in one page: why ships broadcast
- 6.2 The signal
  - 6.2.1 Channels, GMSK and NRZI, HDLC framing
  - 6.2.2 SOTDMA and why it breaks from orbit
  - 6.2.3 Long-range message 27 and channels 75/76
- 6.3 Satellite detection
  - 6.3.1 Ships in view and slots per frame
  - 6.3.2 A collision model and detection probability
  - 6.3.3 Doppler and time-of-arrival differences as discriminants
- 6.4 Receiver design
  - 6.4.1 Front end and antenna diversity
  - 6.4.2 Demodulation, de-collision and on-ground reprocessing
- 6.5 Flown missions: NTS, AISSat-1, NorSat-1/2
- 6.6 EOSAT-1/AIS performance
- 6.7 Products and users

**EOSAT-1 worked examples.**
- WE6.1 Ships in view and messages per frame over the North Atlantic and the Canadian Arctic. Inputs: H2 footprint; ship-density scenarios [ASSUMPTION: uniform densities chosen to reproduce the ship counts of ITU-M2084]; message rate per class from ITU-M1371. Method: slotted collision model; probability that a message arrives without overlap at D/U ≥ 10 dB. Check: reproduce the ITU-M2084 80 %-detection capacity of about 1420 ships (950 km, single pass) with the same model before applying it at 513 km.
- WE6.2 Pass coverage of the Canadian Arctic. Inputs: `orbit.yaml` TLE; `smo_common.orbit.propagator`. Method: revisit statistics of a 70°N target over 48 h. Check: count against the high-latitude station pass rates in the O1 number log.
- WE6.3 End-to-end budget H1 with diversity gain from two orthogonal monopoles (E2). Check: selection-diversity improvement from the NorSat-1 one- versus two-antenna message factors (ERIKSEN2019).

**Figures.** Fig 6.1 AIS frame and slot structure (redrawn from first principles); Fig 6.2 Detection probability versus ships in view at 513 km and 950 km (`fig_P2_6_2_detection.py`); Fig 6.3 EOSAT-1 ground track and footprint over the Arctic for one day (`fig_P2_6_3_arctic.py`, data `orbit.yaml`); Fig 6.4 Simulated GMSK burst with Doppler, spectrum and eye (`fig_P2_6_4_gmsk.py`, via `smo_rfsim.dsp`).

**Scripts.** `06_ais_collision.py`; `06_arctic_revisit.py`; `06_gmsk_burst.py`.

**Problems.** (1) Messages per 12 h from a ship reporting every 10 s, and the fraction needed for one position per 12 h. (2) Detection probability at 513 km for 3000 ships. (3) Benefit of message 27 at the edge of coverage. (4) Lowest altitude at which the North Atlantic falls below the 80 % capacity. (5) Doppler-based de-collision: frequency resolution needed. (6) Latency of a detection with the five-station EOSAT-1 network (median gap 33.3 min). (7) Run AIS-catcher on a recorded file and count decoded messages.

**Sources.** ITU-M1371, ITU-M2084, ITU-M2169, PRANAJAYA2009, NARHEIM2011, ERIKSEN2019, AISCATCHER, GNURADIO.

**Estimated words.** 8 000.

---

### Chapter 7 — ADS-B from orbit

**Learning outcomes.**
1. Describe Mode S extended squitter: 1090 MHz PPM, 112-bit frames, CRC-24, position encoding (CPR).
2. Compute the satellite ADS-B link budget and the usable footprint for a given antenna.
3. Model garbling (overlapping squitters) and its effect on update rate.
4. Compare flown demonstrations (PROBA-V, GOMX-1) and state what a 6U can achieve.

**Sections.**
- 7.1 ADS-B and Mode S in context
- 7.2 The 1090ES signal: PPM, preamble, CRC-24, CPR
- 7.3 The space link: ITU-R M.2413 assumptions
- 7.4 Garbling and update probability
- 7.5 Receiver design and antennas
- 7.6 Flown demonstrations
- 7.7 What-if: ADS-B on EOSAT-1

**EOSAT-1 worked examples.**
- WE7.1 Reproduce ITU-M2413. Inputs: 400 K, 2.6 MHz, 11 dBi, C/N 25.7 dB at 500 km. Method: implied aircraft EIRP 53.45 dBm (H4), then C/N at 1500 km. Result 16.16 dB versus published 16.2 dB.
- WE7.2 What-if 3 dBi nadir patch on EOSAT-1 (not an extension). Inputs: `orbit.yaml` altitude_km; H4. Result: 17.5 dB C/N at nadir; usable slant range 1361 km (C/N ≥ 9 dB), minimum elevation 16.6°, ground radius 1215 km. Check: geometry closure by the law of cosines and by `smo_common` look angles.
- WE7.3 Decode recorded 1090 MHz frames with pyModeS; CRC pass rate versus SNR.

**Figures.** Fig 7.1 1090ES frame and PPM waveform (from first principles); Fig 7.2 C/N versus slant range for 3 and 11 dBi (`fig_P2_7_2_adsb_cn.py`, data H4); Fig 7.3 Usable ADS-B footprint versus AIS footprint on a map (`fig_P2_7_3_footprints.py`).

**Scripts.** `00_baseline_check.py` (H4); `07_garbling.py`; `07_pymodes_lab.py`.

**Problems.** (1) Garbling probability for 500 aircraft at 6.2 squitters/s. (2) Antenna gain needed to cover the full 513 km horizon. (3) Doppler at 1090 MHz versus PPM tolerance. (4) Compare GOMX-1 frame counts with a garbling estimate. (5) Write the ADS-B requirements for an EOSAT-class mission.

**Sources.** ITU-M2413, SUN2021 (NC licence: cite and paraphrase only), PYMODES, ALMINDE2014, DELOVSKI2014.

**Estimated words.** 6 000.

---

### Chapter 8 — Spectrum monitoring and RF geolocation

**Learning outcomes.**
1. Design an energy detector and a spectrum survey (resolution bandwidth, dwell, false-alarm rate) for a small satellite.
2. Derive the AOA, TDOA and FDOA measurement equations and their Cramér–Rao bounds.
3. Compute geolocation error ellipses for single-satellite and cluster geometries.
4. State the regulatory and ethical limits of RF monitoring from space.

**Sections.**
- 8.1 Why monitor spectrum from orbit (interference hunting, regulation, SSA of RF)
- 8.2 Detection: energy detectors, CFAR, the ROC
- 8.3 Spectrum surveys: RBW, dwell and revisit
- 8.4 Geolocation measurements
  - 8.4.1 Angle of arrival with arrays and interferometers
  - 8.4.2 TDOA and the hyperbola
  - 8.4.3 FDOA and the isodop
- 8.5 Error bounds and geometry (CRLB, GDOP)
- 8.6 Single satellite: Doppler-curve positioning
- 8.7 Clusters and formation flying
- 8.8 Law, ethics and data handling

**EOSAT-1 worked examples.**
- WE8.1 Single-satellite Doppler positioning of a fixed VHF emitter from one EOSAT-1 pass. Inputs: `orbit.yaml` TLE; frequency error budget [ASSUMPTION: 10 Hz]. Method: least squares on the Doppler curve. Check: Monte Carlo error versus CRLB.
- WE8.2 Two-satellite TDOA/FDOA what-if (EOSAT-1 plus a trailing twin 100 km behind). Check: reproduce one accuracy case reported by BARNES2017 (sub-km with 50 ns and 100 Hz errors).
- WE8.3 ROC of an energy detector for a 25 kHz signal at the H1 horizon C/N.

**Figures.** Fig 8.1 TDOA hyperbolae and FDOA isodops on the ground for a two-satellite cluster (`fig_P2_8_1_tdoa_fdoa.py`); Fig 8.2 CRLB error ellipses (`fig_P2_8_2_crlb.py`); Fig 8.3 Energy-detector ROC (`fig_P2_8_3_roc.py`).

**Scripts.** `08_doppler_positioning.py`; `08_tdoa_fdoa_crlb.py`; `08_energy_detector.py` (uses tool `geoloc`).

**Problems.** (1) TDOA resolution needed for 1 km along a 100 km baseline. (2) FDOA error from a 1 ppm oscillator at 162 MHz. (3) ROC for 10 s dwell, 25 kHz. (4) Survey revisit of a 100 MHz band with a 56 MHz SDR. (5) What a spectrum monitor may not do with decoded content; argue from the Radio Regulations.

**Sources.** ITU-SMH2011, BARNES2017, ITU-RR2024, GNURADIO, AD9361.

**Estimated words.** 7 000.

---

### Chapter 9 — Microwave radiometry

**Learning outcomes.**
1. Relate brightness temperature to emitted power and derive the radiometer equation for total-power and Dicke radiometers.
2. Compute NEΔT from T_sys, bandwidth and integration time, including gain fluctuations.
3. Design a two-point calibration (cold sky, warm load or noise diode) and budget calibration error.
4. Choose frequency bands from ITU-R RS.515 for a geophysical variable and apply the RS.2017 interference criteria.
5. Size a cross-track scanning radiometer for footprint and swath on a small satellite.

**Sections.**
- 9.1 Thermal emission and brightness temperature (Rayleigh–Jeans)
- 9.2 The radiometer equation
  - 9.2.1 Total power
  - 9.2.2 Gain fluctuations and the Dicke switch
  - 9.2.3 Noise-injection and noise diodes
- 9.3 Calibration: cold space, warm targets, noise diodes
- 9.4 Antennas, beam efficiency and footprints
- 9.5 Bands and what they sense (RS.515)
- 9.6 RFI and its protection criteria (RS.2017)
- 9.7 Small-sat radiometers: TROPICS and TEMPEST-D
- 9.8 What-if: a 183 GHz humidity sounder on the EOSAT-1 bus

**EOSAT-1 worked examples.**
- WE9.1 NEΔT of a 183 GHz channel. Inputs: [ASSUMPTION: T_sys 1500 K, B 2 GHz]; integration time from `orbit.yaml` ground speed and footprint. Method: radiometer equation. Check: compare with TROPICS ΔT_rms of 0.9 K for its G-band channels (BLACKWELL2018).
- WE9.2 Footprint and swath of a 4 cm aperture at 183 GHz at 513 km.
- WE9.3 Two-point calibration error budget with cold space and a noise diode.

**Figures.** Fig 9.1 Atmospheric opacity bands with RS.515 passive allocations marked (drawn from a public absorption model, e.g. a Liebe-type formula coded in `09_absorption.py`); Fig 9.2 NEΔT versus integration time and bandwidth; Fig 9.3 Two-point calibration line and its error.

**Scripts.** `09_radiometer_equation.py`; `09_absorption.py`; `09_calibration_budget.py`.

**Problems.** (1) NEΔT gain from doubling bandwidth versus integration time. (2) Dicke versus total-power for a gain stability of 10⁻³. (3) Beam efficiency needed for 1 K land contamination. (4) RS.2017 threshold for a given band and the RFI it implies. (5) Noise-diode excess noise ratio for a 300 K calibration step.

**Sources.** ITU-RS515, ITU-RS2017, BLACKWELL2018, REISING2019, STAELIN2003 (NC; further reading).

**Estimated words.** 7 000.

---

### Chapter 10 — GNSS radio occultation

**Learning outcomes.**
1. Derive bending angle and refractivity from excess phase (geometric optics, Abel inversion).
2. Compute occultation geometry and number of occultations per day for a receiver in a given orbit.
3. Specify an RO receiver and antenna (gain toward the limb, open-loop tracking, clock).
4. Describe error sources (ionosphere, multipath, superrefraction) and their mitigation.

**Sections.**
- 10.1 The idea: refraction as a thermometer
- 10.2 Geometry and occultation counts
- 10.3 From phase to bending angle to refractivity
- 10.4 The GNSS signal (IS-GPS-200)
- 10.5 Receiver and antenna design
- 10.6 Errors and quality control
- 10.7 Constellations: COSMIC and commercial CubeSats
- 10.8 What-if: RO from EOSAT-1's GPS receiver

**EOSAT-1 worked examples.**
- WE10.1 Occultations per day from EOSAT-1. Inputs: `orbit.yaml` altitude_km, TLE; GPS constellation [ASSUMPTION: 31 satellites, 26 560 km]; aft-looking antenna ±45° azimuth. Method: geometric count by simulation. Check: analytic rate estimate from tangent-point geometry.
- WE10.2 C/N₀ of a setting GPS L1 C/A signal at the limb. Inputs: IS-GPS-200 minimum received power −158.5 dBW (ISGPS200); limb antenna gain [ASSUMPTION]. Check: the published minimum is defined for a 3 dBi linearly polarised antenna at the Earth's surface; correct for range.

**Figures.** Fig 10.1 Occultation geometry; Fig 10.2 Tangent-point tracks for one day (`fig_P2_10_2_occ_tracks.py`); Fig 10.3 Bending-angle profile from a standard atmosphere (forward model).

**Scripts.** `10_occultation_count.py`; `10_abel_forward_inverse.py` (round trip as a check).

**Problems.** (1) Bending angle at 10 km for a standard atmosphere. (2) Occultations/day for 400 km versus 800 km. (3) Clock stability needed for 1 mm excess-phase error over 60 s. (4) Number of satellites for 10 000 profiles/day.

**Sources.** KURSINSKI1997 (open status to confirm), ANTHES2008, ISGPS200, NASA-SOA2026.

**Estimated words.** 6 500.

---

### Chapter 11 — GNSS reflectometry

**Learning outcomes.**
1. Write the bistatic radar equation for a GNSS reflection and compute the specular point.
2. Explain the delay-Doppler map and relate its shape to surface roughness and wind speed.
3. Budget a GNSS-R receiver (nadir antenna gain, coherent and incoherent integration).
4. Compare flown missions (TDS-1, CYGNSS) and assess a 6U implementation.

**Sections.**
- 11.1 Signals of opportunity as a bistatic radar
- 11.2 Specular geometry and glistening zone
- 11.3 The bistatic radar equation and the DDM
- 11.4 Retrieval: wind speed, soil moisture, ice
- 11.5 Receiver and antennas (CYGNSS DDMI)
- 11.6 Missions: TDS-1 and CYGNSS
- 11.7 What-if: GNSS-R on EOSAT-1

**EOSAT-1 worked examples.**
- WE11.1 Specular-point positions and incidence angles for visible GPS satellites from EOSAT-1 over 1 orbit. Inputs: `orbit.yaml`; GPS almanac [ASSUMPTION: nominal 6-plane constellation].
- WE11.2 SNR of a specular reflection with a 6 dBi nadir patch [ASSUMPTION], 1 ms coherent, 1 s incoherent (the CYGNSS integration of RUF2016). Check: scale to CYGNSS antenna gain and altitude (510 km).

**Figures.** Fig 11.1 Specular geometry; Fig 11.2 Simulated DDM shape (`fig_P2_11_3_ddm.py`, analytic Zavorotny–Voronovich-type model coded from first principles); Fig 11.3 Specular tracks under EOSAT-1 for one orbit.

**Scripts.** `11_specular.py`; `11_ddm_model.py`.

**Problems.** (1) Specular point for a 60° incidence. (2) Iso-delay ellipse size at 1 chip. (3) Incoherent gain from 1000 looks. (4) Altitude effect on SNR. (5) Why CYGNSS flies at 35° inclination and what EOSAT-1's SSO gives instead.

**Sources.** RUF2016, ZAVOROTNY2014 (closed; further reading), UNWIN2016 (closed; further reading), ISGPS200.

**Estimated words.** 5 500.

---

### Chapter 12 — Synthetic aperture radar fundamentals

**Learning outcomes.**
1. Derive range resolution from bandwidth and azimuth resolution from synthetic aperture length.
2. Write the SAR radar equation and compute NESZ for given power, antenna and geometry.
3. Select PRF within range and azimuth ambiguity limits and compute swath.
4. Explain imaging modes (stripmap, ScanSAR, spotlight) and interferometry in outline.

**Sections.**
- 12.1 Radar basics: pulses, chirps, matched filtering
- 12.2 Range resolution and pulse compression
- 12.3 Azimuth resolution and the synthetic aperture
- 12.4 The SAR radar equation and NESZ
- 12.5 PRF, ambiguities and the timing diagram
- 12.6 Modes: stripmap, ScanSAR, TOPS, spotlight
- 12.7 Image formation in outline (range-Doppler)
- 12.8 Interferometry and polarimetry in outline

**EOSAT-1 worked examples.**
- WE12.1 Timing diagram for a 513 km X-band SAR. Inputs: `orbit.yaml` altitude_km; v from H3; antenna length [ASSUMPTION: 3.2 m, the ICEYE class from EOP-ICEYE]. Method: PRF window from Doppler bandwidth and swath echo duration. Check: azimuth resolution L/2 = 1.6 m.
- WE12.2 Reproduce Sentinel-1 IW swath order of magnitude from its published parameters (ESA-S1: 693 km, 250 km swath, 5 × 20 m). Check: incidence-angle geometry.

**Figures.** Fig 12.1 SAR geometry; Fig 12.2 Timing (PRF) diagram (`fig_P2_12_3_timing.py`); Fig 12.3 Point-target response from a simulated chirp (`fig_P2_12_2_point_target.py`).

**Scripts.** `12_sar_timing.py`; `12_point_target.py`; `12_nesz.py`.

**Problems.** (1) Bandwidth for 1 m slant-range resolution. (2) PRF limits for a 30 km swath at 30° incidence. (3) NESZ change for halving peak power. (4) Azimuth resolution of spotlight versus stripmap. (5) Data rate of a 100 MHz, 8-bit, 20 % duty SAR.

**Sources.** MOREIRA2013, FLORES2019, ESA-S1, EOP-ICEYE.

**Estimated words.** 7 500.

---

### Chapter 13 — Small-satellite SAR

**Learning outcomes.**
1. Size power, energy storage, antenna and data handling for a microsatellite SAR and identify the bus drivers.
2. Assess SAR feasibility on a given bus quantitatively (energy per image, thermal, data downlink).
3. Identify SAR-specific hazards (multipactor, high-voltage, EMC) and the ECSS standards that address them.
4. Compare flown small SARs from open sources.

**Sections.**
- 13.1 Why SAR moved to small satellites
- 13.2 Power and energy: peak, average, battery
- 13.3 Antennas: deployable panels, reflectors, phased arrays
- 13.4 Data: raw rates, on-board compression, X-band downlink
- 13.5 Thermal and EMC; multipactor
- 13.6 Missions from open sources (ICEYE-class)
- 13.7 Can EOSAT-1 fly SAR? Energy, antenna and data checks

**EOSAT-1 worked examples.**
- WE13.1 Energy per SAR image on the EOSAT-1 bus. Inputs: O1 number log generation 45.1 W orbit-average (EOL worst beta); `subsystems/eps.yaml` battery and bus voltage; SAR [ASSUMPTION: 4 kW RF peak, ICEYE class; 15 % duty within a 60 s take; 30 % PA efficiency]. Method: energy per take versus battery and orbit-average surplus (22.2 W). Check: ratio to imaging-profile energy; limiting case at zero duty.
- WE13.2 SAR raw data versus EOSAT-1 S-band HIGH (128 kbit/s): downlink time of one scene. Check: compare with the 262.1 s optical image dump in the O1 number log.

**Figures.** Fig 13.1 Mass–power map of small SARs against EOSAT-1 resources; Fig 13.2 Energy timeline of a SAR take on EOSAT-1 (`fig_P2_13_2_energy.py`).

**Scripts.** `13_sar_feasibility.py`.

**Problems.** (1) Minimum battery energy for one take. (2) Antenna area for a target NESZ at 500 km. (3) X-band downlink rate needed for 20 scenes/day. (4) Multipactor margin question qualitatively per ECSS-E-ST-20-01C. (5) Remote-sensing licence implications for a Canadian SAR (RSSSA).

**Sources.** EOP-ICEYE, MOREIRA2013, ECSS-E-20-01, ECSS-E-20-07, RSSSA, NASA-SOA2026.

**Estimated words.** 6 000.

---

### Chapter 14 — Calibration, test and verification of RF payloads

**Learning outcomes.**
1. Write a verification plan for an RF payload with TADI methods and the ECSS-E-ST-10-03C test levels.
2. Plan and run receiver calibration (sensitivity, NF by Y-factor, frequency response, linearity) and antenna pattern measurement.
3. Plan EMC/self-compatibility tests against ECSS-E-ST-20-07C and MIL-STD-461 methods.
4. Define end-to-end tests with recorded or synthesised signals (AIS, ADS-B) and their pass criteria.
5. Plan in-orbit calibration and commissioning measurements.

**Sections.**
- 14.1 The verification plan
- 14.2 Receiver characterisation on the bench
  - 14.2.1 Noise figure by Y-factor
  - 14.2.2 Sensitivity and BER/PER curves
  - 14.2.3 Linearity and blocking
- 14.3 Antenna measurements and deployment tests
- 14.4 EMC and self-compatibility
- 14.5 Environmental tests with RF performance (TVAC, vibration)
- 14.6 End-to-end tests with signal simulators
- 14.7 Radiometer and radar calibration specifics
- 14.8 In-orbit calibration and commissioning

**EOSAT-1 worked examples.**
- WE14.1 Verification matrix for EOSAT-1/AIS requirements (from WE1.2). Method: assign TADI and levels per ECSS-E-10-03 and GEVS.
- WE14.2 Y-factor NF measurement of the AIS front end with a 15 dB ENR source: expected Y and its sensitivity to ENR error. Check: cascade result of WE2.1.
- WE14.3 PER-versus-power test with a synthesised AIS signal generated by `smo_rfsim` (GMSK, impairments `doppler_ramp`, `oscillator_drift`, `iq_imbalance`). Check: theoretical GMSK BER curve.

**Figures.** Fig 14.1 Verification flow from requirement to test; Fig 14.2 Y-factor measurement set-up; Fig 14.3 PER-versus-input-power curve from simulation (`fig_P2_14_3_per.py`).

**Scripts.** `14_yfactor.py`; `14_per_curve.py`.

**Problems.** (1) Y-factor for NF 1.5 dB with a 6 dB ENR source. (2) Write an acceptance criterion for antenna deployment. (3) Which EMC tests apply to a receive-only payload? (4) Plan a TVAC RF-performance test profile. (5) Define the in-orbit test that confirms AIS sensitivity.

**Sources.** ECSS-E-10-03, ECSS-E-20-07, MIL-STD-461, GEVS, ECSS-E-50-05, BLACKWELL2018 (noise-diode calibration).

**Estimated words.** 7 500.

---

### Chapter 15 — Operating RF payloads and handing over to operations

**Learning outcomes.**
1. Write payload operations concepts, modes and procedures for an RF payload in the O1 card format.
2. Schedule payload operations against power, storage and downlink budgets using the EOSAT-1 planner model.
3. Define the payload telemetry (health and performance) and the on-board monitoring for it.
4. Plan commissioning, in-orbit calibration and long-term performance trending.
5. Manage licences, data policies and user products during operations.

**Sections.**
- 15.1 Payload operations in the O1 framework
- 15.2 Modes and commanding for EOSAT-1/AIS
- 15.3 Planning: regions of interest, duty cycle, data budget
- 15.4 Telemetry, monitoring and FDIR for the payload
- 15.5 Commissioning and in-orbit calibration
- 15.6 Performance trending and anomaly handling
- 15.7 Data products, latency and users
- 15.8 Licences and data policy in operations

**EOSAT-1 worked examples.**
- WE15.1 A day of EOSAT-1/AIS operations: AIS on over oceans, decoded data dumped on HIGH passes. Inputs: O1 number log contact rows; E1, E4, E5, E7; `subsystems/ttc.yaml` HIGH min_elevation_deg 10.0; 42.5 passes/day ≥ 10°. Method: day-long plan with the planner budget tracker. Check: data volume closure against H5.
- WE15.3 AIS payload commissioning card (draft, O1 format): power-on, antenna deploy, self-test, first decode, sensitivity check. Inputs: E1–E3, E7, `simulation.yaml` load-shed order (E1 proposes the new line's position).
- WE15.2 Payload HK parameter list and limits (E7 proposes IDs 0x0D00–0x0D0F, subject to editor allocation).

**Figures.** Fig 15.1 Day timeline of AIS operations and dumps (`fig_P2_15_2_day_plan.py`); Fig 15.2 Payload mode diagram.

**Scripts.** `15_day_plan.py` (uses `smo_planner` budget tracker or a reimplementation).

**Problems.** (1) Duty cycle that keeps decoded AIS within the LOW rung. (2) Write a contingency card for an AIS receiver latch-up. (3) Trending metric for antenna degradation. (4) Data latency for an Arctic detection. (5) Who may receive the data under a given licence.

**Sources.** ITU-RR2024, RSSSA, NASA-SOA2026, O1 (internal), D1 Ch. 17–18 (internal).

**Estimated words.** 6 000.

---

### Appendices

- **A — Noise, decibels and link-budget reference** (formulae, constants, cascade, conversion tables; 2 500 words).
- **B — Signal-format reference** (AIS message 1/2/3/5/27 field layouts, 1090ES DF17 layout, GPS L1 C/A parameters, all redrawn from the open standards ITU-M1371, ITU-M2413, ISGPS200; 3 000 words).
- **C — The `rfpayload` and `geoloc` tools** (installation, CLI, YAML inputs, validation cases with their open benchmarks; 3 000 words).
- **D — Labs with SDRs and GNU Radio** (AIS reception with an RTL-SDR and AIS-catcher, ADS-B with pyModeS, synthesised signals from `smo_rfsim`, SatNOGS recordings; 3 500 words).
- **E — Glossary and acronyms** (bilingual later; 1 500 words).

## 4. Word budget

| Part | Words |
|---|---|
| Front matter | 2 000 |
| Ch 1–15 | 101 000 |
| Appendices A–E | 13 500 |
| Back matter | 1 500 |
| **Total** | **≈ 118 000** (trim target 95 000–110 000 at first edit) |

## 5. Analysis scripts (all under `analysis/`)

`00_baseline_check.py` (exists, H1–H6); `01_resource_envelope.py`; `02_cascade.py`; `02_doppler_pass.py`; `03_antenna_patterns.py`; `03_fov_clearance.py`; `04_blocking.py`; `04_spur_search.py`; `05_adc_sizing.py`; `05_sdr_power.py`; `06_ais_collision.py`; `06_arctic_revisit.py`; `06_gmsk_burst.py`; `07_garbling.py`; `07_pymodes_lab.py`; `08_doppler_positioning.py`; `08_tdoa_fdoa_crlb.py`; `08_energy_detector.py`; `09_radiometer_equation.py`; `09_absorption.py`; `09_calibration_budget.py`; `10_occultation_count.py`; `10_abel_forward_inverse.py`; `11_specular.py`; `11_ddm_model.py`; `12_sar_timing.py`; `12_point_target.py`; `12_nesz.py`; `13_sar_feasibility.py`; `14_yfactor.py`; `14_per_curve.py`; `15_day_plan.py`. Each writes its results to stdout and a JSON file read by NUMBERS.md updates.

## 6. Interfaces with other volumes

| Volume | P2 takes | P2 gives |
|---|---|---|
| D1 *Concurrent Spacecraft Design* | Link-budget algebra (Ch. 11), budgets and margins (Ch. 8), ConOps and trade method (Ch. 4), V&V vocabulary (Ch. 14) | A worked hosted-payload case for the concurrent design session; payload-class data for SpaceCDF |
| D2 *Space Systems Engineering* | Requirements, interface management and verification planning processes | A payload–bus ICD example (EOSAT-1/AIS) |
| D3 *Space Environment* | Radiation environment at 513 km SSO; Earth/sky noise temperature context; ionosphere for RO | Ionospheric effects on VHF/L-band payload signals (Faraday rotation, scintillation) as an application |
| D4 *Product Assurance and Reliability* | COTS EEE selection and derating (ECSS-Q-ST-60-13C), radiation hardness assurance | Failure modes of SDR payloads for its FMECA examples |
| S1 *Structures* | Deployable-antenna mechanisms, stowed volume, frequency requirements | Antenna deployment loads and stowage envelope for the VHF monopoles |
| S2 *Thermal Control* | Thermal environment of the payload board and radiometer receivers | SDR dissipation (3.5 W) and radiometer temperature-stability needs |
| S3 *Power Systems* | Power profiles and margin (O1 number log), load-shed order | The `rf_payload` power line (E1) and its duty cycle |
| S4 *Attitude Determination and Control* | Pointing and knowledge for antennas, radiometer scan and SAR; attitude profiles | Pointing requirements by payload class; scanner momentum for radiometers |
| S5 *Orbit Determination, Control and Propulsion* | Orbit knowledge for geolocation and RO; GPS receiver performance | Orbit-knowledge requirements of geolocation (Ch. 8) and RO (Ch. 10) |
| S6 *On-board Computers and FPGAs* | FPGA/SoC design, scrubbing, radiation mitigation | SDR processing workload and data-flow requirements |
| S7 *Flight Software* | Payload application software, PUS services, software update | Payload modes, commands and HK definitions for EOSAT-1/AIS |
| S8 *Spacecraft Communications* | TT&C chain, downlink rate ladder, shared link-budget tool and satlink-rx exercises | Receiver-design depth (front ends, ADCs) reused for TT&C receivers; payload data volume that loads the downlink |
| P1 *Optical Payloads* | Payload–bus contract framing, imager data rates for comparison, calibration vocabulary | Shared payload-operations and calibration chapters' structure; RF/optical co-hosting constraints |
| V1 *Assembly, Integration and Test* | AIT flow, TVAC and EMC facilities | RF-specific tests (Y-factor, antenna range, end-to-end signal tests) |
| V2 *Launch Interfaces and Procurement* | Deployment constraints after separation, procurement of COTS radios | Antenna-deployment timing constraint; procurement specs for SDRs |
| O1 *Spacecraft Mission Operations* | Card format, payload position, contact statistics, number log | Payload cards for EOSAT-1/AIS (commissioning, routine, contingency) |
| O2 *Signals from Orbit* | Demodulation, synchronisation, framing and receiver measurement (satlink-rx) | Payload signal formats (AIS, ADS-B) as new satlink-rx cases |
| O3 *Space Situational Awareness Analysis* | Orbit and catalogue context | RF geolocation and spectrum monitoring as SSA inputs |
| L1 *Space Law, Licensing and Export* | ITU filing, Canadian licensing, export control of SDR/SAR technology | Payload-specific licensing cases (receive-only vs SAR, RSSSA) |
| L2 *Space Sustainability* | Spectrum as a shared resource, debris rules for deployables | Passive-band protection (RS.2017) as a sustainability topic |

## 7. Open questions for the author (at most 8)

1. **Running example.** Is the EOSAT-1/AIS hosted-payload variant acceptable, and should its mission rationale be Arctic shipping (Canadian Arctic and Svalbard, matching EOSAT-1's high-latitude station network)?
2. **Mass.** The variant adds about 0.30 kg (E6, estimated). Book it against EOSAT-1's system margin as a design-study variant, or keep the variant mass-neutral by assumption? The simulator baseline (12.0 kg dry) stays unchanged either way.
3. **Antenna accommodation.** E2 puts one monopole along +X and one deployed from the +Z (zenith) face; both clear the star trackers and imager by calculation. Approve, or prefer another layout?
4. **Simulator change.** Should EOSAT-1/AIS become a simulator variant (`sim/configs/eosat1_ais/`, power line, HK IDs 0x0D00–, cards), or stay paper-only? The book can be written either way.
5. **Tool ownership.** Should the shared link-budget and receiver-cascade core live in an S8-owned tool with P2's `rfpayload` building on it, or should P2 own `tools/rfpayload/` outright? `tools/TOOL_MAP.md` does not yet exist.
6. **Depth of SAR.** Two chapters (fundamentals plus small-sat feasibility) at about 13 500 words, or reduce to one and leave SAR to a future dedicated volume?
7. **NC-licensed sources.** Junzi Sun's *1090 Megahertz Riddle* and MIT OCW 6.661 are CC BY-NC-SA. They can be cited and paraphrased but nothing can be adapted into a CC BY book. Agree to cite-only use?
8. **Hardware named.** Name a specific flight AIS receiver (no public datasheet has been verified yet), or design the receiver in the book from verified parts (AD9361-class RFIC, PSA4-5043+ LNA) as currently planned?
