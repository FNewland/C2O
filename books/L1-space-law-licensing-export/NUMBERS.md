# L1 — Numbers

Every computed or assumed number in volume L1. Script: `analysis/00_baseline_check.py` (run 2026-12-01; output `analysis/00_baseline_check.json`). Inputs are read from `sim/configs/eosat1/` and from O1's `NUMBER_LOG.md` (baseline commit 2373ae0, recorded 2026-11-29). Reviewers: rerun the script; every value below must match its output.

Labels: **C** calculated, **E** estimated (basis given), **A** assumed (`[ASSUMPTION: …]`), **R** read directly from a config or source.

## H1 — Imager resolution (RSSSA Schedule 1 item 13(f)(ii); export classification)

| Quantity | Value | Unit | Label | Inputs | Check |
|---|---|---|---|---|---|
| Nadir ground sample distance | 33.39 | m | C | `orbit.yaml altitude_km` 513; `payload.yaml pixel_pitch_um` 5.5, `focal_length_mm` 84.5 | Second route, IFOV × range: 65.09 µrad × 513 km = 33.39 m. Agrees with the payload.yaml comment (33.4 m at 513 km) |
| Full field of view | 29.856 | deg | C | `pixels_across_track` 8192, pitch, focal length | Same as payload.yaml derivation (29.856°) |
| Swath, flat-Earth | 273.5 | km | C | as above | payload.yaml quotes 273 km |
| Swath, spherical Earth | 274.3 | km | C | as above, R_E 6378.137 km | Limiting check: flat and spherical agree to 0.3 % because the edge elevation is 73.8°; the spherical value must be the larger, and is |

Use in L1: the number an RSSSA application must state, with its method (Ch 7). The aperture, which decides USML XV(a)(7) and ECCN 9A515.a.1/.g, is not in the configuration; see EOSAT1_EXTENSIONS.md E-1.

## H2 — Occupied bandwidth and emission designators (ISED application; RR Appendix 1)

Symbol rate = bit rate × 1115/1107 (TM frame) × 255/223 (RS) × 2 (r = 1/2 convolutional, where used) ÷ bits per symbol. Occupied bandwidth = (1 + α)·Rs with α = 0.35 (SRRC), as in the `ttc.yaml` comment.

| Link | Rs (sym/s) | (1+α)Rs (Hz) | 99 % power bandwidth (Hz) | Designator | Label | Check |
|---|---|---|---|---|---|---|
| S-band SAFE, 1 kbit/s BPSK conv+RS | 2 303.5 | 3 110 | 2 687 | 3K11G1D | C | ttc.yaml comment: 3.1 kHz |
| S-band LOW, 16 kbit/s BPSK conv+RS | 36 856.4 | 49 756 | 42 999 | 49K8G1D | C | ttc.yaml comment: 50 kHz |
| S-band HIGH, 128 kbit/s QPSK RS | 73 712.7 | 99 512 | 85 997 | 99K5G1D | C | ttc.yaml comment: 100 kHz |
| UHF beacon, 1 kbit/s | 2 303.5 | 3 110 | 2 687 | 3K11G1D | C + A | [ASSUMPTION: beacon coded as the SAFE rung, inferred from `beacon.coding_gain_db` 7.5 dB] |

Independent checks: (i) the 99 % power bandwidth, by numerical integration of the raised-cosine power spectrum, is 1.167·Rs, i.e. 86.4 % of (1+α)Rs, below (1+α)Rs as it must be (the full raised-cosine support contains 100 % of the power); (ii) the designator formatter is tested against the eight examples printed in RR Appendix 1 §2 (2.4 kHz → 2K40, 180.5 kHz → 181K, 1.25 MHz → 1M25, etc.) and passes. Filing (1+α)Rs as necessary bandwidth is the conservative choice; Ch 5 discusses SM.1138's formulae (T).

## H3 — Power flux-density at the Earth's surface against RR Table 21-4

Limit (RR 2024, Table 21-4, 2 200-2 300 MHz, EESS/space research/space operation, 4 kHz reference bandwidth): −154 dB(W/m²) for δ ≤ 5°, −154 + 0.5(δ − 5) for 5° < δ ≤ 25°, −144 for δ > 25°. PFD in the worst 4 kHz = EIRP − 10 log₁₀(4πd²) + 10 log₁₀(min(1, 4 kHz / Rs)) (flat top of the raised-cosine spectrum; conservative).

Inputs: `ttc.yaml` `pa_low/nominal/max_power_w` 1.0 / 2.0 / 5.0 W, `sc_gain_dbi` 3.0 dBi [ASSUMPTION: the 3 dBi boresight gain applies at every elevation, as in the config's attitude-independent link budget; a patch is weaker toward the horizon, so the low-elevation excesses are upper bounds], altitude 513 km, R_E 6378.137 km.

| Rung (PA NOMINAL, EIRP 6.0 dBW) | δ = 5° | 10° | 25° | 45° | 90° | Worst excess | Label |
|---|---|---|---|---|---|---|---|
| SAFE: PFD / limit | −131.5 / −154.0 | −129.7 / −151.5 | −125.5 / −144.0 | −121.9 / −144.0 | −119.2 / −144.0 | **+24.8 dB** | C |
| LOW | −141.1 / −154.0 | −139.4 / −151.5 | −135.1 / −144.0 | −131.5 / −144.0 | −128.8 / −144.0 | **+15.2 dB** | C |
| HIGH | −144.1 / −154.0 | −142.4 / −151.5 | −138.1 / −144.0 | −134.5 / −144.0 | −131.8 / −144.0 | **+12.2 dB** | C |

Worst case over all rungs and PA levels: +28.8 dB (SAFE rung at the 5 W level, nadir). Slant ranges: 2 111.7 km at 5°, 1 726.8 km at 10°, 1 055.9 km at 25°, 700.3 km at 45°, 513.0 km at 90°.

Power cap per rung that meets Table 21-4 at every elevation (from 2 W, minus the worst excess): SAFE 6.6 mW, LOW 60.4 mW, HIGH 120.5 mW (C). Link margin left after that back-off, using O1's NUMBER_LOG margins at NOMINAL (LOW at 30°: 47.5 dB minimum; HIGH at 30°: 36.9 dB; worst case HIGH at 5°: 26.0 dB): LOW 32.3 dB, HIGH 24.7 dB, worst case 13.8 dB (C).

Independent checks: (i) hand calculation at nadir, SAFE rung, 2 W: 3.01 + 3.0 − 10 log₁₀(4π × 513 000²) = 6.01 − 125.19 = −119.18 dB(W/m²), matching the table; (ii) the 5° slant range from the law of cosines, d² = R² + (R + h)² − 2R(R + h)cos λ, with the Earth-central angle λ from the nadir angle, gives 2 111.72 km, the same as the script's quadratic form (checked by hand-run on 2026-12-01); (iii) dimensional check: dBW − dB(m²) = dB(W/m²); (iv) limiting case: for Rs < 4 kHz (SAFE) the whole carrier lies in one reference band, so SAFE's excess must exceed LOW's by 10 log₁₀(Rs,LOW / 4000) = 9.6 dB at the same EIRP and elevation, and it does (24.8 − 15.2 = 9.6 dB).

Reading: as configured, EOSAT-1's S-band downlink would exceed the Article 21 limit on every rung. The margins show that the link is 26–51 dB stronger than it needs to be, so the fix (power back-off per rung, or a wider spread signal at low rates) costs no capability. This is the volume's central radio-regulation worked example (Ch 4) and an open question for the author (PLAN.md Q2).

## H4 — Orbital lifetime and disposal against the five-year and 25-year rules

Method (the one recorded in `subsystems/prop.yaml`): orbit-averaged Gauss equations for a and e under tangential drag, non-rotating atmosphere, CIRA-72 exponential density as tabulated by Vallado (Table 8-4, closed source, used only because it is the configuration's stated method), solar minimum = 0.35 × that density, B = m/(C_D A) = 77.9 kg/m² (read from the prop.yaml comment), integration to a perigee of 120 km.

| Quantity | Value | Unit | Label | Config value | Check |
|---|---|---|---|---|---|
| Natural decay from 513 km, mean activity | 4.95 | yr | C | 5.0 | reproduces config to its rounding; trapezoid quadrature of t = ∫B/(ρ√(μa))da gives 4.951 yr; equals L2 H1a |
| Natural decay from 513 km, solar minimum | 14.15 | yr | C | 14.2 | reproduces config; 14.15/4.95 = 2.857 = 1/0.35 (time-rescaling limit); equals L2 H1b |
| Disposal Δv, 513 km circular → 513 × 390 km | 34.32 | m/s | C | 34.3 | Second route, linearised: Δv ≈ v·Δr/(4r) = 33.94 m/s, 1.1 % lower as expected for a finite Δr |
| Residual lifetime after disposal, mean | 1.46 | yr | C | 1.5 | equals L2 H3a |
| Residual lifetime after disposal, solar minimum | 4.17 | yr | C | 4.2 | below 5 yr: meets ISED D10 / FCC 22-74 by 0.83 yr; equals L2 H3b |
| Density at 513 km (CIRA-72 mean) | 5.683 × 10⁻¹³ | kg/m³ | C | prop.yaml: 6.45 × 10⁻¹³ = 1.136 × CIRA mean | 6.45/5.683 = 1.135, consistent |
| Initial decay rate at 513 km, mean | 0.033 | km/day | C | — | order of magnitude: 0.033 km/day × 365 ≈ 12 km/yr at the start, accelerating; consistent with a 5-year life |
| Δv capability (mean Isp) and reserve policy | 66.9; ≥38 | m/s | R | prop.yaml | O1 NUMBER_LOG: 70.7 (BOL Isp) and 63.0 (EOL Isp) ideal |

Reading: natural decay meets the IADC 25-year guideline even at solar minimum (14.2 yr) but not the five-year rule; one disposal manoeuvre brings it inside five years at solar minimum. The NRLMSIS 2.1 cross-check recorded in prop.yaml (33 yr natural, 7.2 yr after disposal, under a sustained F10.7 = 70) is quoted, not recomputed, as the model-uncertainty point (Ch 12).

## H5 — Regulatory calendar from T-0 and the ISED D19 test

T-0 = launch = bringing into use = 2026-08-20 (`orbit.yaml t0_epoch`) [ASSUMPTION: launch and bringing into use on the same day, as for a satellite that transmits from deployment].

| Milestone | Date | Rule | Label |
|---|---|---|---|
| API earliest | 2019-08-20 | RR No. 9.1, 7 years before BIU | C |
| API preferably by | 2024-08-20 | RR No. 9.1, 2 years before BIU | C |
| Notification earliest | 2023-08-20 | RR No. 11.25, 3 years before BIU | C |
| ISED licence made operational by | 2026-06-21 | N2: ≥60 days before launch | C |
| ISED application by | 2026-02-15 | plus 126-day service standard (CPC-2-6-02) | C |
| ITU filing via ISED no earlier than | 2025-08-16 | filing ≤6 months before the application (CPC-2-6-02) | C |
| RSSSA complete application by | 2025-12-23 | 180-day decision period (SOR/2007-66 s. 7) before T-0 − 60 d [ASSUMPTION: the operator wants the RSSSA decision by the same date as the ISED operational licence] | C |
| ISED D19: updated debris conditions bind satellites launched from | 2028-04-01 or 2028-06-23 | publication + 2 years (header date April 2026; page metadata 23 June 2026) | C |
| EOSAT-1 bound by D19 at T-0? | No | 2026-08-20 is earlier than both dates | C |

Checks: date arithmetic by a second route (T-0 − API-preferred = 730 days = 2 × 365, no 29 February in 2024-08-20…2026-08-20, correct); the CPC 6-month window is implemented as 183 days. Reading: EOSAT-1 plans against the five-year rule voluntarily, as O1 already does; a real university mission launching after mid-2028 would be bound.

## Sourced (not computed) numbers the plan relies on

Recorded here so the text quotes them once and dates them.

| Number | Value | Source key | As of |
|---|---|---|---|
| Treaty parties: OST / Rescue / Liability / Registration / Moon | 116 / 100 / 100 / 76 / 17 | UN-STATUS-25 | 1 Jan 2025 (update to 2026 edition) |
| ISED LEO disposal limit / disposal probability | 5 yr / ≥90 % | ISED-SMSE-009-26 D10, D11 | 2026 |
| ISED collision probability limits | <0.001 (>10 cm), <0.01 (<10 cm) | ISED-SMSE-009-26 D6 | 2026 |
| ISED minimum dimension (LEO) | 10 cm | ISED-SMSE-009-26 D9 | 2026 |
| ISED service standard | 126 days | ISED-CPC-2-6-02 | Apr 2026 |
| RSSSA decision period | 180 d (new), 90 d (amendment) | CA-RSSSR s. 7 | 2026 |
| RSSSA incident/inoperable report | 21 days | CA-RSSSR ss. 15, 23(2) | 2026 |
| TC public collective risk (launch) | 1 × 10⁻⁴ expected casualties | TC-LAUNCH-REQ (draft) | v0.4, 2025 |
| UK baseline third-party insurance | €60 million | UK-CAA-INS | page undated, read 2026-12-01 |
| UK application fee | £6 500 | UK-CAA-CAP2602 | Sep 2025 |
| FCC streamlined small-sat criteria | ≤10 sats, ≤6 yr, ≤600 km or propulsion, ≤180 kg, Pc ≤0.001 | US-47CFR25 §25.122 | eCFR 2026 |
| FCC disposal | 5 yr after end of mission (launched after 29 Sep 2024) | US-FCC-22-74 | 2022 |
| IADC LEO disposal | ≤25 yr, ≥90 % (goal 99 %) | IADC-R4 5.3.2 | Jan 2025 |
| USML XV(a)(7) visible/NIR aperture threshold | >0.50 m (one of several criteria) | US-ITAR §121.1 | eCFR 22 Oct 2026 |
| ECCN 9A515.a.1 aperture band | >0.35 m and ≤0.50 m | US-EAR Supp. 1 to Part 774 | eCFR 22 Oct 2026 |
| ECCN 9A515.h thruster limit | ≤667.23 N (150 lbf) vacuum thrust | US-EAR | eCFR 22 Oct 2026 |
| ITU cost recovery (non-GSO, not coordinated) | 570 CHF API, 7 030 CHF notification | UNOOSA-SMALLSAT (undated handout) | stale: re-check current Council Decision 482 schedule (T) |

---

## Chapter numbers (merged from analysis/NUMBERS_chNN.md)

Merged by the integrating review of 2026-12-03. The per-chapter files stay in `analysis/`; finding identifiers here are the final ones of Appendix F, and values have been updated where the review corrected a script (see REVIEW.md).

### From `analysis/NUMBERS_ch01.md` (Chapter 1)

### L1 — Numbers, Chapter 1 (Regulation as an engineering input)

Script: `analysis/ch01_authorisation_map.py` (run 2026-12-01; output `analysis/ch01_authorisation_map.json`). Inputs: `sim/configs/eosat1/orbit.yaml` (t0_epoch), D2 EOSAT1_EXTENSIONS X-07 review dates [ASSUMPTION of D2], NUMBERS H4 (1.46 yr residual life), rules as dated in the script docstring (all as of 1 December 2026). Labels: C calculated, A assumed, R read.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| T-0 (launch = bringing into use) | 2026-08-20 | date | R/A | orbit.yaml t0_epoch; [ASSUMPTION: BIU at launch] | NUMBERS H5 |
| ITU notification earliest (RR 11.25) | 2023-08-20 | date | C | T-0 − 3 yr | H5 identical |
| API preferably by (RR 9.1), plan A | 2024-08-20 | date | C | T-0 − 2 yr | 730 days, no 29 Feb in interval (asserted) |
| ISED application latest, plan A (API + 6 months, CPC s. 5.2) | 2025-02-19 | date | C | 2024-08-20 + 183 d | 547 d before T-0; 26 d before CDR 2025-03-17 |
| ISED licence operational by (N2 cond. 9) | 2026-06-21 | date | C | T-0 − 60 d | H5 identical (asserted) |
| ISED application latest, plan B (126 d) | 2026-02-15 | date | C | 2026-06-21 − 126 d | H5 identical (asserted); 186 d before T-0 |
| ITU filing via ISED earliest, plan B | 2025-08-16 | date | C | 2026-02-15 − 183 d | H5 identical (asserted); 12.1 months before T-0 |
| Plan A application earlier than plan B by | 361 | days | C | 2026-02-15 − 2025-02-19 | by hand |
| RSSSA complete application by (180 d) | 2025-12-23 | date | C | 2026-06-21 − 180 d [ASSUMPTION: decision by the operational-licence date] | H5 identical; 240 d before T-0 |
| Export permits / FAA payload data | 2026-05-11 | date | A | = D2 AR [ASSUMPTION] | – |
| Registration data to CSA | 2026-10-19 | date | A/C | T-0 + 60 d [ASSUMPTION] | – |
| First annual report | 2027-03-31 | date | R | N2 cond. 19.2 | – |
| Decommissioning notice | 2028-02-20 | date | C | ELR 2028-08-21 − 183 d | – |
| Final debris report | 2028-11-02 | date | C | decommissioning 2028-09-03 (ch13_ops_calendar.json, assumption A4) + 60 d | equals Ch 13 Table 13.2 event 15 |
| Phase F end (mean re-entry after disposal) | 2030-02-05 | date | C | ELR + 1.46 yr (H4; was 2030-02-24 before the review's integrator correction) | – |
| SMSE-013-24 to SMSE-009-26 | 474 / 557 | days | C | 2024-12-13 to 2026-04-01 (header, taken as first of month) / 2026-06-23 (metadata) | by hand |
| D19 binds satellites launched from | 2028-04-01 / 2028-06-23 | date | C | publication + 2 yr, two readings | H5 identical |
| D19 ambiguity window | 83 | days | C | difference | by hand |
| P1.7 (T-0 slips to 2027-03-15): ops licence / plan-B application / RSSSA / API preferred / plan-A application | 2027-01-14 / 2026-09-10 / 2026-07-18 / 2025-03-15 / 2025-09-14 | dates | C | same rules | same code path as the baseline, which reproduces H5 |

### From `analysis/NUMBERS_ch02.md` (Chapter 2)

### L1 — Numbers, Chapter 2 (International space law for engineers)

Script: `analysis/ch02_launching_states.py` (run 2026-12-01; output `analysis/ch02_launching_states.json`). Inputs: E-2 [EXTENSION]; launch scenarios as encoded (attribution of private procurement marked contestable); UN-LIAB time limits; UN-STATUS-25 and UN-STATUS-26.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Launching States, baseline S1 (US rideshare, US site, US broker) | US (L,T,F,P); Canada (P, contestable) | – | C | Art. I(c) tests | Canada's own registration of Transporter-9 payloads lists the US as other launching State (CA-SER-E-1221) |
| Certain / possible launching States S1–S6 | 1/2, 1/2, 1/1, 2/2, 1/3, 1/3 | count | C | scenarios | limiting case S3 (all Canadian) gives 1 |
| Longest claim path, damage to award | 42 | months | C | Art. X 12 + Art. XIV 12 + Art. XV 6 + Art. XIX 12 | 1 277 days for 2027-01-01 → 2030-07-01; 3.50 yr |
| P2.8: damage 2028-07-01 → award | 2032-01-01 | date | C | same | 42 months by hand |
| P2.2: latest claim for damage 2027-03-14 | 2028-03-14 | date | C | Art. X(1) | by hand |
| Parties at 1 Jan 2026: OST / ARRA / LIAB / REG / MOON | 118 / 100 / 100 / 77 / 17 | States | R | UN-STATUS-26 | totals row of the status table |
| Signature only, same order | 23 / 23 / 18 / 3 / 4 | States | R | UN-STATUS-26 | – |
| Change from 1 Jan 2025 | +2 / 0 / 0 / +1 / 0 | States | C | UN-STATUS-25 vs -26 | OST +2 matches the Latvia and Malaysia notices; REG: two 2025 accessions noticed (Ecuador, Malaysia) against +1 in the totals, a discrepancy between the two UNOOSA sources recorded here and not resolved |
| Adoption to entry into force (OST/ARRA/LIAB/REG/MOON) | 0.81 / 0.96 / 0.76 / 1.84 / 4.6 | yr | C | UN-STATUS-26 dates | used only for Fig 2.1 |
| Cosmos 954 settlement | 3 000 000 | CAD | R | CA-COSMOS954 | two copies of the text (GAC treaty site, UNOOSA) agree |

### From `analysis/NUMBERS_ch03.md` (Chapter 3)

### L1 — Numbers, Chapter 3 (Registration and the State of registry)

Script: `analysis/ch03_registration.py` (run 2026-12-01; outputs `analysis/ch03_registration.json`, `analysis/ch03_heights.npz`). Inputs: `orbit.yaml` TLE and t0_epoch; μ = 398 600.4418 km³/s², R_E = 6 378.137 km, J₂ = 1.08262668 × 10⁻³, WGS-84 f = 1/298.257223563; python-sgp4 2.27; CA-SER-E-1221 dates.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Period from mean motion | 94.49 | min | C | 1440/15.24 | O1 NUMBER_LOG 94.49 |
| Nodal period, first-order J₂ | 94.55 | min | C | n, a_Brouwer, e, i | SGP4 ascending-node crossings over 1 day: 94.55 min |
| Nodal − anomalistic | 3.6 | s | C | difference | sign: 5cos²i − 1 = −0.917 < 0 ⇒ ω̇ < 0 ⇒ T_N > T |
| RAAN rate | 0.9881 | deg/day | C | J₂ secular | sun-synchronous 0.9856 °/day (orbit.yaml derivation) |
| Route A: a / apogee / perigee | 6 871.9 / 494.6 / 493.0 | km | C | Kepler from n | P3.3 function reproduces it |
| Route B: a / apogee / perigee | 6 868.9 / 491.6 / 489.9 | km | C | SGP4 Brouwer a | orbit.yaml comment a = 6 868.9 km |
| Route C: osculating geocentric max/min − R_E | 502.0 / 485.5 | km | C | SGP4, 10 s steps, 1 day | brackets A and B as it must |
| Route D: geodetic max / min / mean | 523.0 / 495.9 / 505.8 | km | C | SGP4 + WGS-84 | series baseline 505.8 km mean |
| Spread of apogee across routes | 31.4 | km | C | 523.0 − 491.6 | ≈ equatorial–polar radius difference 21.4 km plus short-period terms |
| Registration values (route A, rounded) | 94.5 min; 97.39°; 495 km; 493 km | – | C | – | – |
| Launch → note verbale: LEO 3 / Transporter-9 | 433 / 317 | days | C | CA-SER-E-1221 | by hand |
| Transporter-9 launch → Register entry | 328 | days | C | 2023-11-11 → 2024-10-04 | by hand |
| Kepler-1 re-entry → note verbale | 578 | days | C | 2023-02-23 → 2024-09-23 | by hand |
| P3.3 (n 15.10, e 0.0012, i 97.5°): a / apogee / perigee / T / T_N | 6 914.3 / 544.5 / 527.9 / 95.36 / 95.42 | km, min | C | route A | same code as EOSAT-1 route A check |

### From `analysis/NUMBERS_ch04.md` (Chapter 4)

### L1 — Numbers, Chapter 4 (Radio regulations for spacecraft engineers)

Script: `analysis/ch04_radio.py` (run 2026-12-01; outputs `analysis/ch04_radio.json`, `analysis/ch04_pfd_sweep.npz`). Inputs: `ttc.yaml` (dl 2200.0 MHz; PA 1/2/5 W; sc_gain_dbi 3.0; tm_rate_tiers; frame 1115/1107 and α 0.35 from the comment), `orbit.yaml` 513 km, R_E 6 378.137 km; RR (2024) Table 21-4 (2 200–2 300 MHz), Appendices 1–3; link margins from `sim/tools/link_budget_ladder.py` (run as a subprocess). The script asserts agreement with `00_baseline_check.json` (H2 designators, H3 excesses) and with O1's 26.0 dB worst-case margin.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| R_s SAFE / LOW / HIGH | 2 303.5 / 36 856.4 / 73 712.7 | symbol/s | C | overhead chain | H2 identical |
| (1+α)R_s | 3 110 / 49 756 / 99 512 | Hz | C | α 0.35 | ttc.yaml comment 3.1 / 50 / 100 kHz |
| 99 % power bandwidth | 2 687 / 42 999 / 85 997 | Hz | C | RC spectrum integral (H2) | 1.167 R_s < (1+α)R_s |
| Designators | 3K11G1D / 49K8G1D / 99K5G1D | – | C | App. 1 | formatter passes all 8 App. 1 examples (+5 more) |
| η₄ (exact integration) | 1.00000 / 0.10853 / 0.05426 | – | C | RC spectrum | equals min(1, 4000/R_s) |
| Slant range 5° / 10° / 25° / 45° / 90° | 2 111.7 / 1 726.8 / 1 055.9 / 700.3 / 513.0 | km | C | quadratic | sim tool prints 2 111.7 at 5°; H3 |
| Spreading loss at nadir / 5° | 125.19 / 137.48 | dB(m²) | C | 10log(4πd²) | hand |
| Worst excess, NOMINAL: SAFE / LOW / HIGH (all at δ = 90°) | 24.8 / 15.2 / 12.2 | dB | C | continuous sweep 5–90°, 0.1° | H3 five-point values within 0.05 dB (asserted); hand nadir −119.18 dB(W/m²) |
| Worst excess, PA 1 W | 21.8 / 12.2 / 9.2 | dB | C | as above | −3.01 dB from NOMINAL |
| Worst excess, PA 5 W | 28.8 / 19.2 / 16.1 | dB | C | as above | +3.98 dB from NOMINAL (rounding) |
| Excess at 5°, NOMINAL | 22.5 / 12.9 / 9.9 | dB | C | as above | – |
| SAFE − LOW excess | 9.6 | dB | C | – | 10 log(36 856.4/4000) = 9.6 (limiting case) |
| Power cap (exact) | 6.6 / 60.4 / 120.5 | mW | C | 2 W × 10^(−excess/10) | H3 / E-5 identical |
| Margin at 5°, NOMINAL, worst station (Troll) | 48.5 / 36.5 / 26.0 | dB | R | sim/tools/link_budget_ladder.py | O1 NUMBER_LOG worst 26.0 (asserted) |
| Margin after exact cap (HIGH) | 13.8 | dB | C | 26.0 − 12.2 | H3 |
| Whole-dB steps / powers | 25 / 16 / 13 dB; 6.3 / 50.2 / 100.2 | dB; mW | C | ceil(excess) | – |
| Margin at 5° after steps | 23.5 / 20.5 / 13.0 | dB | C | margin − step | – |
| Single 25 dB step on HIGH: margin at 5° | 1.0 | dB | C | 26.0 − 25 | below the tool's 3 dB criterion |
| Pattern n = 0 / 1 / 2: nadir gain; gain at δ = 5° | 3.01 / 6.02 / 7.78; 3.01 / 1.90 / −0.46 | dBi | C | G = 2(n+1)cosⁿθ | n = 0 ⇒ 3.01 dBi (hemispherical directivity 2) |
| SAFE worst excess for n = 0 / 1 / 2 | 24.8 / 27.8 / 29.6 | dB | C | as above | n = 0 reproduces config case |
| Off-nadir angle at δ = 5° | 67.2 | deg | C | sin θ = R_E/(R_E+h) cos δ | – |
| Spreading: min chip rate; occupied bw; fraction of 5 MHz; SAFE processing gain | 1.212 Mchip/s; 1 637 kHz; 0.327; 27.2 dB | – | C | nadir-limited | equals P4.3 minimum R_s |
| P4.2 UHF beacon PFD nadir / 5° (1 W, 0 dBi) | −125.19 / −137.48 | dB(W/m²) | C | – | no Table 21-4 row below 1 518 MHz |
| P4.6 LOW with 16 dB step: excess / margin at 5° | −0.8 / 20.5 | dB | C | – | – |
| P4.1 X-band limit relief; FSPL 8 200 vs 2 200 MHz | 4.0; 11.4 | dB | R; C | Table 21-4 8 025–8 500 row | 20 log(8200/2200) |
| App. 2 tolerance at 2 200 MHz | ±44.0 | kHz | C | 20 ppm | 0.884 × LOW occupied bw |
| App. 3 spurious at 1 / 2 / 5 W | 43.0 / 46.0 / 50.0 dBc; −43.0 dBW (50 µW) each | – | C | 43 + 10log P vs 60 dBc | 43 + 10 log P − 10 log P = 43 constant |

### From `analysis/NUMBERS_ch05.md` (Chapter 5)

### L1 Chapter 5 — Numbers

Script: `analysis/ch05_filing.py` (run 2026-12-03; output `ch05_filing.json`). Inputs: `sim/configs/eosat1/orbit.yaml`, `subsystems/ttc.yaml`, `subsystems/eps.yaml`, `analysis/00_baseline_check.json` (H2, H3). Labels: C calculated, R read, A assumed.

| Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|
| Period 94.49 | min | C | TLE mean motion 15.24 rev/day | Kepler's third law with a from n returns 94.49; O1 NUMBER_LOG 94.49 |
| Kepler a 6 871.9 (493.8 km above R_E) | km | C | n, μ = 398 600.4418 | Dimensional; differs from 513 km geodetic mean (D3 owns the explanation) |
| Filed apogee / perigee 530 / 503 | km | R | `orbit.yaml` comment | — |
| Widest emission 99 512 Hz; 0.111 % of 90 MHz; 1.99 % of 5 MHz; ratio 50.2 | — | C | H2 | 99.5 kHz/5 MHz by hand = 0.0199 |
| Spectral efficiency SAFE/LOW 0.32, HIGH 1.29 | bit/s/Hz | C | bit rates / (1+α)Rs | 16 000/49 756 = 0.3216 by hand |
| Max range rate at 5° (overhead pass, non-rotating Earth) 7.01 km/s; Doppler ±51.5 kHz at 2 200 MHz | km/s; kHz | C | v = √(μ/r), r = R_E + 513 | Limit at 0° elevation 51.7 kHz (must be the larger, is) |
| Res. 32 margins: 1.0 yr (2-yr active), 0.0 yr (3-yr design life); 1 of 10 satellites | yr | C | `eps.yaml` design_life_years 3.0; prop.yaml 2-yr active phase | — |
| Calendar (Table 5.1): API 2019-08-20 / 2024-08-20; notification 2023-08-20; ITU via ISED ≥ 2025-08-16; RSSSA ≤ 2025-12-23; ISED ≤ 2026-02-15; operational 2026-06-21; RSSSA launch report 2026-07-06; Res. 32 notification ≤ 2026-10-20; decommissioning notice 2028-02-20; No. 11.44 deadline 2031-08-20 | date | C | T-0 2026-08-20 [A: launch = BIU]; rules as cited | 730 d and 186 d day counts; ordinal-day route gives 2026-02-15; matches NUMBERS.md H5 |
| ISED application if API on preferred date 2025-02-19 (361 d earlier than service-standard date) | date | C | API 2024-08-20 + 183 d | Day count |
| API lead if filed at latest coupled date 1.01 | yr | C | 369 d / 365.25 | — |
| 18-month slip: T-0 2028-02-20; ISED app 2027-08-18; operational 2027-12-22; RSSSA 2027-06-25; 3.50 yr used / 3.50 left of 7; 41 d before D19; max slip 19 months | — | C | as above | 20-month slip (2028-04-20) is bound: checked |
| Problem 5.2 dates (2027-03-15, 2028-11-30) | date | C | as above | — |
| E-5 caps −21.8 / −12.2 / −9.2 dBW | dBW | C | H3 caps 6.6 / 60.4 / 120.5 mW | 10 log10(0.0066) = −21.8 |
| ISED fees 2026–27 (read 2026-12-15): $136.13 per MHz; minimum $327.13 per assigned band; developmental and amateur $327.13; earth station > 1 to 3.4 GHz $109.04 per MHz; earth station minimum $174.47 | $ | R | ISED-FEES-26 | 2023–24 minimum $300.00 on the same page |
| Fee break-even bandwidth 2.403 MHz (text: 2.40) | MHz | C | 327.13 / 136.13 | 2.403 × 136.13 = 327.12 by hand |
| Band fee at 100 kHz: $13.61 by the megahertz, charged $327.13; at 500 kHz $327.13; at 5 MHz $680.65 (2.08 × minimum) | $ | C | max(136.13 × B, 327.13) | 5 × 136.13 = 680.65 by hand |
| Space station fee: 3 bands $981.39; 2 bands $654.26 | $ | C, A (band count assumed; to be confirmed with ISED) | 3 × 327.13; 2 × 327.13 | — |
| Earth station licence and site approval back-schedule: 77 + 49 = 126 d before 2026-06-21 gives 2026-02-15 | date | C, A (periods in sequence assumed) | ISED-CPC-2-6-01 §10; A5 | same day as B2 (126 d) |

### From `analysis/NUMBERS_ch06.md` (Chapter 6)

### L1 Chapter 6 — Numbers

Script: `analysis/ch06_beacon.py` (run 2026-12-03; output `ch06_beacon.json`). Inputs: `subsystems/ttc.yaml` `beacon` block and G/T de-rates, `orbit.yaml` altitude, `simulation.yaml` separation timer.

| Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|
| Beacon margin at 437.5 MHz: 29.09 / 32.41 / 38.65 / 43.83 at 5/10/30/90° | dB | C | 1 W, 0 dBi, G/T −8 dB/K (de-rated), losses 0.2 (cosec)/3.0/2.0 dB, 1 kbit/s, req 2.1 dB | Asserted equal to `sim/docs/LINK_BUDGET_AND_RATES.md` §9.3 (29.09 dB at 5°) |
| Margin at 401.5 MHz: 29.84 / 33.16 / 39.40 / 44.58 | dB | C | as above | Difference equals 20 log10(437.5/401.5) |
| ΔL_fs 0.75 | dB | C | frequencies | Same from the 5° budget rows (0.75) |
| Wavelengths 0.6852 / 0.7467 m; scale factor 1.09 | m | C | c/f | — |
| SID 11: 0.224 s every 30 s, duty 0.75 %, 0.013 W orbit-average DC, 2 880 emissions/day | — | C | 28 bytes (ttc.yaml comment), 1.8 W DC | ttc.yaml comment gives the same 0.75 % and 0.013 W |
| Separation timer 1 800 s = 30 min; CDS 2.4.5 45 min; shortfall 15 min; compliant timer 2 700 s | — | C/R | `simulation.yaml` phases.separation_timer_s; CDS-14.1 | — |
| Trade weights 0.35/0.20/0.10/0.20/0.15 and scores 1–5 | — | A | [ASSUMPTION: book's judgement, Table 6.2] | Weights sum to 1 (asserted) |
| Trade totals A 3.25, B 3.45, C 3.15 | — | C | weights × scores | Hand sum for B: 0.35·4+0.2·4+0.1·4+0.2·2+0.15·3 = 3.45 |
| Sensitivity at licensing weight 0.15: A 3.63, B 3.28, C 3.20; crossover A = B at 0.278 | — | C | others rescaled in proportion | Bisection; totals linear in the weight |

### From `analysis/NUMBERS_ch07.md` (Chapter 7)

### L1 Chapter 7 — Numbers

Script: `analysis/ch07_rsssa.py` (run 2026-12-03; outputs `ch07_rsssa.json`, `ch07_footprint_samples.npz`). Inputs: `orbit.yaml` (TLE, stations), `payload.yaml`, `mission.yaml`; E-1 aperture 30 mm [EXTENSION, proposed].

| Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|
| GSD 29.29 / 33.39 / 39.05 at 450/513/600 km | m | C | pitch 5.5 µm, f 84.5 mm | IFOV 65.09 µrad × h; linear scaling with h; asserted = H1 at 513 km |
| Swath flat 239.9 / 273.5 / 319.9; spherical 240.6 / 274.3 / 321.0 | km | C | 8 192 px, R_E 6 378.137 | Spherical > flat as required; agree to 0.3 % (edge elevation ≈ 74°) |
| Edge elevation 74.0 / 73.8 / 73.6 | deg | C | as above | — |
| Edge across-track GSD 31.6 / 36.1 / 42.3 | m | C | slant range at edge / sin ε | Exceeds nadir GSD as required |
| Rayleigh limit at 865 nm 15.8 / 18.0 / 21.1 | m | C | D = 30 mm [E-1] | Ratio to GSD constant 0.54 (both ∝ h) |
| f-number 2.82; Airy blur 5.94 µm | — | C | f/D | Compare pitch 5.5 µm (E-1 pixel-matched design) |
| Courseware swath excess 14.0 % | % | C | 273.5 vs 240 | — |
| Store 5 000 images; physical raw frame 100.7 MB, 25.2× the 4 MB | — | C | payload.yaml | payload.yaml comment states 100.7 MB |
| RSSSA dates: application 2025-12-23; launch report 2026-07-06; operational report 2026-11-09 | date | C | [ASSUMPTION: commissioning ends T-0 + 60 d] | Day counts |
| Coarse outline areas: Canada 10.83, USA 9.72 | million km² | C | [ASSUMPTION: hand-coded outlines to ~1°, channels enclosed] | — (labelled approximate) |
| Imaging minutes/day, August: Canada nadir 47.2 (all), 23.1 (daylit), swath 27.6; USA 25.7 / 12.8 / 15.5 | min | C | SGP4, 7 days, 10 s; SZA < 80° | Analytic latitude-dwell estimate 47.0 (Canada) and 26.1 (USA) |
| December week: Canada 46.7 / 1.6 / 2.2; USA 26.3 / 9.7 / 10.9 | min | C | as above | — |
| Daylit 626.9 min/day (43.5 %) August | min | C | as above | — |
| Station passes/day: Svalbard 13.0, Troll 11.0, Inuvik 10.5, Iqaluit 9.0, O'Higgins 8.0; contact 99.8 / 85.2 / 76.8 / 59.0 / 58.9 min/day | — | C | 48 h from T-0, 5° mask | Pass counts equal O1 Table 10.1 at every station |
| Canada share of contact 35.8 % (135.8 min/day) | % | C | sum of Canadian stations | — |
| Problem 7.7: 4.4 %, 2.5 %, factor 12.5 | — | C | Table 7.3 ratios | by hand |

### From `analysis/NUMBERS_ch08.md` (Chapter 8)

### L1 Chapter 8 — Numbers

Script: `analysis/ch08_export.py` (run 2026-12-03; output `ch08_export.json`). Inputs: `mission.yaml`, `payload.yaml`, `aocs.yaml` (modes, star tracker), `prop.yaml`, `orbit.yaml`; E-1 aperture 30 mm [EXTENSION, proposed]. Thresholds read from US-ITAR §121.1 and Supp. No. 1 to Part 126 (eCFR 2026-11-20), US-EAR ECCN 9A515 (eCFR 2026-11-25), GAC-ECL-GUIDE-26.

| Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|
| Aperture margins 16.7× (0.50 m), 11.7× (0.35 m) | — | C | D = 0.030 m | by hand |
| CE90 factor 2.146 | — | C | √(−2 ln 0.1) | Rayleigh distribution, 90 % quantile |
| σ_g for 5 m CE90 = 2.33 | m | C | 5/2.146 | — |
| Pointing control: NOMINAL σ 179.1 m, CE90 384.3 m; FINE σ 62.7 m, CE90 134.5 m | m | C | 0.020°, 0.007° at 513 km | Small-angle route 179.1 m |
| Knowledge, calibrated 6.7″ → 16.7 m, CE90 35.8 m (7.2× threshold); uncalibrated 16.4″ → 40.9 m, CE90 87.7 m (17.5×) | — | C | NEA 6″, bias 3″, misalignment 15″ (RSS) | Dimensional (rad × m) |
| 1″ tracker alone: σ 2.49 m, CE90 5.34 m | m | C | 513 km × 4.85 µrad | — |
| Thrust ratio 2 022; total impulse 816 N·s; impulse ratio 1 031 (earlier monopropellant, C8.4m, frozen 2026-12-01 inputs) | — | C | 0.33 N; 0.4 kg × 208 s × g0 | 667.23 N = 150.00 lbf (unit check) |
| Iodine thruster vs XV(e)(11)(iv): thrust ratio 273 (unit max 1.1 mN), 375 (0.80 mN in use); power ratio 231 (65 W); Isp 2 400 s > 1 500 s but thrust not met; acceleration 8.887 × 10⁻⁵ m/s² = 9.06 × 10⁻⁶ g, ratio to 0.1 g ≈ 11 000 (C8.4, 2026-12-04) | — | C | prop.yaml thrust_n, isp_s, firing_power_w; NPT30-I2-1U maxima [DS]; wet 12.378 kg | 0.300/0.0011 = 272.7; 15 000/65 = 230.8 by hand |
| Acceleration 0.0266 m/s² = 0.00271 g; ratio to 0.1 g = 37 | — | C | 0.33 N / 12.40 kg | — |
| Cooler lift 20 K | K | C | +5 °C ambient, −15 °C target | — |
| Rad-hard thresholds 5 × 10⁵ rad(Si) = 5 000 Gy | — | R/C | ECL 5504.2.g; EAR 9A515.d/.e | 1 rad = 0.01 Gy |
| Launch-campaign dates T-0 −365/−270/−180/−45/−30/0/+7 d | date | A/C | [ASSUMPTION: typical rideshare milestones, not from any provider] | — |
| Problem 8.4 diffraction 2.5 m at 1.6 µm, D 0.40 m | m | C | [ASSUMPTION: 1.6 µm band centre] | — |

### From `analysis/NUMBERS_ch09.md` (Chapter 9)

### L1 — Numbers, Chapter 9 (Launch licensing and national regimes compared)

Script: `analysis/ch09_regimes.py` (rerun 2026-12-04 on the iodine baseline; output `analysis/ch09_regimes.json`). Inputs: `sim/configs/eosat1/` (geometry.yaml, prop.yaml, mission.yaml), `analysis/00_baseline_check.json` (H3, H4, H5), `analysis/ch10_insurance_mpl.json` (E_c), `analysis/ch12_debris.json` (D3 disposal variants, D8), `analysis/ch13_ops_calendar.json`. Labels: C calculated, A assumed, R read.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Smallest dimension | 10.0 | cm | R | geometry.yaml bus size_m [0.100, 0.226, 0.366] | equals ISED D9 / §25.122(c)(11) limit exactly (ch12 D9 also 10.0) |
| Wet mass | 12.378 | kg | C | prop.yaml 12.0 + 0.378 iodine | series baseline 12.378 kg; ratio to 180 kg 0.0688 |
| Wet mass / 180 kg | 0.0689 (6.9 %) | – | C | as above | 12.4/180 by hand |
| Total in-orbit lifetime, 2-yr active, mean / solar min | 3.46 / 6.17 | yr | C | active 2.0 yr (prop.yaml dV budget) + H4 residual 1.46 / 4.17 | direct sum asserted in script; Ch 13 calendar gives 6.21 yr T-0→re-entry (solar min), the 0.04 yr difference = 14 days EOO→decommissioning |
| Total in-orbit lifetime, 3-yr design life, mean / solar min | 4.46 / 7.17 | yr | C | eps.yaml design_life_years 3.0 + H4 | direct sum |
| Failed disposal (natural decay) mean / solar min | 4.95 / 14.15 | yr | R | H4 | limiting case: exceeds disposal case, as it must |
| Max active phase for 6-yr total, solar min / mean | 1.83 / 4.54 | yr | C | 6 − 4.17; 6 − 1.46 | by hand |
| Overshoot of 6 yr, 2-yr active / 3-yr design | 0.17 / 1.17 | yr | C | 6.17 − 6; 7.17 − 6 | by hand |
| Margin to 5-yr rule after disposal, solar min | 0.83 | yr | C | 5 − 4.17 | matches H4 and ch12 D1 (0.831) |
| Disposal for 4.0-yr residual (solar min): perigee / dV | 386.5 / 35.31 | km / m/s | R | ch12_debris.json D3 | Ch 12 owns |
| dV increase over 34.32 m/s plan | 0.99 | m/s | C | 35.31 − 34.32 | by hand |
| Active phase allowed with 4.0-yr residual | 2.0 | yr | C | 6 − 4.0 | by hand |
| Casualty expectation (screening) | 2.686 × 10⁻⁵ (1 in 37 224) | – | C/A | ch10 / ch12 D8 (assumed component list) | second implementation in ch10 |
| Surviving mass; counted pieces; 0.36 m² floor | 0.325; 6; 2.16 | kg; –; m² | C | ch10 json | DCA 2.314 m² > 2.16 m² |
| Worst PFD excess at NOMINAL | 24.8 | dB | R | H3 | NUMBERS.md H3 |
| UK orbital application latest (6 mo / 12 mo) | 2026-02-20 / 2025-08-20 | date | C | T-0 2026-08-20, CAP2602 | 181 days / 365 days (Feb 2026 has 28 days; no 29 Feb in interval) |
| ISED / RSSSA application latest | 2026-02-15 / 2025-12-23 (186 / 240 days) | date | R | H5 | H5 |
| NOAA complete application (60 d) / FAA MPL request (90 d) | 2026-06-21 / 2026-05-22 | date | C | T-0 − 60 d, − 90 d | day subtraction |
| Payload data to provider (MPL request − 30 d) | 2026-04-22 | date | C/A | [ASSUMPTION: provider needs 30 days] | day subtraction |
| UK novel before UK standard; RSSSA before UK standard | 184; 59 | days | C | dates above | day subtraction |
| UK fees: one operator licence + procurer; per-satellite licences + procurer; single joint licence | 13 000; 19 500; 6 500 | GBP | C | CAP2602 £6 500 per licence | multiples of 6 500 |
| Bill C-28 first → second reading | 219 | days | C | LEGISinfo 2026-04-21, 2026-11-26 | month-by-month sum 9+31+30+31+31+30+31+26 = 219 |
| TC interim approach announced → 1 Dec 2026 | 1 411 (3.86) | days (yr) | C | TC-2023 2023-01-20 | /365.25 |
| Jurisdiction trade CA / US / UK | 3.95 / 2.70 / 2.65 | – | C/A | scores (book's judgement) and weights [ASSUMPTION] in script | weights sum to 1.00 asserted; sensitivity with eligibility weight 0: 3.50 / 3.43 / 3.36 |

§25.122 test results (Table 9.5): (b) pass; (c)(2) fail at 6.17 and 7.17 yr (solar min), pass at 4.46 yr (mean); (c)(3) pass; (c)(8) fail (E_c ≠ 0); (c)(11) pass at the limit; (c)(12) pass.

### From `analysis/NUMBERS_ch10.md` (Chapter 10)

### L1 — Numbers, Chapter 10 (Liability and insurance)

Script: `analysis/ch10_insurance_mpl.py` (rerun 2026-12-04 on the iodine baseline; output `analysis/ch10_insurance_mpl.json`). Casualty screening by SpaceCDF `reentry_casualty()` (design/packages/spacecdf-common/src/spacecdf_common/physics/debris.py) on Chapter 12's component list (`ch12_debris.json` D8, [ASSUMPTION: masses and materials partly assumed; L2 owns the final list, E-6]).

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Counted fragments (pieces) | 5 | – | C | battery cans 4, lens 1; wheels, star-tracker optics, fasteners < 15 J (iodine baseline: no thruster body; former list had a 0.10 kg Ti body, 6 pieces, 2.3136 m², 3.239 × 10⁻⁵) | per-fragment energies listed in json |
| Surviving mass | 0.225 | kg | C | as above | 4 × 0.025 + 0.125 = 0.225 |
| Debris casualty area | 1.9189 | m² | C | (0.6 + √A_i)² summed | second implementation 1.919 m²; floor 5 × 0.36 = 1.80 m² exceeded |
| Population density (i = 97.39°) | 14 | people/km² | R | SpaceCDF screening table | – |
| Casualty expectation | 2.686 × 10⁻⁵ (1 in 37 224) | – | C | DCA × density | hand: 1.9189 × 1.4 × 10⁻⁵ = 2.686 × 10⁻⁵; equals ch12 D8 |
| Margin factor vs 1:10 000 | 3.72 | – | C | 1e-4 / E_c | by hand |
| Value per casualty V | 10 000 000 | EUR | A | [ASSUMPTION: illustrative round figure, not sourced] | results scale linearly |
| Expected loss E[L] | 269 | EUR | C | E_c × V | dimensional: people × EUR/person |
| E[L] at 1e-4 / 1e-5 | 1 000 / 100 | EUR | C | – | by hand |
| UK baseline / E[L] at 1e-4, 1e-5 | 60 000 / 600 000 | – | C | 60e6 / 1 000, / 100 | by hand |
| P(N ≥ 1), Poisson / exact | 2.686 × 10⁻⁵ / 2.687 × 10⁻⁵ | – | C | Poisson(E_c); Poisson-binomial over 5 pieces | two methods agree |
| P(N ≥ 2), Poisson / exact | 3.607 × 10⁻¹⁰ / 2.886 × 10⁻¹⁰ | – | C | as above | ratio 1.25; Poisson overstates (allows multiple hits per fragment) |
| MPL-style casualty count (P ≥ 1e-7, 14 CFR 440.3) | 1 (both methods) | – | C | – | small-E_c limit: P(N≥2) ≈ E_c²/2 = 3.6e-10 < 1e-7 |
| E_c at which 2nd / 3rd casualty enters MPL | 4.472 × 10⁻⁴ / 8.434 × 10⁻³ | – | C | √(2e-7); (6e-7)^(1/3) | closed form; Figure 10.2 step positions |
| MPL-style loss | 10 000 000 | EUR | C | 1 × V | – |
| UK baseline / E[L]; / MPL-style loss | 223 380; 6.0 | – | C | 60e6 / 268.6; 60e6 / 1e7 | by hand |
| Lens fragment casualty area; E_c contribution | 0.4076; 5.707 × 10⁻⁶ | m²; – | C | A = 0.001478 m² | (0.6 + 0.0384)² by hand |

### From `analysis/NUMBERS_ch11.md` (Chapter 11)

### L1 — Numbers, Chapter 11 (University compliance processes)

Script: `analysis/ch11_compliance.py` (run 2026-12-01; outputs `analysis/ch11_compliance.json`, `analysis/ch11_register.csv`). Stands in for `tools/compliance register` (TOOLS.md §2.4), which did not exist in `tools/` on 2026-12-01. Inputs: hand-coded register and RACI in the script; `ch08_export.json` (C8.6 shipment date), `ch13_ops_calendar.json` (EOO, re-entry), `00_baseline_check.json`.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Register items | 26 | – | C | REG list | every source key found in SOURCES.md / SOURCES_ch*.md (missing list empty) |
| Items per review MDR/SRR/PDR/CDR/QR-AR/ORR/Ops/ELR | 3/2/6/8/2/1/2/2 | – | C | gate per item | sum = 26 asserted |
| Cumulative share by PDR / CDR | 42 / 73 | % | C | 11/26, 19/26 | by hand |
| Status open / finding | 23 / 3 | – | C | – | findings C-09, C-10, C-15 |
| Items per owner CE/ECO/SE/PI/Legal | 13/6/5/1/1 | – | C | – | sum 26 |
| RACI tasks passing (one A, ≥ 1 R) | 10 of 10 | – | C | RACI table | ECO accountable 5, PI 5 |
| Team flagged for individual ECO review | 10 of 24 (42 %) | – | C/A | [ASSUMPTION X11-1: 14 citizens, 3 PR, 7 international] | 3 + 7 |
| Problem 11.6 variant | 12 of 30 (40 %) | – | C | 18/4/8 | 4 + 8 |
| Shipment date | 2026-07-06 | date | R | ch08_export.json C8.6 | – |
| Retention end, from shipment (EAR §762.6, 5 yr) | 2031-07-06 | date | C | – | same day + 5 years; no 29 Feb start |
| End of operations; re-entry at solar minimum | 2028-08-20; 2032-11-04 | date | R | ch13_ops_calendar.json | Ch 13 |
| Retention end, from re-entry | 2037-11-04 | date | C | – | same day + 5 years |
| Span shipment → final retention date | 11.3 | yr | C | days / 365.25 | – |

### From `analysis/NUMBERS_ch12.md` (Chapter 12)

### NUMBERS — Chapter 12 (Debris mitigation as a licence condition)

Script: `analysis/ch12_debris.py` (rerun 2026-12-04 on the iodine baseline; output `analysis/ch12_debris.json`). It reproduces NUMBERS.md H4 (asserts agreement to 0.011) before computing anything new. Inputs: orbit.yaml (513 km, i 97.39°, T-0 2026-08-20), prop.yaml (B = 77.9 kg/m², 0.378 kg iodine, Isp 1165 s, 0.80 mN, 20-min arcs, 12.0 kg dry; former 0.400 kg, Isp 220–196 s, 0.145 kg active-phase use held as constants for the former-example rows), geometry.yaml (bus 0.100 × 0.226 × 0.366 m), SpaceCDF `physics/disposal.py` and `physics/debris.py` (MIT). Labels: C calculated, E estimated, A assumed, R read.

| Quantity | Value | Unit | Label | Inputs / method | Independent check |
|---|---|---|---|---|---|
| Natural decay from 513 km, mean / solar minimum | 4.95 / 14.15 | yr | C | Orbit-averaged Gauss, CIRA-72, ×0.35, to 120 km, RK45 (rtol 1e-8) | Equals H4; prop.yaml 5.0 / 14.2; adaptive ODE solve and trapezoid quadrature of ∫B/(ρ√(μa))da both 4.951 / 14.145 (review 2026-12-03) |
| Disposal Δv 513 → 513 × 390 km | 34.32 | m/s | C | vis-viva | Angular-momentum route 34.32; linearised 33.94 (1.1 % low) |
| Residual lifetime, mean / solar minimum | 1.46 / 4.17 | yr | C | as above | Bracket: circular 390 km 0.54 yr, circular 451.5 km 1.71 yr; L2 H3 1.46 / 4.17 |
| Margin to 5 yr at solar minimum | 0.83 (17 %) | yr | C | 5 − 4.169 | L2 H3b 16.6 % |
| Ratio solar-min / mean (natural) | 2.857 | — | C | — | Exact time-rescaling limit 1/0.35 = 2.857. The drafting version (explicit Euler, 0.2 % of a per step) gave 2.836 and lifetimes 1.3 % long (5.01 / 14.22 / 1.51 / 4.23); replaced by RK45 in review |
| Closed-form lifetime at 513 km (single scale height) | 5.29 | yr | C | t = BH/(ρ₀√(μa)), ρ₀ 5.683e-13, H 63.822 km | Must exceed integrated 4.95 (H shrinks below 500 km): +6.8 % |
| Closed-form vs integrated at 450 km (Problem 6) | 1.82 / 1.67 | yr | C | same | same sign |
| Initial decay rate at 513 km | 0.033 | km/day | C | ρ₀√(μa)/B | equals H4 check |
| Altitude meeting 5 yr: mean / solar min | 513.6 / 452.8 | km | C | bisection | Fig 12.1 crossing |
| Altitude meeting 25 yr: mean / solar min | 613.4 / 547.6 | km | C | bisection | Fig 12.1 crossing |
| Perigee, Δv for 5.0 yr solar min | 405.8 km, 29.87 m/s | — | C | bisection | prop.yaml 405 km / 30.1 m/s (0.8 % apart) |
| Perigee, Δv for 4.0 yr solar min (Problem 1) | 386.5 km, 35.31 m/s | — | C | bisection | Δv monotonic in perigee |
| Disposal as arcs: Δv/η_apsis; arcs of 0.0776 m/s; days at one arc per orbit | 35.60 m/s; 459.1; 30.1 | — | C | η_apsis 0.964 (20-min arc, 76.2°) | S5 I-rows: 35.60 m/s, 459 arcs, 30.1 d |
| Disposal iodine 390 km, rocket eq. at 1165 s / simulator 213 mg per arc | 38.4 / 97.8 | g | C | from 12.351 kg (12.378 less 24.64 m/s active phase) | S5 Ch 10: 38 g / about 98 g |
| 4.0-yr design (Problem 1): arcs, iodine rocket / simulator | 36.63 m/s; 472.3 arcs; 39.5 / 100.6 g | — | C | same | 13 more arcs, 1.1 g more |
| Iodine capability; disposal fraction | 354.3 m/s; 0.10 | — | C | 1165 s, 12.378 / 12.0 kg | S5 Ch 10 354.3 |
| Former propellant 390 km at Isp 205 / 196 s (kept as former example) | 0.207 / 0.217 | kg | C | rocket eq. from 12.255 kg (former 12.40 − 0.145) | former prop.yaml 0.211 kg blowdown-integrated lies between |
| Perigee sensitivity | 3.58 | km/(m/s) | C | 123 km / 34.32 | 4r/v = 3.62 km/(m/s) linear |
| Reserve 1.1 × Δv flown as arcs | 39.16 | m/s | C | 1.1 × 35.60 | prop.yaml policy ≥ 40 m/s (former 1.1 × 34.32 = 37.75, ≥ 38) |
| Perigee and residual after 30 m/s, about 401 arcs (Problem 8) | 405.3 km; 4.97 yr | — | C | inverse vis-viva; integrator | consistent with 5.0-yr point at 29.87 m/s |
| SpaceCDF natural decay from T-0 + 2 yr, strong / nominal / weak cycle 26 | 6.95 / 8.62 / 15.03 | yr | C | NRLMSIS 2.1 global-mean table, SWPC prediction, A = 0.070 m², C_D 2.2, 12.0 kg | Second model (independent density) |
| F10.7 at T-0 + 2 yr (nominal) | 87.4 | sfu | R | SpaceCDF `f107_at` | — |
| SpaceCDF circular 390 km / 451.5 km from T-0 + 2 yr (nominal; weak) | 1.70 / 5.38; 1.70 / 5.78 | yr | C | as above | brackets the eccentric orbit |
| Eccentric / circular-at-mean-altitude ratio (CIRA-72) | 0.853 | — | C | 1.459 / 1.71 | — |
| SpaceCDF estimate, disposal orbit, nominal / weak | 4.59 / 4.93 | yr | E | ratio × circular result | basis: ratio from CIRA-72 applied to NRLMSIS (estimate) |
| NRLMSIS sustained F10.7 = 70: natural / disposal orbit | 33 / 7.2 | yr | R | quoted from prop.yaml | not recomputed (upper bounds) |
| Screening flux ≥ 10 cm at 513 km | 5.18 × 10⁻⁶ | m⁻² yr⁻¹ | E | SpaceCDF screening spatial density × 10 km/s | — |
| P_c (> 10 cm), 2 yr, 0.070 m² | 7.25 × 10⁻⁷ | — | E | 1 − exp(−FAt) | linear FAt identical to 3 figures |
| P_c (< 10 cm), 2 yr | 3.63 × 10⁻⁵ | — | E | 50:1 ratio | — |
| P_c (> 10 cm), tumbling 0.214 m² (L2 S1a) | 2.22 × 10⁻⁶ | — | E | same | scales with area |
| P_disposal (block model) | 0.8552 | — | C + A | [ASSUMPTION: unit R 0.95/0.97/0.97/0.95/0.97/0.96, Table 12.5] | log-sum 0.8552; limiting cases |
| Product of the five non-thruster blocks | 0.8908 | — | C | — | < 0.90 so thruster alone cannot reach 0.90 |
| P_disposal with two thrusters | 0.8894 | — | C | parallel 0.96 | — |
| AOCS block R needed for 0.90 | 0.9998 | — | C | 0.90 × 0.95 / 0.8552 | — |
| Casualty expectation (screening) | 2.69 × 10⁻⁵ (1 in 37 224) | — | E + A | SpaceCDF `reentry_casualty`, 14 /km², [ASSUMPTION: component list of Ch 12 §12.6] | DCA 1.9189 m² × 14e-6 = 2.686e-5; same as analysis/ch10_insurance_mpl.json |
| Debris casualty area | 2.31 | m² | E | 3 counted fragment groups | — |
| Smallest dimension | 10.0 | cm | R | geometry.yaml | D9 limit 10 cm |
| Ground-track latitude limit | 82.61 | deg | C | 180 − 97.39 | — |

Assumptions: planned end of operations at T-0 + 2 years (prop.yaml active phase; D2 X-07/X-08); operational life for P_c = 2 years.

### From `analysis/NUMBERS_ch13.md` (Chapter 13)

### NUMBERS — Chapter 13 (Operating under licence and closing out)

Script: `analysis/ch13_ops_calendar.py` (run 2026-12-01; output `analysis/ch13_ops_calendar.json`). Reads `00_baseline_check.json` (H3) and `ch12_debris.json` (D1). All dates are arithmetic on T-0 = 2026-08-20 (orbit.yaml).

Assumptions: [A1] operational at T-0 + 28 d (O1 Ch 15: 2–4 weeks; equals D2 CRR 2026-09-17); [A2] end of operational life T-0 + 2 yr (prop.yaml active phase; D2 X-07/X-08); [A3] end-of-life planning decision 6 months before A2; [A4] decommissioning 14 days after A2; [A5] residual lifetimes from Ch 12 counted from decommissioning (365.25 d/yr).

| Quantity | Value | Rule / input | Check |
|---|---|---|---|
| ISED operational switch | 2026-06-21 | N2 s. 9, T-0 − 60 d | equals H5 |
| RSSSA launch report | 2026-07-06 | RSSSR s. 22, T-0 − 45 d | equals ch05 C5.4 |
| Operational (A1) | 2026-09-17 | T-0 + 28 d | equals D2 CRR |
| RSSSA operational report | 2026-10-08 | s. 23(1), +21 d | — |
| Annual reports and fees | 2027-03-31, 2028-03-31, 2029-03-31 | N2 ss. 19.2, 20 | — |
| ISED notice and RSSSA discontinuation notice | 2028-02-20 | N2 s. 19.3; RSSSR s. 12(f) | 182 days before EOO (≥ 6 calendar months) |
| End of operational life | 2028-08-20 | A2 | equals ch05 C5.4 end of active phase |
| Decommissioning | 2028-09-03 | A4 | — |
| ISED final report | 2028-11-02 | +60 d | 60-day check |
| Earliest raw-data notice / deletion (last scenes acquired 2028-08-20) | 2029-08-20 / 2029-11-20 | RSSSR s. 17 | 12 + 3 = 15 months |
| Command records may be discarded | 2029-09-03 | s. 16, 1 yr | — |
| Re-entry, mean / solar minimum | 2030-02-18 / 2032-11-04 | 1.459 / 4.169 yr after decommissioning | — |
| Five-year limit | 2033-08-20 | EOO + 5 yr | margin 289 d = 303 d (0.831 yr) − 14 d |
| Yearly decay reviews before solar-min re-entry | 4 (2029-09-03 … 2032-09-03) | EOL-003 Step 7 | — |
| Days from ISED notice to D2 ELR | 183 | D2 X-07 ELR 2028-08-21 | — |
| Days D2 MCR precedes final report due | 17 | D2 MCR 2028-10-16 | — |
| PFD excess at PA LOW (1 W): SAFE / LOW / HIGH rung | 21.8 / 12.2 / 9.2 dB | H3 rows, PA LOW | = NOMINAL excess − 3.0 dB (10 log 2) |
| Problem 1, 20 dB attenuator margins (1 / 2 / 5 W): SAFE | −1.8 / −4.8 / −8.8 dB | H3 + 20 dB | — |
| Problem 1: LOW rung | 7.8 / 4.8 / 0.8 dB | | |
| Problem 1: HIGH rung | 10.8 / 7.8 / 3.9 dB | | 5 W vs 2 W differs by 3.98 dB |
| Sixth station from 2027-06-01: RSSSA / ISED by | 2027-03-03 / 2027-01-26 | 90 d (s. 7); 126 d planning allowance | — |
| Problem 3 (from 2028-03-01): RSSSA / ISED by | 2027-12-02 / 2027-10-27 | same | — |
| Problem 6: notice days if decision 2028-05-20 | 92 (shortfall 90) | N2 s. 19.3 | earliest compliant disposal 2028-11-20 |
| Problem 7: notice / deletion earliest (catalogued 2028-08-22) | 2029-08-22 / 2029-11-22 | RSSSR s. 17 | — |

Sourced values (not computed): RSSSR Schedule 2 maximum penalties for a non-individual: s. 15(1)(b) $25 000; s. 23(2) $15 000 (CA-RSSSR, current to 2026-11-12).

### From `analysis/NUMBERS_ch14.md` (Chapter 14)

### NUMBERS — Chapter 14 (The EOSAT-1 compliance case) and Appendices B, E

Script: `analysis/ch14_compliance_case.py` (run 2026-12-03; outputs `ch14_compliance_case.json`, `ch14_register.md`, `ch14_register.csv`). Reads `00_baseline_check.json`, `ch03_registration.json`, `ch05_filing.json`, `ch12_debris.json`, `ch13_ops_calendar.json`. Review dates from D2 EOSAT1_EXTENSIONS X-07 [ASSUMPTION of D2].

| Quantity | Value | Method / input | Check |
|---|---|---|---|
| Register entries | 44 | data in script | class counts sum to 44 |
| By class: closed / planned / open / finding / n/a | 7 / 11 / 7 / 18 / 1 | counts | crosstab by area in `area_by_class` reproduces Table 14.1 rows |
| Entries closing at CDR | 15 | counts by gate | gate counts sum to 44 |
| Plan A: API / ISED application by | 2024-08-20 / 2025-02-19 | RR 9.1; +183 d | equals ch01 A1/A2 and ch05 text |
| Plan B: API no earlier than / ISED application by | 2025-08-16 / 2026-02-15 | H5 | API lead 1.01 yr (ch05) |
| Latest starts: RSSSA / ISED / op switch / launch report | 2025-12-23 / 2026-02-15 / 2026-06-21 / 2026-07-06 | H5; RSSSR s. 22 | earliest = RSSSA (critical) |
| Days after CDR (2025-03-17) | 281 / 335 / 461 / 476 | date difference | — |
| RSSSA before ISED application | 54 d | — | 240 − 186 = 54 |
| Plan A application before CDR | 26 d | — | equals ch01 finding |
| CDR slipped 10 months; RSSSA float | 2026-01-17; −25 d | calendar months | — |
| UniSat-1 entries remaining (no RSSSA) | 36 | 44 − 8 | — |
| Stale-rule flags (as-of year < 2025) | 7 (R02–R07, R09) | regex on as-of field | — |
| EIRP at NOMINAL | 6.01 dBW | H3 | 10 log 2 + 3.0 |
| EIRP at E-5 caps SAFE / LOW / HIGH | −18.8 / −9.2 / −6.2 dBW | 10 log P + 3 dBi | caps from H3 |
| ITU altitude range filed | 503–530 km | ch05 C5.1 | orbit.yaml comment |
| UN register apogee / perigee / period | 495 km / 493 km / 94.5 min | ch03 recommended | difference to ITU apogee 35 km |
