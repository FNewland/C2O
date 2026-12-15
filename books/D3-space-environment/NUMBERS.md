# D3 — Number log

Every computed or assumed number in *The Space Environment and Its Effects* is recorded here with its value, unit,
script, inputs, date and independent check. Labels: **C** calculated, **E** estimated (basis given), **A** assumed
(`[ASSUMPTION: …]`). Text and scripts must agree; rerun the scripts before quoting.

Configuration read: `sim/configs/eosat1/` as on disk 2026-12-01 (orbit.yaml TLE epoch 2026-08-20T12:00:00Z,
`subsystems/prop.yaml`, `subsystems/aocs.yaml`, `manual/04_obdh.md`) and the simulator source
`sim/packages/smo-simulator/src/smo_simulator/models/obdh_basic.py` (SEU model constant).

## Baseline pass — `analysis/00_baseline_check.py`, run 2026-12-01

Run: `python3 analysis/00_baseline_check.py --json analysis/00_baseline_check.out.json` (numpy 2.5, sgp4 2.27,
pymsis 0.13.0 with NRLMSIS 2.1). Full output: `analysis/00_baseline_check.out.json`.

### Inputs read from the configuration

| Input | Value | Source |
|---|---|---|
| TLE mean motion | 15.24 rev/day | orbit.yaml `tle_line2` |
| Nominal altitude | 513 km | orbit.yaml `altitude_km` |
| Inclination | 97.39° | orbit.yaml `inclination_deg` |
| Ballistic coefficient $B = m/(C_D A)$ | 77.9 kg/m² | prop.yaml decay-method comment |
| Residual magnetic dipole | [0.008, −0.005, 0.006] A·m² (magnitude 0.0112) | aocs.yaml `disturbances.residual_dipole_am2` |
| Simulator SEU rate | 1.5 × 10⁻⁴ s⁻¹ (whole OBC) | obdh_basic.py `seu_prob = 0.00015 * dt` |
| EDAC RAM per OBC | 256 MB | manual/04_obdh.md §2.1 |
| Active phase | 2 years | prop.yaml ΔV budget ("2-yr active phase") |

### H1 — Orbit geometry (C)

| Quantity | Value | Unit | Check |
|---|---|---|---|
| Semi-major axis from mean motion (Kepler) | 6871.9 | km | Equals O1 NUMBER_LOG 6871.9 km ✓ |
| Period | 94.49 | min | Equals O1 NUMBER_LOG 94.49 min (1440/15.24) ✓; Kepler with $a = R_E + 513$ km gives 94.88 min, the 0.4 % gap being the difference between mean geodetic altitude and $a - R_E$ (NUMBER_LOG note) |
| Circular speed | 7.616 | km/s | $\sqrt{\mu/a}$; limiting check 7.613 km/s at 500 km in D1 §7.2 ✓ |
| Mean speed relative to the corotating atmosphere (ram speed) | 7.685 | km/s | Higher than inertial speed because the retrograde 97.4° orbit moves against Earth rotation; $\Delta v \approx \omega_E r \cos i$-order (0.07 km/s) ✓ |
| Orbits in the 2-year active phase | 11 133 | — | 2 × 365.25 × 15.24 = 11 132 ✓ |
| WGS-84 geodetic altitude along the TLE track (24 h) | 495.9–523.0, mean 505.8 | km | **Discrepancy:** the simulator's `_eci_to_lla` uses an ellipsoid with a 6371 km equatorial radius and WGS-84 flattening, which reads about 7 km high; orbit.yaml's "503–530 km, mean 513 km" is relative to that surface. Open question Q1 in PLAN.md. |

### H2 — Geomagnetic field along the orbit, simulator dipole model (C)

| Quantity | Value | Unit | Check |
|---|---|---|---|
| \|B\| minimum / mean / maximum over 24 h | 24.9 / 38.1 / 50.1 | µT | Centred-dipole closed form at the mean radius: equator 24.9 µT, pole 49.9 µT; ratio pole/equator = 2 exactly for a dipole ✓ |
| Residual-dipole torque $\lvert m\rvert \lvert B\rvert$, range | 2.8 × 10⁻⁷ – 5.6 × 10⁻⁷ | N·m | aocs.yaml comment "residual dipole ≈ \|m\|·B ≈ 5e-7 N·m" ✓ |

The simulator's field is a tilted dipole (`smo_common.attitude.igrf_dipole_eci`, $B_0$ = 31.2 µT, pole at
colatitude 9.41°, east longitude −72.7°). Chapter 13 compares it with IGRF-14 along the same track (planned
script `analysis/13_igrf_vs_dipole.py`); the dipole misses the South Atlantic Anomaly minimum entirely, which is
a teaching point.

### H3 — Natural decay lifetime from 513 km (C)

| Case | Lifetime | Unit | Check |
|---|---|---|---|
| CIRA-72 exponential, mean activity (prop.yaml method reproduced) | 4.95 | yr | prop.yaml records 5.0 yr; O1 §19.5.1 reproduction 4.95 yr ✓ |
| CIRA-72 × 0.35, solar minimum (prop.yaml method) | 14.15 | yr | prop.yaml records 14.2 yr; O1 reproduction 14.15 yr ✓ |
| Closed form $\tau \approx H B/(\rho\sqrt{\mu a})$ (D1 §7.3.3), mean | 5.29 | yr | Within 7 % of the integration; the closed form ignores the scale-height change below 500 km ✓ |
| Decay rate at 513 km, CIRA mean | 12.1 | km/yr | $\rho$(513 km) = 5.68 × 10⁻¹³ kg/m³; prop.yaml design case 6.45 × 10⁻¹³ = 1.136 × this ✓ |
| NRLMSIS 2.1 global mean, sustained F10.7 = 70, Ap = 15 | 27.7 | yr | prop.yaml cross-check quotes 33 yr; same order, different averaging (see note) |
| NRLMSIS 2.1 global mean, sustained F10.7 = 140 | 5.28 | yr | prop.yaml cross-check quotes 4.7 yr; within 12 % |
| NRLMSIS 2.1 global mean, sustained F10.7 = 200 | 2.35 | yr | Monotonic in F10.7 as expected; ρ(513) rises 16× from F70 to F200 |

Note: the global mean here is a cos-latitude-weighted average over 15° longitude × 5° latitude at four dates
(equinoxes and solstices), Ap = 15. The configuration's cross-check does not record its averaging or Ap, so the
two NRLMSIS routes are not expected to agree closely; Chapter 14 states its averaging and the editor should align
prop.yaml's comment or this volume (open question Q2). `[ASSUMPTION: Ap = 15 throughout the decay]`

### H4 — Atomic-oxygen ram fluence over the 2-year active phase (C)

NRLMSIS 2.1 sampled on the SGP4 track (24 h, 30 s steps) at constant F10.7, Ap = 15; flux on a ram-facing
surface $= n_O v_{rel}$; Kapton H erosion yield 3.0 × 10⁻²⁴ cm³/atom (Banks, de Groh & Miller 2004).

| F10.7 | Mean $n_O$ (m⁻³) | O mass fraction | Ram flux (atoms cm⁻² s⁻¹) | 2-yr fluence (atoms/cm²) | Kapton H erosion (µm) |
|---|---|---|---|---|---|
| 70 | 2.4 × 10¹² | 0.82 | 1.9 × 10¹² | 1.2 × 10²⁰ | 3.5 |
| 140 | 1.6 × 10¹³ | 0.91 | 1.2 × 10¹³ | 7.8 × 10²⁰ | 23 |
| 200 | 3.7 × 10¹³ | 0.89 | 2.9 × 10¹³ | 1.8 × 10²¹ | 54 |

Check (independent route): CIRA-72 mean density at 513 km × O mass fraction 0.9 `[ASSUMPTION]` ÷ $m_O$ gives
$n_O$ = 1.9 × 10¹³ m⁻³, flux 1.5 × 10¹³ cm⁻² s⁻¹, fluence 9.3 × 10²⁰ cm⁻², erosion 28 µm, within 20 % of the
F10.7 = 140 row ✓. Engineering reading: a 25 µm (1 mil) unprotected Kapton outer layer on a ram face is consumed
in two years at moderate activity; the mission's real exposure depends on the solar-cycle phase over 2026–2028
(declining Cycle 25), which Chapter 10 treats with the observed and predicted F10.7 series.

### H5 — SEU rate and EDAC scrubbing (C, on the simulator's SEU model)

| Quantity | Value | Unit | Check |
|---|---|---|---|
| Upsets per day, whole OBC RAM (simulator constant) | 12.96 | day⁻¹ | 1.5 × 10⁻⁴ × 86 400 ✓ |
| Implied per-bit upset rate over 256 MB | 6.0 × 10⁻⁹ | bit⁻¹ day⁻¹ | To be compared in Chapter 7 with the SEE-rate tool for a named memory part; the simulator applies it uniformly in time, though its comment calls it an SAA model (see EOSAT1_EXTENSIONS.md X-6) |
| Expected double-upset words, scrub every 1 h | 1.9 × 10⁻⁵ | yr⁻¹ | Analytic $\lambda^2 T Y/(2W)$, $W$ = 6.7 × 10⁷ 32-bit words `[ASSUMPTION: SEC-DED per 32-bit word]` |
| Expected double-upset words, scrub every 1 day | 4.6 × 10⁻⁴ | yr⁻¹ | Analytic |
| Expected double-upset words, scrub every 30 days | 1.4 × 10⁻² | yr⁻¹ | Monte Carlo per interval 1.5 × 10⁻³ vs analytic 1.1 × 10⁻³ (4000 trials, 6 events; statistical ±40 %) ✓ |
| Expected uncorrectable words over 2 years with no scrubbing | 0.67 | — | Monte Carlo 0.666 (4000 trials) ✓ |

Reading: at the simulator's rate, a daily background scrub makes uncorrectable errors negligible
(about one per 2000 years), while no scrubbing gives roughly even odds of one uncorrectable word in the active
phase. The result scales with $\lambda^2$, so the real rate from Chapter 7 matters more than the scrub period.

### H6 — TID margin, bounding estimate (E, carried from D1; not yet a D3 calculation)

D1 Ch. 7 Table 7.6.1 records, from Alena (2022), 0.33 krad(Si)/yr behind 5 mm Al at 500 km × 89° and 6.7 krad/yr
behind 1 mm Al at 500 km × 51°. Taking the higher value as an upper bound for EOSAT-1 behind a CubeSat wall,
2 years × 6.7 × radiation design margin 2 = 27 krad(Si), against 300 krad(Si) for the GR712RC LEON3FT processor
(Frontgrade Gaisler product page) `[EXTENSION X-2]`. The processor is not the TID driver; the COTS SDRAM, flash and
power parts are. **Status:** to be replaced by the dose-depth tool (`tools/raddose/`, Chapter 6) with AP-8/AE-8
for the TLE orbit; the D1 table values must be rechecked against the Alena PDF (NTRS fetch failed on 2026-12-01).


---

# Merged per-chapter number logs (review pass, December 2026)

The drafting agents wrote per-chapter files in `analysis/`; they are appended here by chapter and left in place. Provisional design-review numbers in them have been replaced by the final identifiers of Appendix G. Table numbers in Chapters 5, 7, 8, 9 and 10 moved by one or two where the review added captions to the worked-example tables; the number logs refer to quantities, not table numbers, so no entry changed.

## From `analysis/NUMBERS_ch01.md` (Chapter 1)

## NUMBERS — Chapter 1 (The Sun, the solar cycle and space weather)

Script: `analysis/ch01_activity_cases.py` (output `ch01_activity_cases.out.json`), run 2026-12-01 with Python 3.13,
numpy 2.x. Data cached 2026-12-01 in `analysis/data/`: GFZ Kp/ap/Ap/SN/F10.7 file (to 2026-11-30), NRCan
`fluxtable.txt` (to 2026-12-01), SWPC `predicted-solar-cycle.json` (2026-05 to 2030-12) and
`observed-solar-cycle-indices.json`. Labels: C calculated, E estimated, A assumed.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| F10.7 observed, 2026-08-20 (daily, 20 UT) | 124.7 | sfu | C | GFZ file | NRCan fluxtable 20:00 UT value 124.7 sfu (second archive) ✓ |
| F10.7 adjusted, 2026-08-20 | 127.7 | sfu | C | GFZ | ratio obs/adj 0.977, consistent with August Sun–Earth distance ✓ |
| 81-day centred mean F10.7 obs / adj at epoch | 116.4 / 119.0 | sfu | C | GFZ, 81 days, no gaps | adj/obs ratio over the window 1.022 ✓ |
| Obs/adj ratio, 1st and 99th percentiles of record | 0.967 / 1.034 | — | C | GFZ | theory $(1\pm e)^{-2}$ with e = 0.01671: 0.967 / 1.034 ✓ |
| Solar flux at perihelion / aphelion | 1407.7 / 1316.6 | W/m² | C | TSI 1361 W/m² (simulation.yaml; ECSS-E-ST-10-04 cl. 6.1.2.1), e = 0.01671 (perihelion 0.98329 AU, aphelion 1.01671 AU, as Ch. 12) | ECSS-E-ST-10-04 Table 6-2: 1407 / 1316 W/m² ✓ |
| Perihelion/aphelion change (Problem 1.8) | 6.9 | % | C | as above | $(1.01671/0.98329)^2 - 1$ = 6.9 % (hand) ✓ |
| Cycle 24 fit F10.7adj = a + b·SN (133 months) | a = 65.9, b = 0.649 | sfu, sfu | C | GFZ monthly means Dec 2008–Dec 2019 | r = 0.967, rms 7.1 sfu; intercept close to ECSS eq. 6-2 constant 63.7 ✓ |
| ECSS eq. 6-2 bias / rms vs Cycle 24 data (SN v2) | +5.4 / 11.7 | sfu | C | eq. 6-2, GFZ | at SN = 100: eq. 6-2 145.4, fit 130.8 sfu (hand check of eq. 6-2: 63.7 + 72.8 + 8.9) ✓ |
| Cycle 25 minimum (13-month smoothed SN v2) | 2019.96, 1.8 | yr, — | C | GFZ, standard 13-month smoothing | — |
| Cycle 25 maximum | 2024.79, 160.9 | yr, — | C | GFZ (smoothing centred to 2026.375) | ECSS eq. B-1 predicts 2024.5 ✓ (0.29 yr) |
| Cycles 17–24 mean amplitude ± sd | 200 ± 51 | — | C | GFZ smoothed SN v2 | Cycle 24 max 116.4 equals ECSS Table B-2 ✓ |
| Cycles 17–24 mean length ± sd, range | 10.8 ± 0.9; 9.7–12.6 | yr | C | GFZ | ECSS Table B-2: min dates within 0.29 yr, max dates within 0.31 yr (median 0.085), lengths within 0.2 yr ✓ |
| Active period, Cycle 25 (ECSS eq. B-1) | 2022.0–2029.0 | yr | C | ECSS-E-ST-10-04 Annex B.1 | observed peak gives 2022.29–2029.29 |
| Kp intervals 1957–2025 | 201 616 | — | C | GFZ | 69 yr × 2922 intervals/yr ≈ 201 600 ✓ |
| Kp ≥ 5− (G1+) share; per year | 6.46 %; 189 | %, yr⁻¹ | C | GFZ | class shares sum to 100 % ✓ |
| Kp ≥ 7− (G3+) share; per year | 0.77 %; 22.6 | %, yr⁻¹ | C | GFZ | — |
| Kp ≥ 9− (G5) share; per year | 0.049 %; 1.4 | %, yr⁻¹ | C | GFZ | — |
| Kp median | 2 | — | C | GFZ | — |
| Days Ap ≥ 50: Cycle 24 / Cycle 25 to 2026-11-30 | 20 of 4017 / 37 of 2557 | days | C | GFZ | — |
| Largest Ap in Cycle 25 | 271 (2024-05-11, Kp 9o) | — | C | GFZ | next: 2026-01-20 (144), 2025-11-12 (137), 2024-08-12 (127), 2024-10-11 (116) |
| Record daily Ap since 1932 | 280 (1960-11-13) | — | C | GFZ | — |
| Cycle 25 daily F10.7 max; days > 200 sfu; days < 70 sfu | 400.7; 7.2 %; 4.8 % | sfu, % | C | GFZ | — |
| Cycle 25 81-day mean range | 69.1–227.2 | sfu | C | GFZ | — |
| 81-day mean range since 1957; share > 200; share < 70 | 65.8–278.4; 9.6 %; 5.3 % | sfu, % | C | GFZ | — |
| Same-phase (max + 1.85 to 3.85 yr) highest 81-day mean, cycles 19–24 | 182.3, 159.9, 222.3, 227.5, 147.1, 98.8 | sfu | C | GFZ, Table 1.2 maxima | — |
| Observed monthly F10.7 Aug/Sep/Oct/Nov 2026 | 116.4 / 106.5 / 109.0 / 109.7 | sfu | C | GFZ | predicted 124.9 / 123.8 / 122.9 / 123.0; Sep below 75 % band (110.1–134.7) |
| Predicted F10.7, active phase Aug 2026–Jul 2028 | 124.9 → 88.8, mean 109.0 | sfu | C | SWPC JSON | — |
| 75 % band over active phase, min / max | 78.6 / 135.8 | sfu | C | SWPC | — |
| 3-month centred mean of prediction, active phase | 90.2–123.9 | sfu | C | SWPC | — |
| Predicted F10.7, design life Aug 2026–Jul 2029 | 124.9 → 77.1, mean 99.9; band min 68.1 | sfu | C | SWPC | — |
| Predicted F10.7, 2-yr slip Aug 2028–Jul 2030 | mean 77.8; 71.6–87.5; band 67.8–103.0 | sfu | C | SWPC | — |
| Problem 1.1: 81-day mean at 2024-05-11; daily; previous day | 177.1; 213.7; 223.4 | sfu | C | GFZ | — |
| Problem 1.2: fit at SN = 82.4; SWPC predicted | 119.4; 124.9 | sfu | C | fit, SWPC | difference 5.5 sfu < rms 7.1 ✓ |
| Problem 1.3: 81-day range and mean, Dec 2019–Nov 2022 | 69.1–137.1, 91.5 | sfu | C | GFZ | — |
| Problem 1.7: expected Kp ≥ 7− intervals in 2 yr | 45 | — | C | climatology | — |
| X-5 activity cases | 70 / 140 / 200, Ap 15 | sfu | A | series baseline | ECSS Table 6-3 long-term 65/140/250, Ap 0/15/45 → finding D3-DR-01 |
| prop.yaml drag design case | ≈150 | sfu | A (config) | prop.yaml | lies between mean and high case ✓ |

Notes. The F10.7 regression uses adjusted flux and SN version 2. Percentages of Kp classes use rounding of Kp to
the nearest integer (5−, 5o, 5+ → 5). "Same phase" windows are measured from the smoothed maxima of Table 1.2.

## From `analysis/NUMBERS_ch02.md` (Chapter 2)

## NUMBERS — Chapter 2 (Earth's magnetic field and the magnetosphere)

Script: `analysis/ch02_igrf_track.py` (output `ch02_igrf_track.out.json`), run 2026-12-01. Inputs: orbit.yaml TLE
(SGP4 2.27, 24 h at 30 s, WGS-84 geodetic conversion in `ch01_04_common.py`); IGRF-14 coefficients from the
`ppigrf` 2.1.0 package (`IGRF14.shc`); IRBEM through SpacePy 0.7.0 (`get_Lm`, IGRF internal field, extMag '0';
IRBEM's IGRF ends at 2025.0 and is used at 2025 for later dates); simulator dipole constants from NUMBERS.md H2.

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| IGRF-14 g₁⁰, g₁¹, h₁¹ at 2026-08-20 | −29 329, −1394, 4510 | nT | C (interpolated in IGRF14.shc) | — |
| Dipole B₀ (6371.2 km); moment | 29.71; 7.68 × 10²² | µT; A m² | C | M = 4πa³B₀/µ₀ (hand) ✓ |
| North geomagnetic pole; tilt | 80.86° N, 72.83° W; 9.14° | deg | C | ECSS cl. 5.1.2 "around 11°" (older value); simulator 9.41° colatitude, −72.7° E |
| Moment 2000; decline 2000–2026 | 7.79 × 10²²; 0.52 % per decade | A m²; % | C | — |
| Dipole field at mean radius 6871.9 km: equator / pole | 23.66 / 47.32 | µT | C | ratio 2.000 ✓ (limiting case) |
| Attenuation of degree-13 field / dipole field at 513 km | 0.31 / 0.79 | — | C | $(a/r)^{n+2}$ (hand) ✓ |
| Track WGS-84 altitude min/mean/max | 495.9 / 505.8 / 523.0 | km | C | NUMBERS.md H1 ✓ |
| IGRF-14 \|B\| on track min/mean/max | 18.33 / 36.19 / 51.76 | µT | C | track min ≥ global min at 513 km (18.18) ✓ |
| Simulator dipole \|B\| on track min/max | 24.90 / 50.06 | µT | C | NUMBERS.md H2: 24.9 / 50.1 ✓; ratio 2.01 |
| Simulator dipole minus IGRF, rms; max (location) | 6.34; +18.19 at 54.7° S, 7.0° E (81 % of local field) | µT | C | — |
| Simulator B₀ scaled to 6371.2 km; excess over IGRF | 31.30; 5.4 % | µT; % | C | 31.2 × (6378.137/6371.2)³ (hand) ✓ |
| IRBEM vs ppigrf \|B\| on track, rms | 54 | nT | C | IGRF-13/2025 vs IGRF-14/2026 difference, 0.15 % |
| \|B\| at 513 km over sphere min/max | 18.18 / 51.88 | µT | C | — |
| SAA minimum 2026 (0.1° refine) | 22.2° S, 59.7° W, 18.18 µT | — | C | — |
| Area at 513 km with \|B\| < 23 µT | 13.2 | % | C | — |
| Time in SAA core (\|B\| < 23 µT); minutes per day | 9.3; 134 | %; min | C | — |
| SAA passes per day; mean, longest | 12; 11.2, 16.0 | —; min | C | ~15 orbits/day, SAA crossed on ~12 ✓ |
| Time L > 4 / L < 2 / 2–4 / > 10 | 33.1 / 47.7 / 19.2 / 16.8 | % | C | uniform magnetic latitude: 33.3 % for \|λ\| > 60° ✓ |
| High-latitude passes (L > 4) per day; mean duration | 31; 15.4 | —; min | C | 2 × 15.24 = 30.5 ✓ |
| IRBEM negative-Lm flag share | 27.8 | % | C | — |
| Minimum Lm on track | 0.97 | — | C | Lm < 1 possible where B exceeds dipole value |
| SAA drift 1900→2025 | 19.6° S 34.9° W → 22.3° S 59.3° W; −0.195°/yr lon | deg | C | NASA reports westward drift and splitting (EVANS2020) ✓ qualitative |
| SAA drift 2000–2025: lon, lat, Bmin rates | −0.244 °/yr, +0.008 °/yr, −23.8 nT/yr | — | C | ECSS 9.2.1.1e uses 0.3°/yr (first approximation) |
| SAA drift 1950–2025 | 43.6° W → 59.3° W (0.21°/yr) | deg | C | — |
| SAA movement in 5 yr: IGRF rate / ECSS rate | 136 / 167 | km | C | — |
| Station invariant latitude at 110 km: Iqaluit, Inuvik, Svalbard, Troll, O'Higgins | 70.6, 70.9, 76.1, 63.6, 51.4 | deg | C | field-line apex by tracing: 9.0, 9.4, 17.4, 5.0, 2.5 R_E vs Lm 9.07, 9.37, 17.44, 5.07, 2.57 (within 0.1) ✓ |
| 30 MeV p, L = 1.3: B_eq, r_g, T_g, T_b(45°), T_d | 13 522 nT, 59.0 km, 5.0 ms, 0.40 s, 65.8 s | — | C | small-α bounce 0.568 s vs limit 4LR_E·1.30/v = 0.582 s (2.3 %) ✓ |
| 10 MeV p, L = 1.2 | 17 192 nT, 26.7 km, 3.9 ms, 0.62 s, 211.6 s | — | C | — |
| 1 MeV e⁻, L = 4.5 | 326 nT, 14.5 km, 0.32 ms, 0.36 s, 839 s | — | C | — |
| Loss cone at 100 km: L = 1.3 / 1.2 | 37.5 / 45.1 | deg | C | surface values 36.3 / 43.4 (lower, as expected) ✓ |
| Mirror point of α_eq = 45° on L = 1.3: latitude, altitude | 23.1°, 633 km | — | C | — |
| Largest α_eq reaching EOSAT-1 mean radius on L = 1.3 | 43.0 | deg | C | between loss cone and 45° case ✓ |
| L = 2 foot latitude | 45.0 | deg | C | arccos √(1/2) exact ✓ |

## From `analysis/NUMBERS_ch03.md` (Chapter 3)

## NUMBERS — Chapter 3 (Trapped radiation belts and the SAA)

Script: `analysis/ch03_trapped_spectra.py` (output `ch03_trapped_spectra.out.json`), run 2026-12-01. Inputs: orbit.yaml
TLE, SGP4 7 days at 60 s (10 080 points), WGS-84 geodetic; AP-8 MIN/MAX and AE-8 MAX/MIN through IRBEM
(SpacePy 0.7.0) `fly_in_nasa_aeap1` (field models of ECSS-E-ST-10-04 Table 9-1); orbit longitudes translated
0.3°/yr × (2026.64 − 1960) = 19.99° east (ECSS 9.2.1.1e); durations 2 yr (prop.yaml) and 3 yr (eps.yaml);
year = 365.25 d. SAA attribution box 60° S–10° N, 110° W–40° E [ASSUMPTION: attribution box only].

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| AP-8 MIN orbit-average flux > 1 / 10 / 30 / 50 / 100 / 200 / 300 MeV | 106.4 / 25.09 / 18.37 / 15.02 / 8.69 / 2.80 / 0.953 | cm⁻² s⁻¹ | C | `analysis/ch06_orbit_spectra.py` (independent implementation, same method): 106.449 / 25.093 / 18.371 / 15.022 / 8.695 / 2.796 / 0.953 ✓ |
| AP-8 MIN fluence > 1 / 10 / 30 / 50 / 100 / 200 MeV, 2 yr | 6.72e9 / 1.58e9 / 1.16e9 / 9.48e8 / 5.49e8 / 1.76e8 | cm⁻² | C | flux × 6.312e7 s (hand) ✓ |
| AP-8 MIN fluence > 1 / 10 / 30 / 50 / 100 / 200 MeV, 3 yr | 1.01e10 / 2.38e9 / 1.74e9 / 1.42e9 / 8.23e8 / 2.65e8 | cm⁻² | C | ch06 3-yr p > 10: 2.376e9 ✓ |
| AE-8 MAX orbit-average flux > 0.1 / 0.5 / 1 / 2 / 3 / 5 MeV | 83 509 / 7953 / 2465 / 461 / 81.5 / 0.87 | cm⁻² s⁻¹ | C | ch06: 83 508.8 / 7952.7 / 2465.1 / 461.3 / 81.5 / 0.9 ✓ |
| AE-8 MAX fluence > 0.1 / 0.5 / 1 / 2 / 3 / 5 MeV, 2 yr | 5.27e12 / 5.02e11 / 1.56e11 / 2.91e10 / 5.14e9 / 5.47e7 | cm⁻² | C | — |
| AE-8 MAX fluence, same thresholds, 3 yr | 7.91e12 / 7.53e11 / 2.33e11 / 4.37e10 / 7.72e9 / 8.21e7 | cm⁻² | C | ch06 3-yr e > 1: 2.334e11 ✓ |
| Ratio flux > 100 / > 10 MeV; > 200 / > 10 MeV | 0.35; 0.11 | — | C | — |
| AP-8 MAX > 10 MeV; ratio MAX/MIN | 15.75; 0.628 | cm⁻² s⁻¹; — | C | MAX < MIN at low altitude (ECSS Annex I.1.3.1) ✓ |
| AE-8 MIN > 1 MeV; ratio MAX/MIN | 1339.5; 1.840 | cm⁻² s⁻¹; — | C | MAX > MIN ✓ |
| Method A0 (no SAA translation) / A, p > 10 and e > 1 | 0.982; 0.999 | — | C | SSO samples all longitudes ✓ |
| Method B (IGRF-2025 B, L) / A, p > 10 and e > 1 | 3.15; 1.28 | — | C | weakened field → lower B/B₀ → higher flux (expected sign) ✓ |
| Flux-weighted SAA centroid, p > 10: A / A0 / B | 33.0° S 51.0° W / 32.9° S 30.9° W / 31.9° S 38.7° W | — | C | A − A0 ≈ translation 20.0° (20.1°) ✓ |
| Time in SAA box | 16.3 | % | C | — |
| SAA-box share of fluence: p > 10 / p > 1 / p > 30 / p > 100 | 99.998 / 98.7 / 100.0 / 100.0 | % | C | plan expectation > 90 % ✓ |
| SAA-box / outside share, e > 1 MeV | 21.5 / 78.5 | % | C | — |
| Time p > 10 MeV flux > 0 (and > 1 cm⁻² s⁻¹) | 6.8 | % | C | — |
| SAA passes per day with p > 10 flux > 1 | 10.3 | d⁻¹ | C | Ch. 2: 12 passes/day through \|B\| < 23 µT ✓ consistent |
| Peak p > 10 / e > 1 on track | 2442 / 81 864 | cm⁻² s⁻¹ | C | ch06: 2442.3 / 81 864 ✓ |
| Time e > 1 flux > 10³; outside SAA box | 16.0; 13.4 | % | C | — |
| Troll: passes in 7 d; touching e > 1 > 10³; visible time above 10³ | 77; 70 (91 %); 49.7 % | — | C | station mask 5° (orbit.yaml) |
| O'Higgins | 56; 56; 56.3 % | — | C | — |
| Svalbard | 89; 62; 17.9 % | — | C | — |
| Circular 97.39°: p > 10 at 400 / 513 / 600 / 800 km | 9.76 / 27.83 / 52.43 / 160.6 | cm⁻² s⁻¹ | C | circular 513 / TLE = 1.11 (higher mean geodetic altitude) ✓ |
| Circular 97.39°: e > 1 at 400 / 513 / 600 / 800 km | 1790 / 2606 / 3366 / 5531 | cm⁻² s⁻¹ | C | — |
| Circular 2-yr p > 10 fluence 400 / 513 / 800 km | 6.16e8 / 1.76e9 / 1.01e10 | cm⁻² | C | — |
| Circular 513 km: p > 10 at 0 / 15 / 30 / 45 / 51.6 / 60 / 75° | 0 / 7.90 / 47.1 / 55.0 / 44.0 / 34.6 / 28.8 | cm⁻² s⁻¹ | C | equatorial orbit misses SAA (limiting case) ✓ |
| Circular 513 km: e > 1 at 30 / 45 / 51.6 / 60 / 75° | 93 / 487 / 1514 / 2736 / 3246 | cm⁻² s⁻¹ | C | — |
| Check: batch vs SpacePy single point (method B max point) | 3706.8 = 3706.8 | cm⁻² s⁻¹ | C | implementation ✓ |
| Check: date independence (1970 vs 2026 input) | 0.0 | cm⁻² s⁻¹ | C | Table 9-1 fields fixed ✓ |
| Check: ∫ DIFF 10–30 MeV vs INT difference | 6.77 vs 6.74 (0.4 %) | cm⁻² s⁻¹ | C | trapezoid error ✓ |
| Problem 3.1: drifts of 10 MeV p (L = 1.2) in 11 min | 3.1 | — | C | 660 s / 211.6 s |
| Problem 3.5: twice 2-yr p > 10 fluence | 3.17e9 | cm⁻² | C | — |
| Problem 3.8: mean of 400 and 513 km fluxes; ratio to 513 km | 18.8; 0.68 | cm⁻² s⁻¹; — | E (crude average) | — |
| Model uncertainty AP-8; AE-8 | factor 2; factor 2 (up to 4.5 near L = 3) | — | A (ECSS Annex I.1.3.2) | — |

Open benchmark: SPENVIS run for the same TLE (plan, Appendix C, ±10 %) not yet made (account needed).

## From `analysis/NUMBERS_ch04.md` (Chapter 4)

## NUMBERS — Chapter 4 (Solar particle events and galactic cosmic rays)

Scripts: `analysis/ch04_cutoff_transmission.py` (output `ch04_cutoff_transmission.out.json`) and
`analysis/ch04_let_spectra.py` (`ch04_let_spectra.out.json`), run 2026-12-01. Inputs: orbit.yaml TLE (SGP4,
7 d at 60 s); IRBEM Lm; ECSS-E-ST-10-04C Rev.1 (PDF from ecss.nl, MD5 1e96f645a5e7806ca4b2c978ac2b38f2): eq. B-1,
B-10 to B-15, Tables B-8, B-9, B-10, B-11, I-4; SPENVIS solar-proton background page (JPL-type parameters, King
1972 spectrum, ESP worst event, rigidity formula, confidence levels); Corti et al. (2016) LIS Table 1 and φ values;
NIST PSTAR (Al, Si) and ASTAR (Si) tables cached in `analysis/data/nist/`.

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| Størmer M/4 = B₀R_Ec/4, 2026 / 1955 dipole | 14.19 / 14.86 | GV | C | PLAN.md quotes 14.9 GV, matching the 1955 value ✓; ECSS uses 16 (fit to observed cutoffs) |
| Vertical cutoff baseline | 16/L² | GV | A (ECSS eq. B-14) | — |
| Earth-shadow angle; visible fraction | 68.1°; 0.686 | deg; — | C | (1 + cos ρ)/2 (hand) ✓ |
| Track cutoff max / median | 16.96 / 3.48 | GV | C | 16/L² with L_min 0.97 → 17 ✓ |
| Time with Pc < 0.5 / < 1 GV | 26.4 / 33.2 | % | C | Pc < 1 ⇔ L > 4 → 33.2 % ✓ |
| Time L > 5 (Stassinopoulos & King) | 28.6 | % | C | — |
| Pc and proton energy at L = 4 / 5 / 10 | 1.0 GV, 433 MeV / 0.64 GV, 197 MeV / 0.16 GV, 13.5 MeV | — | C | rigidity formula inverted (hand) ✓ |
| Rigidity of 10 / 100 MeV proton | 0.137 / 0.445 | GV | C | SPENVIS formula ✓ |
| 51.6° orbit at 513 km: min Pc; energy; time Pc < 1 GV | 0.446 GV; 100.5 MeV; 3.7 % | — | C | — |
| Transmission EOSAT-1 at 10 / 30 / 100 / 1000 MeV | 0.159 / 0.198 / 0.253 / 0.393 | — | C | T → 1 above max Pc (17 GV) ✓ |
| Transmission 51.6° at 10 / 30 / 100 / 1000 MeV | 0 / 0 / 0.00015 / 0.093 | — | C | — |
| Storm (eq. B-15) transmission at 10 / 30 / 100 MeV | 0.210 / 0.254 / 0.303 | — | C | ΔPc/Pc at 1 GV 0.38, at 10 GV 0.017 (hand) ✓ |
| ECSS Cycle 25 max year; active period | 2024.5; 2022.0–2029.0 | yr | C | observed 2024.79 (Ch. 1) |
| Active years: 2-yr phase / 3-yr design life (observed peak) | 2.0 / 2.36 (2.65) | yr | C | ch06_orbit_spectra.py: 2.0 / 2.36 ✓ |
| ESP benchmark vs Table I-4 (8 entries), max error | 0.30 | % | C | Table I-4 ✓ |
| ESP 2 yr > 10 MeV at 50 / 90 / 95 / 97 / 99 % | 7.07e9 / 4.11e10 / 6.78e10 / 9.38e10 / 1.73e11 | cm⁻² | C | Table I-4 2 yr: 7.07e9 / 4.11e10 / 6.78e10 / — / 1.73e11 ✓ |
| ESP 2 yr 95 % > 1 / 30 / 50 / 100 / 200 / 300 MeV | 4.06e11 / 1.57e10 / 6.49e9 / 1.53e9 / 2.91e8 / 9.87e7 | cm⁻² | C | Table I-4: >1 4.06e11, >30 1.57e10, >100 1.53e9 ✓ |
| ESP 2 yr 50 % / 90 % at > 30, 50, 100 MeV | 9.11e8, 3.00e8, 5.58e7 / 8.36e9, 3.29e9, 7.34e8 | cm⁻² | C | Table I-4 ✓ (where tabulated) |
| ESP 3 yr (2.36 active) 95 % > 10 / 30 / 50 / 100 MeV | 7.88e10 / 1.86e10 / 7.73e9 / 1.83e9 | cm⁻² | C | between Table I-4 2- and 3-yr values ✓ |
| Transmitted 2 yr 95 % > 10 / 30 / 50 / 100 MeV | 8.64e9 / 2.40e9 / 1.09e9 / 2.87e8 | cm⁻² | C | limiting case T = 1, no shadow: ratio 1.000002 ✓ |
| Effective transmission > 10 / > 100 MeV (incl. shadow) | 0.127 / 0.188 | — | C | 0.159 × 0.686 = 0.109 at exactly 10 MeV; spectrum-weighted higher ✓ |
| Transmitted 2 yr 95 %, storm eq. B-15 / −1 GV / C = 14.19 | 1.11e10 (+28.7 %) / 1.64e10 (+90.0 %) / 9.06e9 (+4.9 %) | cm⁻² | C | — |
| Transmitted to 51.6° orbit, 2 yr 95 % (> 10 to > 100 MeV) | 8.25e6 | cm⁻² | C | ratio to EOSAT-1 ≈ 1050 |
| Transmitted 2 yr 90 % > 10 MeV | 5.19e9 | cm⁻² | C | — |
| Transmitted 3 yr 95 % > 10 / 30 / 50 / 100 MeV | 1.01e10 / 2.85e9 / 1.29e9 / 3.43e8 | cm⁻² | C | — |
| JPL-type MC 2 yr 95 % > 10 / > 30 MeV (200 000 trials, seed 20261201) | 1.15e11 / 4.00e10 | cm⁻² | C | 400 000 trials, other seed: ratios 0.997 / 1.007 ✓ |
| JPL/ESP ratio 2 yr 95 % > 10 / > 30 | 1.69 / 2.55 | — | C | model-to-model spread |
| Largest-event approximation, 95 % > 10 MeV | 9.37e10 (82 % of MC) | cm⁻² | C | second route ✓ |
| King (1972 AL event) > 10 / > 30 MeV | 1.68e10 / 7.9e9 | cm⁻² | C | SPENVIS formula (hand: 7.9e9·e^{20/26.5}) ✓ |
| King AL transmitted > 10 / trapped p > 10 per year | 2.30e9 / 7.92e8 (ratio 2.9) | cm⁻² | C | — |
| ESP worst single event > 30 MeV | 1.32e10 | cm⁻² | A (SPENVIS) | — |
| CREME-96 worst-day (Table B-11) > 10 MeV protons | 13 617 | pfu | C | S4 level (10⁴ pfu) ✓ |
| S3 event (10³ pfu): omni outside; orbit-avg transmitted; polar; 51.6° | 12 566; 1562; 8625; 0.83 | cm⁻² s⁻¹ | C | polar = omni × 0.686 ✓ |
| Shielding: proton energy to cross 2.5 mm Al (CSDA) | 21.9 | MeV | C | PSTAR range interpolation ✓ |
| Transmitted 2 yr fluence above 21.9 MeV: 90 % / 95 % | 2.00e9 / 3.64e9 | cm⁻² | C | — |
| Al thickness for 95 % = 90 % behind 2.5 mm; added mass on 0.284 m² | 1.48 g/cm² = 5.47 mm; 2.28 kg | — | C | 19 % of 12.0 kg dry mass |
| GCR p > 10 MeV outside: φ = 0 / 282.7 / 600 MV | 15.6 / 5.01 / 2.67 | cm⁻² s⁻¹ | C | ECSS cl. 9.1.2.3 "a few particles cm⁻² s⁻¹" ✓; φ = 0 equals LIS exactly ✓ |
| GCR orbit-avg transmitted at EOSAT-1: 282.7 / 600 MV | 1.48 / 0.875 | cm⁻² s⁻¹ | C | — |
| GCR 51.6° transmitted: 282.7 / 600 MV | 0.615 / 0.446 | cm⁻² s⁻¹ | C | — |
| GCR effective transmission 282.7 / 600 MV | 0.296 / 0.328 | — | C | — |
| GCR modulation ratio 282.7/600 MV; spectral peak | 1.88; 249 / 434 MeV | — | C | — |
| GCR 2-yr fluence > 10 MeV outside / transmitted (282.7 MV) / transmitted (600 MV) | 3.16e8 / 9.36e7 / 5.52e7 | cm⁻² | C | — |
| LET per pC/µm in Si | 96.5 | MeV cm²/mg | C | [ASSUMPTION: 3.6 eV per pair; ρ_Si 2.329 g/cm³] |
| Proton LET in Si: max (E) / 10 / 100 MeV / 1 GeV / min (E) | 0.549 (55 keV) / 0.0346 / 0.00584 / 0.00180 / 0.00166 (2.5 GeV) | MeV cm²/mg | C (PSTAR) | — |
| Alpha LET max in Si | 1.42 (0.5 MeV) | MeV cm²/mg | C (ASTAR) | — |
| ASTAR/PSTAR at same speed, 10 / 100 MeV/u | 3.999 / 3.997 | — | C | Z² = 4 ✓ |
| Fe LET by Z²: 10 / 100 / 1000 MeV/u; minimum | 23.3 / 3.93 / 1.22; 1.12 | MeV cm²/mg | C | — |
| Fe Barkas Z_eff at 1 / 10 MeV/u; LET; peak | 12.6 / 22.7; 27.5 / 17.8; 28.05 at 1.38 MeV/u | —; MeV cm²/mg | C | [ASSUMPTION: Barkas formula]; Fe peak ≈ 28 consistent with order of published values |
| O peak LET (Barkas) | 6.83 | MeV cm²/mg | C | — |
| Charge per µm: p max / p 10 MeV / α max / Fe 10 MeV/u (Z², Z_eff) | 5.69 / 0.358 / 14.7 / 241, 184 | fC/µm | C | — |
| Worst-day ion LET flux behind 1 g/cm² Al, orbit avg: > 1 / 10 / 20 MeV cm²/mg | 6.60e-2 / 2.74e-4 / 3.19e-5 | cm⁻² s⁻¹ | C | 6 species only (H, He, C, N, O, Fe) |
| Worst-day, polar | 2.48e-1 / 8.22e-4 / 9.58e-5 | cm⁻² s⁻¹ | C | polar ≥ orbit avg ✓ |
| Worst 5 min, orbit avg / polar (> 1, 10, 20) | 2.45e-1, 9.89e-4, 1.15e-4 / 9.19e-1, 2.96e-3, 3.45e-4 | cm⁻² s⁻¹ | C | — |
| Worst day > 10 MeV cm²/mg per day: orbit avg / polar | 23.7 / 71.0 | cm⁻² d⁻¹ | C | — |
| Maximum LET in ion set (Fe Bragg peak) | 28.0 | MeV cm²/mg | C | equals Fe Z_eff peak ✓ |

## From `analysis/NUMBERS_ch05.md` (Chapter 5)

## D3 Chapter 5 — number log

Script: `analysis/ch05_range_energy.py` (run 2026-12-01; output `analysis/ch05_range_energy.out.json`).
Data: NIST PSTAR/ESTAR/ASTAR tables fetched 2026-12-01 into `analysis/data/nist/` (default energy grids).
Labels: C calculated, E estimated, A assumed.

| # | Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|---|
| 5-1 | Bethe proton stopping, Al, 10 MeV (no shell/density corrections) | 34.28 (PSTAR 33.75, +1.6 %) | MeV cm²/g | I = 166 eV, Z/A = 0.4818 | Second route: PSTAR table value; difference consistent with the omitted shell correction (C) |
| 5-2 | Bethe, Al, 100 MeV | 5.687 (PSTAR 5.676, +0.19 %) | MeV cm²/g | as above | PSTAR (C) |
| 5-3 | Bethe, Si, 10 / 100 MeV | 35.16 / 5.849 (PSTAR 34.58 / 5.836; +1.7 % / +0.22 %) | MeV cm²/g | I = 173 eV | PSTAR (C) |
| 5-4 | EOSAT-1 wall areal density | 0.675 | g/cm² | 2.5 mm × 2.70 g/cm³ [X-1] | Dimensional (C) |
| 5-5 | Minimum proton energy to cross the wall (CSDA) | 21.9 | MeV | PSTAR Al range inverted at 0.675 g/cm² | Route 2: numerical integration of dE/dx from 21.9 MeV stops at 0.67497 g/cm² (C) |
| 5-6 | Same, projected range | 21.9 (R_p/R = 0.996) | MeV | PSTAR projected range | Detour factor ≈ 1 at this energy (C) |
| 5-7 | Minimum electron energy to cross the wall (CSDA) | 1.18 | MeV | ESTAR Al | CSDA overstates penetration (no scattering): upper bound on transmission (C) |
| 5-8 | Proton thresholds for 1 / 2.5 / 5 mm Al | 13.0 / 21.9 / 32.4 | MeV | PSTAR | Monotonic, range ∝ E^~1.75 (C) |
| 5-9 | Electron thresholds for 1 / 2.5 / 5 mm Al | 0.57 / 1.18 / 2.19 | MeV | ESTAR | (C) |
| 5-10 | Residual energy of a 50 MeV proton after the wall | 43.16 | MeV | range–energy | Route 2: step integration 43.157 MeV (C) |
| 5-11 | LET in Si: 50 MeV proton / residual 43.2 MeV | 0.00985 / 0.0110 | MeV cm²/mg | PSTAR electronic | Order check: 1/β² scaling (C) |
| 5-12 | Peak proton LET in Si | 0.549 at 0.055 MeV | MeV cm²/mg | PSTAR | (C) |
| 5-13 | Peak alpha LET in Si | 1.417 at 0.5 MeV | MeV cm²/mg | ASTAR | (C) |
| 5-14 | Charge per µm per unit LET in Si | 0.01037 | pC/µm per MeV cm²/mg | 3.6 eV/pair, ρ = 2.329 g/cm³ | ECSS-E-HB-10-12 eq. 15 gives 22.5 MeV/pC; ours 22.47 MeV/pC (C) |
| 5-15 | 40 MeV cm²/mg as charge density | 0.415 | pC/µm | 5-14 | (C) |
| 5-16 | Dose from 10¹⁰ p/cm² at 50 MeV in Si | 1579 (15.8 Gy) | rad(Si) | S_tot(Si, 50 MeV) = 9.86 MeV cm²/g | 1.602 × 10⁻⁸ × Φ × S hand calculation (C) |
| 5-17 | Same at 10 MeV | 5542 | rad(Si) | PSTAR | (C) |
| 5-18 | Energy absorbed by a 1 g die for 5-16 | 0.0158 | J | | (C) |
| 5-19 | Electron radiation yield in Al at 1 / 2 / 5 MeV | 0.0076 / 0.0145 / 0.0368 | — | ESTAR | (C) |
| 5-20 | Same in W | 0.060 / 0.099 / 0.190 | — | ESTAR | Ratio ≈ Z ratio (74/13 ≈ 5.7) at 5 MeV: 5.2 (C) |
| 5-21 | Critical energy (S_rad = S_col), Al / W | 50.8 / 10.6 | MeV | ESTAR | Scaling check: critical energy ∝ ~1/Z; Al/W ratio 4.8 against Z ratio 5.7 (C) |
| 5-22 | Energy stopped by 1 g/cm² of Al / W (CSDA), protons | 27.3 / 19.3 | MeV | PSTAR | Z/A lower in W (C) |
| 5-23 | Same, electrons (CSDA) | 1.66 / 1.26 | MeV | ESTAR | CSDA ignores scattering; real transmission through W is lower (C) |
| 5-24 | 50 MeV proton CSDA range in Al | 2.928 g/cm² (10.85 mm) | | PSTAR | (C) |
| 5-25 | Bragg peak / entry stopping ratio, CSDA | 45.4 | — | | CSDA artefact; with straggling 6.5 (5-26) |
| 5-26 | Same with Gaussian straggling σ = 1.2 % of range | 6.5 | — | figure script `fig_d3_05_3_bragg.py` | [ASSUMPTION: straggling width 1.2 % of range] (E) |
| 5-27 | Geometric nuclear mean free path, protons in Al | 110 | g/cm² | σ = π r₀² A^(2/3), r₀ = 1.2 fm | (E) |
| 5-28 | Probability of a nuclear interaction within the wall / within the 100 MeV range | 0.0061 / 0.087 | — | 5-27 | (E) |
| 5-29 | Residual energy and LET after the wall: 30 MeV | 18.6 MeV, 0.0214 MeV cm²/mg | | problem 5.7 | (C) |
| 5-30 | Same, 100 MeV | 96.1 MeV, 0.00601 MeV cm²/mg | | problem 5.7 | (C) |
| 5-31 | CSDA ranges in Al: protons 10/30/50/100 MeV | 0.1705 / 1.18 / 2.928 / 10.01 | g/cm² | PSTAR | (C) |
| 5-32 | CSDA ranges in Al: electrons 0.5/1/2/5 MeV | 0.226 / 0.555 / 1.224 / 3.092 | g/cm² | ESTAR | (C) |

## From `analysis/NUMBERS_ch06.md` (Chapter 6)

## D3 Chapter 6 — number log

Scripts (run 2026-12-01, in this order): `analysis/ch06_orbit_spectra.py` (writes `analysis/data/ch06_spectra.json`,
log `analysis/ch06_orbit_spectra.log`), `analysis/ch06_dose_depth.py` (`ch06_dose_depth.out.json`),
`analysis/ch06_sector.py` (`ch06_sector.out.json`, `data/ch06_sector_sigma.npy`), `analysis/ch06_problems.py`
(`ch06_problems.out.json`). Software: sgp4 2.27, spacepy 0.7.0 (IRBEM; its IGRF table ends at 2025 and IRBEM
uses the 2025 coefficients for 2026 dates), numpy 2.5, scipy 1.18.

Inputs: TLE from `orbit.yaml` (epoch 2026-08-20T12:00Z), 7 days at 60 s (10 080 points); AP-8 MIN and AE-8 MAX
through IRBEM `fly_in_nasa_aeap1` (field models per ECSS-E-ST-10-04 Table 9-1); track longitudes shifted 19.99° east
(0.3°/yr × 66.64 yr, ECSS-E-ST-10-04 9.2.1.1e NOTE); design life 3 yr (`eps.yaml`), active phase 2 yr (`prop.yaml`);
ESP model (ECSS-E-ST-10-04 Annex B.6, Table B-8); years of high activity by the Annex B.1 rule (Cycle 25 maximum
2024.5, active 2022.0–2029.0); Størmer vertical cutoff 16/L² GV (eq. B-14) with IRBEM McIlwain L (IGRF, no
external field; open field lines treated as zero cutoff).

### Spectra (C)

| # | Quantity | Value | Unit | Check |
|---|---|---|---|---|
| 6-1 | Orbit-average AP-8 MIN flux > 10 / > 30 / > 100 MeV | 25.1 / 18.4 / 8.69 | cm⁻² s⁻¹ | Monotonic; 7-day vs 1-day mean of derived SEU rate agree to 1.7 % (7-4); Chapter 3's separate run (`ch03_trapped_spectra.py`, same IRBEM call) gives identical orbit averages, confirming the implementation (not an independent physics check) |
| 6-2 | Orbit-average AE-8 MAX flux > 0.5 / > 1 / > 2 MeV | 7.95 × 10³ / 2.47 × 10³ / 461 | cm⁻² s⁻¹ | AE-8 returns zero above 6 MeV here (C) |
| 6-3 | 3-yr trapped fluence p > 10 MeV; e > 1 MeV | 2.38 × 10⁹; 2.33 × 10¹¹ | cm⁻² | flux × 9.467 × 10⁷ s (C) |
| 6-4 | Share of > 10 MeV proton flux inside the SAA box (lat −55…10°, lon −110…30°) | 99.8 | % | PLAN expectation > 90 % confirmed (C) |
| 6-5 | Fraction of time with > 10 MeV proton flux above 1 cm⁻² s⁻¹ | 6.8 | % | (C) |
| 6-6 | Share of > 1 MeV electron flux at \|lat\| > 55° | 74.7 | % | Outer-belt horns (C) |
| 6-7 | Fraction of time at L > 5 (incl. open lines 0.19 %) | 27.7 | % | ECSS-E-ST-10-04 I.4: between the 50 % and 75 % rules; cutoff applied (stated) |
| 6-8 | Years of high solar activity in the 3-yr / 2-yr window | 2.36 / 2.00 | yr | Annex B.1 arithmetic (C) |
| 6-9 | ESP benchmark: our code vs ECSS Table I-4 (>10 MeV, 90 %, 1/2/3 yr) | 1.97/4.11/6.19 × 10¹⁰ vs 1.97/4.11/6.19 × 10¹⁰ | cm⁻² | All eight checked entries agree to 3 significant figures (C) |
| 6-10 | ESP fluence > 10 / > 30 / > 100 MeV, 2.36 active yr, 95 % | 7.88 × 10¹⁰ / 1.86 × 10¹⁰ / 1.83 × 10⁹ | cm⁻² | Between Table I-4 2- and 3-yr values (C) |
| 6-11 | Orbit-average geomagnetic transmission at 1 / 10 / 30 / 100 / 300 MeV | 0.072 / 0.141 / 0.181 / 0.240 / 0.301 | — | Limiting case: → fraction of time near the poles at low energy; rises with energy. Chapter 4 (dipole constant 14.19 GV for 2026 with a shadow factor) gives 0.159 / 0.198 / 0.253 at 10 / 30 / 100 MeV, 5–13 % higher: consistency item for the editor (C) |
| 6-12 | Same, storm-time cutoff (eq. B-15) | 0.115 / 0.192 / 0.241 / 0.295 / 0.350 | — | Storm raises transmission (C) |
| 6-13 | Transmitted solar fluence > 10 MeV, 3 yr, 95 % vs trapped > 10 MeV | 1.11 × 10¹⁰ vs 2.38 × 10⁹ | cm⁻² | (C) |

### Dose–depth, solid sphere, 3-yr design life, ESP 95 % (C; method conservative for electrons)

| # | Depth (mm Al) | Trapped p | Trapped e | Solar p | Brems. | Total | Semi-inf. slab |
|---|---|---|---|---|---|---|---|
| 6-14 | 1.0 | 458 | 20 202 | 3 824 | 1.7 | 24 485 | 5 198 |
| 6-15 | 2.5 | 296 | 4 924 | 1 599 | 2.2 | 6 821 | 1 283 |
| 6-16 | 5.0 | 237 | 946 | 768 | 2.4 | 1 953 | 358 |
| 6-17 | 10.0 | 186 | 13.7 | 340 | 2.5 | 542 | 138 |

Units rad(Si). Check (6-18): proton term at 2.5 mm by a second route — penetrating fluence 1.80 × 10⁹ cm⁻² × mean
residual stopping power 10.26 MeV cm²/g = 296 rad; crude version with S(50 MeV) gives 284 rad (4 % lower) ✓.
Limiting cases: electron term → 0 beyond the 6 MeV AE-8 cut-off (13.7 rad at 10 mm, 0.0 at 15 mm) ✓; slab dose
< sphere dose at every depth ✓. Bremsstrahlung is an upper-bound estimate (half the radiated energy inward,
μ_en/ρ(Si, 0.3 MeV) = 0.02932 cm²/g from NIST, no photon attenuation).

| # | Quantity | Value | Unit | Check |
|---|---|---|---|---|
| 6-19 | Dose shares at 1 mm: e / p / solar | 82.5 / 1.9 / 15.6 | % | (C) |
| 6-20 | Dose shares at 5 mm: e / p / solar | 48.4 / 12.1 / 39.3 | % | (C) |
| 6-21 | Ratio 2-yr / 3-yr total at 2.5 mm | 0.710 | — | Trapped scales 2/3; solar scales with active years (C) |
| 6-22 | Ratio ESP 90 % / 95 % total at 2.5 mm | 0.903 | — | (C) |

### Sector analysis at the OBC (C)

| # | Quantity | Value | Unit | Check |
|---|---|---|---|---|
| 6-23 | Panel areal densities ±X / ±Y / +Z / −Z | 0.508 / 0.519 / 0.531 / 0.664 g/cm² (1.88 / 1.92 / 1.97 / 2.46 mm Al-eq) | | tcs.yaml node masses ÷ face areas (C) |
| 6-24 | Modelled mass | 5.84 | kg | Panels 1.49 kg + boxes 4.35 kg; < 70 % of 12.0 kg dry → conservative per ECSS-E-ST-10-12 5.4b |
| 6-25 | Minimum areal density along any ray | 0.508 g/cm² = 1.88 mm Al-eq | | Normal to ±X (C) |
| 6-26 | Rays below 2.5 mm Al-eq; their dose share | 24.7 %; 75.6 % | | (C) |
| 6-27 | Sector dose at OBC, 3 yr, 95 % | 2 907 | rad(Si) | Upper bound: solid sphere at minimum thickness 10 613 rad ✓; 1 800-ray run 2 914 rad (0.2 %) ✓ |
| 6-28 | Same, walls only (no internal units) | 6 414 | rad(Si) | Six-face hand estimate with normal thicknesses 10 306 rad ≥ ray trace (normal paths are shorter) ✓ |
| 6-29 | Sector dose, 2 yr, 95 % / 3 yr, 90 % | 2 070 / 2 613 | rad(Si) | (C) |
| 6-30 | Dose share by exit face +X / −X / +Y / −Y / +Z / −Z | 55.9 / 1.5 / 21.1 / 21.1 / 0.3 / 0.1 | % | −X shielded by the propulsion module (C) |
| 6-31 | Part rating for RDM 2 | 5.8 | krad(Si) | 2 × 6-27 (C) |
| 6-32 | RDM achieved by 10 / 20 / 50 / 100 / 300 krad parts | 3.4 / 6.9 / 17 / 34 / 103 | — | (C) |
| 6-33 | Option A: all faces to 2.5 mm Al-eq: added mass; dose | 0.43 kg; 1 919 rad | | (C) |
| 6-34 | Option B: OBC enclosure +0.62 mm Al (0.167 g/cm², 0.0396 m²): mass; dose | 0.066 kg; 2 029 rad | | Extra path added at normal incidence (lower bound on benefit) (C) |
| 6-35 | Six-face solid angles from the OBC: ±X / ±Y / ±Z | 0.344 / 0.112 / 0.044 each | of 4π | Sum = 1.000 ✓ |
| 6-36 | 0.5 mm W spot shield under +X panel (semi-infinite slab): dose before/after; factor; mass 20 × 20 mm | 2 052 / 309 rad; 6.6; 3.86 g | | W treated as its areal density in Al (sector-method assumption; ECSS-E-ST-10-12 6.2.3a.3 caveat) (C) |

Assumption register: `[ASSUMPTION: internal-unit layout of Table 6.3]`, `[ASSUMPTION: homogeneous unit boxes]`,
`[ASSUMPTION: straight-ahead CSDA for electrons]`, `[ASSUMPTION: brems half-inward, no attenuation]`.

## From `analysis/NUMBERS_ch07.md` (Chapter 7)

## D3 Chapter 7 — number log

Scripts (run 2026-12-01): `analysis/ch07_see_rate.py` (`ch07_see_rate.out.json`), `analysis/ch07_edac_scrub.py`
(`ch07_edac_scrub.out.json`). Inputs from Chapter 6 (`data/ch06_spectra.json`, `data/ch06_sector_sigma.npy`;
300 of the 10 000 rays sampled at random for transport, mean areal density 7.45 vs 7.19 g/cm² for all rays).

Device `[ASSUMPTION, PLAN Q4]`: generic commercial SDRAM, per bit — heavy ions Weibull σ_sat = 1.0 × 10⁻¹⁰ cm²,
L₀ = 0.5 MeV cm²/mg, W = 15, s = 1.5; protons Weibull σ_sat = 2.0 × 10⁻¹⁵ cm², E₀ = 5 MeV, W = 30 MeV, s = 1.2;
SEL per device σ_sat = 1.0 × 10⁻⁵ cm², L₀ = 8, W = 30, s = 2; two 1 Gb devices form 256 MB (2 147 483 648 bits).
GCR: BON2020 LIS (Slaba and Whitman 2020, Table B1) with normalisation factor 2.24 fixed against the paper's
Figure 15 (check below); force-field case φ = 400 MV `[ASSUMPTION]`. SEP: CREME96 worst week (ECSS-E-ST-10-04
Table B-12).

| # | Quantity | Value | Unit | Check |
|---|---|---|---|---|
| 7-1 | Weibull fit to synthetic data (true 2.0 × 10⁻⁹, 1.2, 18, 1.6) | 1.99 × 10⁻⁹, 1.04, 16.1, 1.77 | cm², MeV cm²/mg, —, — | Recovers σ_sat to 0.5 %; L₀, W within the scatter (C) |
| 7-2 | Critical charge for L₀ = 0.5 over 1 µm | 5.2 | fC | 0.5 × 0.01037 pC/µm × 1 µm (C) |
| 7-3 | BON LIS normalisation check: E^2.7·flux, protons at peak / at 1 GeV; He at peak | 1.69 × 10⁹ (at 25 GeV) / 3.11 × 10⁸; 1.05 × 10⁸ | m⁻² sr⁻¹ s⁻¹ MeV^1.7 | Figure 15 read: 1.75 × 10⁹ / 3.1 × 10⁸; 0.99 × 10⁸ (≤ 6 %) |
| 7-3a | Ratio normalised BON proton LIS / Corti et al. proton LIS (Chapter 4 script) at 0.3, 1, 3, 10, 30 GeV | 0.42, 0.92, 1.02, 0.97, 1.03 | — | Independent LIS; agreement within 8 % above 1 GeV (C) |
| 7-4 | Trapped-proton upset rate, orbit average | 1.71 × 10⁻⁹ | bit⁻¹ day⁻¹ | 1-day along-track mean 1.68 × 10⁻⁹ (1.7 %) ✓ |
| 7-5 | Trapped rate peak / mean; fraction of day above mean | 116; 3.9 % | | SAA passes (C) |
| 7-6 | GCR rate, LIS upper bound / force field 400 MV | 3.25 × 10⁻⁹ / 7.06 × 10⁻¹⁰ | bit⁻¹ day⁻¹ | Modulation lowers rate (ratio 4.6) ✓ |
| 7-7 | GCR LET flux behind the OBC shield > 1 / > 10 / > 30 MeV cm²/mg (LIS) | 4.75 × 10⁻³ / 7.35 × 10⁻⁵ / 6.31 × 10⁻⁶ | cm⁻² s⁻¹ | (C) |
| 7-8 | Share of GCR rate from H + He / from Z = 20–28 (LIS) | 9.0 / 51.8 | % | (C) |
| 7-9 | GCR rate at zero cutoff / orbit average | 2.86 | — | Polar enhancement (C) |
| 7-10 | Quiet-time total rate, LIS / FF400 | 4.97 × 10⁻⁹ / 2.42 × 10⁻⁹ | bit⁻¹ day⁻¹ | sum of 7-4 and 7-6 |
| 7-11 | Upsets per day, 256 MB, LIS / FF400 | 10.7 / 5.2 | day⁻¹ | |
| 7-12 | Simulator constant | 12.96 day⁻¹ (6.03 × 10⁻⁹ bit⁻¹ day⁻¹); ratio sim/LIS 1.22 | | NUMBERS.md H5 ✓ |
| 7-13 | Trapped share of the quiet rate, LIS / FF400 | 34 / 71 | % | |
| 7-14 | CREME96 worst week, transmitted: heavy-ion / proton rate | 2.96 × 10⁻⁸ / 8.11 × 10⁻⁸ | bit⁻¹ day⁻¹ | |
| 7-15 | Worst-week upsets per day, 256 MB (incl. quiet LIS) ; factor over quiet | 248; 23 | | |
| 7-16 | Step cross-section check (L₀ = 10, L = 2, 5, 20) | 0.0200, 0.125, 0.500 vs closed form 0.0200, 0.125, 0.500 | σ₀ per unit omni flux | (C) |
| 7-17 | Monte Carlo plate check (4 × 10⁵ tracks) | 0.1251 vs 0.125 | | (C) |
| 7-18 | SEL rate, two devices (LIS) ; expected events in 2 yr incl. one worst week; P(≥1) | 6.19 × 10⁻⁵ day⁻¹; 0.0476; 4.6 % | | Poisson (C) |

### EDAC and scrubbing (C), W = 67 108 864 codewords

| # | Rate case | Upsets/day | U/yr @1 h | @24 h | @7 d | @30 d | No scrub, 2 yr | T for 10⁻³/yr |
|---|---|---|---|---|---|---|---|---|
| 7-19 | Quiet, LIS | 10.7 | 1.29 × 10⁻⁵ | 3.10 × 10⁻⁴ | 2.17 × 10⁻³ | 9.29 × 10⁻³ | 0.452 | 77.5 h |
| 7-20 | Quiet, FF400 | 5.19 | 3.06 × 10⁻⁶ | 7.34 × 10⁻⁵ | 5.13 × 10⁻⁴ | 2.20 × 10⁻³ | 0.107 | 327 h |
| 7-21 | Simulator | 12.96 | 1.90 × 10⁻⁵ | 4.57 × 10⁻⁴ | 3.20 × 10⁻³ | 1.37 × 10⁻² | 0.668 | 52.5 h |
| 7-22 | Worst week sustained | 248 | 7.0 × 10⁻³ | 0.168 | 1.18 | 5.04 | — | 0.14 h |

Checks: Monte Carlo 30 d interval 9.0 × 10⁻⁴ vs analytic 7.6 × 10⁻⁴ per interval (20 000 trials, ~18 events,
±24 % 1σ) ✓; no scrub 2 yr MC 0.460 vs analytic 0.452 ✓; simulator row reproduces NUMBERS.md H5 (4.6 × 10⁻⁴ at
24 h, 0.67 with no scrub) ✓. One worst week with daily scrub: 3.2 × 10⁻³ expected uncorrectable words; without
scrub during that week 0.023. Daily 20 min scrub = 1.39 % duty.

## From `analysis/NUMBERS_ch08.md` (Chapter 8)

## D3 Chapter 8 — number log

Script: `analysis/ch08_ddd_solar.py` (run 2026-12-01; `ch08_ddd_solar.out.json`), inputs from Chapter 6
spectra. NIEL: ECSS-E-HB-10-12A Tables 8–10, worst-case columns (GaAs 40 MeV entry corrected from the printed
0.0422 to 0.00422). Cells: AZUR SPACE 3G30-Advanced CIC data sheet DB 00010893-02 (100 µm coverglass).
Coverglass treated as NIST "Glass, Pyrex", 2.23 g/cm³ `[ASSUMPTION]`; wing rear shield 0.625 g/cm² Al-eq
(wing mass 1.07 kg over 0.143 m² minus 0.123 g/cm² of CIC) with a 0.15 g/cm² sensitivity `[ASSUMPTION]`.

| # | Quantity | Value | Unit | Check |
|---|---|---|---|---|
| 8-1 | Data-sheet Pmp remaining factor at 5e13 / 2.5e14 / 5e14 / 1e15 / 1e16 e/cm² | 0.963 / 0.946 / 0.928 / 0.889 / 0.630 | — | Vmp × Imp ratios (C) |
| 8-2 | Log fit 1 − C log10(1 + Φ/Φx) | C = 0.308, Φx = 6.8 × 10¹⁴; max residual 0.027 | | Poor below 10¹⁴; interpolation used instead (C) |
| 8-3 | Coverglass areal density | 0.0223 | g/cm² | 100 µm × 2.23 (C) |
| 8-4 | DDD in GaAs, 3 yr, ESP 95 %, rear 0.625 | 1.26 × 10⁸ | MeV/g | Second route for front trapped p at normal incidence (no angle average) 2.77 × 10⁷ vs angle-averaged 1.52 × 10⁷ MeV/g: oblique paths add shielding ✓ |
| 8-5 | DDD shares: trapped p / solar p / electrons | 14.6 / 78.2 / 7.2 | % | (C) |
| 8-6 | Equivalent 1 MeV electron fluence (linear NIEL) | 5.26 × 10¹² | cm⁻² | DDD ÷ 2.40 × 10⁻⁵ MeV cm²/g (C) |
| 8-7 | Remaining factor, 3 yr / 2 yr (data-sheet interpolation) | 0.9961 / 0.9968 | — | Log fit gives 0.9990 / 0.9991 (C) |
| 8-8 | eps.yaml linear model, 3 yr / 2 yr | 0.9175 / 0.945 | — | 1 − 0.0275 t |
| 8-9 | Rear 0.15 g/cm² sensitivity, 3 yr: DDD; RF | 1.49 × 10⁸ MeV/g; 0.9954 | | (C) |
| 8-10 | 90 % confidence, 3 yr: RF | 0.9970 | | (C) |
| 8-11 | Proton-weight sensitivity ×1 / ×3 / ×10 / ×30: Φ_eq; RF 3 yr | 5.3e12, 1.5e13, 4.9e13, 1.5e14; 0.996 / 0.989 / 0.964 / 0.951 | | Bounding the GaAs departure from linear NIEL (E) |
| 8-12 | 10 MeV proton / 1 MeV electron NIEL ratio in GaAs | 275 | — | 0.00659 / 2.40 × 10⁻⁵ (C) |
| 8-13 | Front trapped-proton DDD with no coverglass / with 100 µm | 1.86 × 10⁹ / 1.52 × 10⁷ | MeV/g | factor 122 (C) |
| 8-14 | Coverglass thickness halving the front-side DDD | 307 | µm | interpolated in thickness (C) |
| 8-15 | Front-side DDD vs coverglass 100/150/200/300/500/1000 µm | 11.4 / 9.0 / 7.6 / 5.8 / 4.1 / 2.4 × 10⁷ | MeV/g | Monotonic (C) |
| 8-16 | Imager CCD (Si) 10 MeV-equivalent proton fluence, 2 yr, 2.5 / 5 / 10 mm sphere | 3.74 × 10⁹ / 1.94 × 10⁹ / 1.01 × 10⁹ | cm⁻² | TNID ÷ NIEL_p(Si, 10 MeV) = 0.00962 (C) |
| 8-17 | Same, 3 yr | 4.63 × 10⁹ / 2.43 × 10⁹ / 1.30 × 10⁹ | cm⁻² | (C) |
| 8-18 | DDD for 10¹¹ p/cm² at 10 MeV: Si / GaAs | 9.62 × 10⁸ / 6.59 × 10⁸ | MeV/g | Hand (C) |
| 8-19 | 50 MeV-equivalent proton fluence (Si), 3 yr, 2.5 mm sphere | 1.15 × 10¹⁰ | cm⁻² | TNID 4.45 × 10⁷ MeV/g ÷ 0.00388; against the 2 × 10¹¹ screening level of ECSS-Q-ST-60-15 Table 5-2 (C) |

## From `analysis/NUMBERS_ch09.md` (Chapter 9)

## D3 Chapter 09 — number log (plasma and charging)

Generated 2026-12-04 by `analysis/ch09_12_numbers.py` from the JSON outputs of the chapter scripts. Labels: **C** calculated, **E** estimated, **A** assumed. Every value quoted in the chapter is in this file; rerun the scripts and this generator before quoting.

Scripts: `analysis/ch09_charging.py` (main run, about 90 s; PyIRI, IRBEM via SpacePy, SGP4) and `analysis/ch09_problems.py`. Track: TLE epoch 2026-08-20T12:00Z, 24 h, 30 s, WGS-84.

Assumptions: [ASSUMPTION: Te = 0.2 eV, 0.1–0.3 eV sensitivity, top of NASA-HDBK-4006A range]; [ASSUMPTION: Ti = 0.1 eV for the stationary limit]; [ASSUMPTION: photoelectron current 2e-5 A/m² on 0.10 m²]; [ASSUMPTION: exposed interconnect area 0.5 % of cell area]; [ASSUMPTION: polymer relative permittivity 3]; Al density 2.70 g/cm³; isotropic electron flux, one-sided current = omni/4; CSDA range at normal incidence.

### §9a Plasma along the track

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N9-01 | ne median, F10.7=70 | 1.720e+10 | m⁻³ | C | Model output; F70<F140<F200 monotonic |
| N9-02 | ne min / max, F10.7=70 | 1.176e+09 | m⁻³ | C | max in next row |
| N9-02b | ne max, F10.7=70 | 1.536e+11 | m⁻³ | C |  |
| N9-03 | ne min, F10.7=140 | 8.710e+09 | m⁻³ | C | Within HDBK-4006A Table 1 envelope (≤1e12 m⁻³ at F2 peak) |
| N9-04 | ne median, F10.7=140 | 9.060e+10 | m⁻³ | C |  |
| N9-04b | ne mean, F10.7=140 | 1.414e+11 | m⁻³ | C |  |
| N9-05 | ne max, F10.7=140 | 7.099e+11 | m⁻³ | C | Below F2 peak 1e12 m⁻³ (HDBK) as expected above the peak |
| N9-05b | ne median sunlit / umbra, F140 | 8.599e+10 | m⁻³ | C | umbra next row |
| N9-05c | ne median umbra, F140 | 1.121e+11 | m⁻³ | C |  |
| N9-06 | ne min / median / max, F10.7=200 | 1.661e+11 | m⁻³ | C | median shown; min 1.4e10, max 1.43e12 in JSON |
| N9-06b | ne max, F10.7=200 | 1.427e+12 | m⁻³ | C |  |
| N9-07 | Density swing max/min, F140 | 81.5 | — | C |  |
| N9-08 | Median ratio F200/F70 | 9.661 | — | C |  |
| N9-09 | Umbra fraction of track | 0.3524 | — | C | O1 eclipse fraction 0.351–0.372 ✓ |
| N9-10 | Debye length, median F140, SI formula | 11.04 | mm | C | HDBK form next row (two routes) |
| N9-10b | Debye length, median F140, HDBK 743√(T/n) | 11.04 | mm | C | Agrees with SI to 0.05 % |
| N9-11 | Debye length at track max ne | 3.946 | mm | C |  |
| N9-11b | Debye length at track min ne | 35.62 | mm | C |  |
| N9-11c | Debye length median, Te 0.1 / 0.3 eV | 7.81 | mm | C | 0.3 eV: see JSON (13.5 mm) |
| N9-11d | Debye length median, Te 0.3 eV | 13.53 | mm | C |  |

### §9b Body floating potential

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N9-12 | Electron flux speed sqrt(kTe/2πme), 0.2 eV | 7.482e+04 | m/s | C | Dimensional check ✓ |
| N9-12b | Ram speed (track mean) | 7685 | m/s | C | = NUMBERS.md H1 7.685 km/s ✓ |
| N9-12c | Ram/total area ratio (body) | 0.2914 | — | C | 0.0827/0.2838 |
| N9-13 | Floating potential, dark (all densities) | -0.7018 | V | C | Closed form equal (density cancels) ✓ |
| N9-13b | Floating potential sunlit, min density | -0.4658 | V | C | photoemission assumed |
| N9-13c | Floating potential sunlit, median | -0.6625 | V | C |  |
| N9-13d | Floating potential sunlit, max | -0.6963 | V | C |  |
| N9-13e | Limit: stationary sphere O+, Te=Ti (closed form) | -1.028 | V | C | Numeric next row agrees ✓ |
| N9-13f | Limit: numeric solution | -1.028 | V | C |  |
| N9-13g | O+ thermal speed sqrt(2kT/m), 0.1 eV | 1098 | m/s | C |  |
| N9-13h | Mass ratio O+/e | 2.917e+04 | — | C |  |

### §9c Negatively grounded array

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N9-14 | Fraction ve/(v+ve), Te 0.2 eV | 0.9069 | — | C | HDBK-4006A rule 0.90 ✓ |
| N9-14b | Fraction, Te 0.1 eV | 0.8732 | — | C |  |
| N9-14c | Fraction, Te 0.3 eV | 0.9226 | — | C |  |
| N9-15 | Structure potential, numeric, ratio 0, 33.6 V | -30.65 | V | C | Closed form next row; differ 0.59 % |
| N9-16 | Structure potential, closed form, 33.6 V | -30.47 | V | C |  |
| N9-16b | Closed vs numeric difference | 0.5883 | % | C |  |
| N9-17 | Structure potential, closed form, 24.0 V | -21.76 | V | C |  |
| N9-18 | Sweep ratio 0.3 | -29.71 | V | C | Monotonic towards body float ✓ |
| N9-18b | Sweep ratio 1 | -27.52 | V | C |  |
| N9-18c | Sweep ratio 3 | -21.26 | V | C |  |
| N9-18d | Sweep ratio 10 | -1.261 | V | C |  |
| N9-18e | Sweep ratio 100 | -0.7219 | V | C | → body float −0.70 V limit ✓ |
| N9-19 | Max string voltage for −75 V | 82.7 | V | C | 75/0.907 |
| N9-20 | Margin factor vs −75 V at 33.6 V | 2.461 | — | C |  |
| N9-20b | Exposed interconnect area (assumed) | 2.190e-03 | m² | A | 0.5 % of 0.438 m² |

### §9d Auroral exposure

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N9-23 | Auroral crossings per day (60–75° inv. lat.) | 56 | — | C | Upper bound 4/orbit = 61 ✓ |
| N9-24 | Crossings mostly in umbra | 6 | — | C | August; seasonal |
| N9-25 | Auroral minutes in umbra per day | 47 | min | C |  |
| N9-26 | Time fraction auroral zone | 0.2087 | — | C |  |
| N9-27 | Time fraction polar cap | 0.1226 | — | C |  |
| N9-28 | Time fraction ≥60° | 0.3312 | — | C | = sum of two rows above ✓ |
| N9-29 | Mean crossing duration | 5.366 | min | C |  |
| N9-30 | Longest crossing | 15 | min | C |  |

### §9e Grounding limits (R < 2e9/A, NASA-HDBK-4002B Eq. 11)

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N9-31 | +X Z-93 area | 223.3 | cm² | C |  |
| N9-31b | +X Z-93 R_max | 8.957e+06 | Ω | C | 2e9/223 ✓ |
| N9-31c | Wing back R_max | 1.399e+06 | Ω | C |  |
| N9-31d | Wing cells R_max | 1.665e+06 | Ω | C |  |
| N9-31e | −Z baffle R_max | 5.900e+07 | Ω | C |  |
| N9-32 | Area where 1e7 Ω rule equals Eq. 11 | 200 | cm² | C |  |

### §9f Internal charging (AE-8 via IRBEM, ESTAR)

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N9-33 | ESTAR CSDA range at 1 MeV (reproduced) | 0.5546 | g/cm² | C | Table value 0.5546 exactly ✓ |
| N9-34 | Penetration energy, 2.5 mm Al | 1.18 | MeV | C | Between ESTAR 1.0 and 1.25 MeV ✓ |
| N9-35 | J orbit average, 2.5 mm, AE-8 MAX | 7.282e-05 | pA/cm² | C | AE-8 MIN lower ✓ |
| N9-36 | J peak, 2.5 mm | 2.482e-03 | pA/cm² | C |  |
| N9-37 | J worst 10-h, 2.5 mm | 9.122e-05 | pA/cm² | C | ≥ orbit average ✓ |
| N9-38 | Fluence worst 10 h, 2.5 mm | 2.050e+07 | cm⁻² | C |  |
| N9-39 | J orbit average AE-8 MIN, 2.5 mm | 3.871e-05 | pA/cm² | C |  |
| N9-40 | Time fraction flux>0 behind 2.5 mm | 0.2594 | — | C |  |
| N9-41 | J orbit average 0.5 mm | 6.180e-04 | pA/cm² | C | Monotonic in thickness ✓ |
| N9-41b | J peak 0.5 mm | 0.01646 | pA/cm² | C |  |
| N9-41c | J orbit average 1.0 / 1.5 mm | 2.603e-04 | pA/cm² | C | 1.5 mm: 1.52e-4 |
| N9-41d | J orbit average 1.5 mm | 1.521e-04 | pA/cm² | C |  |
| N9-42 | J orbit average 3.3 mm (130 mil) | 4.273e-05 | pA/cm² | C |  |
| N9-43 | J orbit average 5 mm | 1.350e-05 | pA/cm² | C |  |
| N9-44 | Guideline / mean, 2.5 mm | 1373 | — | C |  |
| N9-44b | Guideline / worst 10 h | 1096 | — | C |  |
| N9-44c | Guideline / peak | 40.3 | — | C |  |
| N9-44d | Fluence criterion / worst 10 h | 975.8 | — | C |  |
| N9-44e | AE-8 MAX >1.50 MeV orbit avg (this script) | 1067 | cm⁻² s⁻¹ | C | Ch. 3 run next row ✓ |
| N9-44f | AE-8 MAX >1.5 MeV orbit avg (Ch. 3 script) | 1068 | cm⁻² s⁻¹ | C | independent sampling |
| N9-45 | τ = ε0 εr ρ, ρ=1e16 Ω cm | 44.27 | min | C | 1e12: 0.27 s; 1e14: 27 s |
| N9-45b | τ, ρ=1e18 Ω cm | 73.78 | h | C |  |
| N9-45c | 0.1 pA/cm² as electron flux | 6.242e+05 | cm⁻² s⁻¹ | C |  |

### Problems

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| P9.1a | Debye night | 23.51 | mm | C |  |
| P9.1b | Debye day | 3.325 | mm | C |  |
| P9.2a | Fraction, 0.15 eV, 7.6 km/s | 0.895 | — | C |  |
| P9.2b | Structure potential 28.8 V | -25.78 | V | C |  |
| P9.3 | H+ sphere potential | -0.7516 | V | C |  |
| P9.4 | Auroral minutes per orbit | 19.72 | min | C |  |
| P9.5 | Thickness for 0.01 pA/cm² peak | 0.8278 | mm | C |  |
| P9.6a | R_max 100 cm² | 2.000e+07 | Ω | C |  |
| P9.6b | R_max 1 cm² | 2.000e+09 | Ω | C |  |
| P9.7 | τ, 1e15 Ω cm, εr 3.5 | 309.9 | s | C |  |
| P9.8 | V_max at Te 0.3 eV | 81.29 | V | C |  |
| P9.9 | E_pen 1.5 mm | 0.7767 | MeV | C |  |

## From `analysis/NUMBERS_ch10.md` (Chapter 10)

## D3 Chapter 10 — number log (neutral atmosphere, atomic oxygen, UV)

Generated 2026-12-04 by `analysis/ch09_12_numbers.py` from the JSON outputs of the chapter scripts. Labels: **C** calculated, **E** estimated, **A** assumed. Every value quoted in the chapter is in this file; rerun the scripts and this generator before quoting.

Scripts: `analysis/ch10_ao_fluence.py` (pymsis NRLMSIS 2.1, SGP4), `analysis/ch10_uv_esh.py`, `analysis/ch10_problems.py`. Ap = 15 throughout [ASSUMPTION, X-5]. Erosion yields BANKS2004 Table 1. Forecast: `analysis/data/swpc_predicted_solar_cycle.json` (SWPC-CYCLE). Global means: cos-latitude weighted, 5° × 15° grid, four 2026 dates (as baseline H3).

### §10a Profiles

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N10-01 | ρ at 505.8 km, F70 | 9.902e-14 | kg/m³ | C | Monotonic with F10.7 ✓ |
| N10-02 | ρ at 505.8 km, F140 | 6.175e-13 | kg/m³ | C | N10-05 equals baseline H3 msis_F140_rho513 exactly ✓ |
| N10-03 | ρ at 505.8 km, F200 | 1.532e-12 | kg/m³ | C |  |
| N10-04 | nO at 505.8 km F70/F140/F200 | 2.111e+13 | m⁻³ | C | F140 shown |
| N10-05 | ρ at 513 km, F140 | 5.536e-13 | kg/m³ | C |  |
| N10-06 | O number fraction 505.8 km F70 | 0.5989 | — | C |  |
| N10-07 | He number fraction 505.8 km F70 | 0.3316 | — | C |  |
| N10-08 | O mass fraction 505.8 km F70 | 0.8445 | — | C |  |
| N10-09 | O mass fraction 505.8 km F140 | 0.9093 | — | C | H4 track-mean 0.91 ✓ |
| N10-10 | Exospheric T F70 / F140 / F200 | 1036 | K | C | F70 775, F200 1202 in JSON |
| N10-11 | ρ ratio F200/F70, 505.8 km | 15.47 | — | C | Baseline H3 '16×' ✓ |
| N10-11b | nO ratio F200/F70 | 16.51 | — | C |  |
| N10-12 | ρ(505.8)/ρ(513), F140 | 1.115 | — | C |  |
| N10-12b | ρ/ρ_sea level, F140 | 5.040e-13 | — | C |  |
| N10-12c | O impact energy at 7.685 km/s | 4.897 | eV | C | ½mv² ✓ |

### §10b Face fluxes and flux-formula checks

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N10-13 | Ram flux F70 | 1.855e+12 | cm⁻² s⁻¹ | C | H4 1.9e12 ✓ |
| N10-14 | Ram flux F140 | 1.227e+13 | cm⁻² s⁻¹ | C | H4 1.2e13 ✓ |
| N10-15 | Ram flux F200 | 2.862e+13 | cm⁻² s⁻¹ | C | H4 2.9e13 ✓ |
| N10-16 | +Y / ram, F140 | 0.04788 | — | C |  |
| N10-17 | −Y / ram, F140 | 0.03736 | — | C |  |
| N10-18 | −Z / ram, F140 | 0.03812 | — | C | ≈ side limit 0.0378 ✓ |
| N10-19 | Wing back / ram; wing front / ram | 0.3354 | — | C | front 0.273 |
| N10-20 | Mean neutral T on track, F140 | 1022 | K | C |  |
| N10-21 | c = sqrt(2kT/m) | 1030 | m/s | C |  |
| N10-22 | Speed ratio s | 7.458 | — | C |  |
| N10-23 | Analytic/nV at cos=0 | 0.03782 | — | C | MC 0.03784 (0.05 %) ✓ |
| N10-24 | Monte Carlo/nV at cos=0 | 0.03784 | — | C | 2e6 samples |
| N10-25 | Monte Carlo/nV at cos=0.5 | 0.5001 | — | C | analytic 0.5000 ✓ |
| N10-26 | Maxwellian/cold-beam ram, F140 | 0.9989 | — | C | Limit s→∞ ✓ |
| N10-26b | Co-rotation speed at equator | 501.1 | m/s | C | ωE·a |

### §10c Fluence

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N10-27 | 2-yr ram fluence F70 | 1.171e+20 | cm⁻² | C | H4 1.2e20 ✓ |
| N10-28 | 2-yr ram fluence F140 | 7.745e+20 | cm⁻² | C | H4 7.8e20 ✓ |
| N10-29 | 2-yr ram fluence F200 | 1.806e+21 | cm⁻² | C | H4 1.8e21 ✓ |
| N10-30 | 2-yr wing back fluence F140 | 2.598e+20 | cm⁻² | C |  |
| N10-31 | 2-yr wing back fluence F200 | 5.756e+20 | cm⁻² | C |  |
| N10-32 | 2-yr −Z fluence F140 | 2.952e+19 | cm⁻² | C |  |
| N10-33 | Forecast (predicted) 2-yr ram fluence | 5.432e+20 | cm⁻² | C | Between F70 and F140 constant ✓ |
| N10-34 | Forecast mean F10.7 | 109 | sfu | C |  |
| N10-35 | Forecast high bound fluence | 7.621e+20 | cm⁻² | C |  |
| N10-36 | Forecast low bound fluence | 3.594e+20 | cm⁻² | C |  |
| N10-37 | Forecast / F140 constant | 0.7014 | — | C |  |
| N10-38 | Ram F140 / LDEF 9.09e21 | 0.0852 | — | C |  |
| N10-38b | CIRA route / MSIS ram (independent) | 1.206 | — | C | Within 21 % ✓ |

### §10d Erosion

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N10-39 | Kapton ram F70 | 3.512 | µm | C | H4 3.5 ✓ |
| N10-40 | Kapton ram F140 | 23.23 | µm | C | H4 23 ✓ |
| N10-41 | Kapton ram F200 | 54.18 | µm | C | H4 54 ✓ |
| N10-42 | Polyethylene ram F140 | 30.75 | µm | C |  |
| N10-43 | FEP ram F140 | 0.2866 | µm | C |  |
| N10-44 | Days to erode 25 µm Kapton F140 | 786 | d | C |  |
| N10-44b | Days F200 / F70 | 337 | d | C | F70 5200 d |
| N10-45 | Forecast Kapton erosion (pred / high / low) | 16.3 | µm | C | high 22.9, low 10.8 |
| N10-46 | Wing back proxy erosion F140 / F200 / forecast | 7.793 | µm | A | [ASSUMPTION: Kapton yield as epoxy proxy]; F200 17.3, forecast 5.5 |
| N10-46b | Black paint −Z proxy erosion F140 | 0.8857 | µm | A | F200 2.2 |

### §10e UV exposure (ESH)

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N10-47 | +X ESH/yr | 1753 | h | C |  |
| N10-48 | −X ESH/yr | 1742 | h | C |  |
| N10-49 | −Y ESH/yr | 2554 | h | C |  |
| N10-50 | +Z ESH/yr | 2461 | h | C |  |
| N10-51 | −Z ESH/yr | 227.8 | h | C |  |
| N10-52 | Wing front ESH/yr | 4933 | h | C | / Sun-normal = 0.882 ≈ mean cos β 0.895 ✓ |
| N10-53 | Sun-normal surface ESH/yr | 5594 | h | C | = sunlit fraction × 8766 h |
| N10-54 | β min over year | -31.17 | deg | C | O1 −31.2 ✓ |
| N10-55 | β max over year | -20.76 | deg | C | O1 −20.8 ✓ |
| N10-56 | Mean eclipse fraction | 0.3619 | — | C | O1 0.351–0.372 ✓ |
| N10-57 | Dawn–dusk −Y ESH/yr | 7852 | h | C |  |
| N10-58 | Dawn–dusk wing front ESH/yr | 2102 | h | C |  |
| N10-58b | Absorbed increase Δα 0.05 on α 0.17 | 0.2941 | — | C | black (0.97) 0.052 |

### Problems

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| P10.1 | O number fraction 400 km (513: 0.840, 700: 0.484) | 0.882 | — | C |  |
| P10.2 | Fluence at 60° from ram | 3.872e+20 | cm⁻² | C |  |
| P10.3 | Kapton erosion F200; days | 54.18 | µm | C | 337 d |
| P10.4 | Zenith ESH/yr | 2461 | h | C |  |
| P10.5a | Z-93 plate α 0.17 | -15.09 | °C | C |  |
| P10.5b | Z-93 plate α 0.22 | 2.096 | °C | C | [ASSUMPTION Δα 0.05] |
| P10.5c | ΔT | 17.18 | K | C |  |
| P10.6 | −Y ESH nominal / dawn–dusk | 7852 | h | C | nominal 2554 |
| P10.7 | Side/ram | 0.03782 | — | C | s 7.46 |
| P10.8 | Forecast fluence | 5.432e+20 | cm⁻² | C |  |

## From `analysis/NUMBERS_ch11.md` (Chapter 11)

## D3 Chapter 11 — number log (vacuum, outgassing, contamination)

Generated 2026-12-04 by `analysis/ch09_12_numbers.py` from the JSON outputs of the chapter scripts. Labels: **C** calculated, **E** estimated, **A** assumed. Every value quoted in the chapter is in this file; rerun the scripts and this generator before quoting.

Scripts: `analysis/ch11_contamination.py`, `analysis/ch11_problems.py`. Assumptions (all A): Ea 80 kJ/mol; τs(125 °C) 8 h; Ed 100 kJ/mol (90–110 sensitivity); τ0 1e-13 s; organic mass 100 g; CVCM 0.10 %; transport fraction 1e-3; window 6 cm²; film density 1 g/cm³; α443 1e4 cm⁻¹; window at FPA temperature. Config: FPA setpoint −15 °C (min −20 °C) from `subsystems/tcs.yaml`; imager +12 °C; decontamination +50 °C.

### §11a Kinetics

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N11-01 | E595 24 h extracted fraction | 0.9502 | — | C | 1−e⁻³ ✓ |
| N11-02 | τs at 80 °C | 174 | h | C | Arrhenius |
| N11-03 | τs at 60 °C | 892.9 | h | C |  |
| N11-04 | τs at 40 °C | 5648 | h | C |  |
| N11-05 | τs at 12 °C | 13.16 | yr | C |  |
| N11-06 | Fraction released in 2 yr at 12 °C | 0.141 | — | C |  |
| N11-07 | Bake time ratio 60 vs 40 °C | 6.325 | — | C |  |
| N11-08 | 72 h at 60 °C removes | 0.07747 | — | C |  |
| N11-09 | 72 h at 40 °C removes | 0.01267 | — | C |  |
| N11-10 | Hours at 60 °C for 90 % | 2056 | h | C |  |
| N11-11 | Hours at 40 °C for 90 % | 1.3e+04 | h | C |  |
| N11-12 | Remaining after 125 °C 24 h | 0.04979 | — | C |  |

### §11b Residence times

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N11-13 | τr FPA −15 °C, Ed 100 | 198.3 | d | C |  |
| N11-14 | τr +12 °C, Ed 100 | 2.407 | d | C |  |
| N11-15 | τr +50 °C, Ed 100 | 24.31 | min | C |  |
| N11-16 | Ratio τr(−15)/τr(12) | 82.39 | — | C |  |
| N11-17 | τr +50 °C, Ed 110 | 16.75 | h | C |  |
| N11-18 | Mean free path, 505.8 km F140 | 100.3 | km | C | n from ch10 NRLMSIS |
| N11-19 | Total number density used | 2.492e+13 | m⁻³ | C |  |

### §11c Budget

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N11-20 | Allocation max deposit | 10.05 | nm | C | Proposed X-8: 1 % at 443 nm |
| N11-21 | Loss per 10 nm | 9.950e-03 | — | C |  |
| N11-22 | Plan A peak deposit, Ed 100, −15 °C | 5.993 | nm | C |  |
| N11-23 | Plan A loss | 5.975e-03 | — | C |  |
| N11-24 | Plan A margin factor | 1.674 | — | C |  |
| N11-25 | Plan B peak deposit | 0.2984 | nm | C |  |
| N11-26 | Plan C peak deposit | 2.456 | nm | C |  |
| N11-27 | Plan A, Ed 100, −20 °C | 12.09 | nm | C |  |
| N11-28 | Plan B, Ed 100, −20 °C | 0.6021 | nm | C |  |
| N11-29 | Plan C, Ed 100, −20 °C | 2.792 | nm | C |  |
| N11-30 | Plan A, Ed 90 | 0.06493 | nm | C |  |
| N11-31 | Plan A, Ed 105 | 19.64 | nm | C |  |
| N11-32 | Plan B, Ed 105 | 0.978 | nm | C |  |
| N11-33 | Plan C, Ed 105 | 3.217 | nm | C |  |
| N11-34 | Plan A, Ed 110 | 23.06 | nm | C | ≤ mass-balance bound 23.5 nm ✓ |
| N11-35 | Plan B, Ed 110 | 1.148 | nm | C |  |
| N11-36 | Plan C, Ed 110 | 8.652 | nm | C |  |
| N11-37 | Ed threshold for Plan A at allocation | 101.4 | kJ/mol | C | bisection |
| N11-38 | No-re-evaporation closed form | 2.349 | µg/cm² | C | numeric next row ✓ |
| N11-39 | No-re-evaporation numeric | 2.348 | µg/cm² | C |  |
| N11-40 | Decon clear to 1e-3, Ed 100 / 110 | 2.799 | h | C | Ed 110: 116 h |
| N11-41 | Reservoir; released in 2 yr | 14.1 | mg | C | reservoir 100 mg |

### Problems

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| P11.2 | Time constant | 17.31 | h | C |  |
| P11.3 | Loss per 10 nm | 9.950e-03 | — | C |  |
| P11.4a | Ratio 60 vs 40 °C | 6.325 | — | C |  |
| P11.4b | Hours 90 % at 80 °C | 400.6 | h | C | 60 °C: 2056 h |
| P11.5 | τr ratio | 82.39 | — | C |  |
| P11.6 | Max deposit | 1.005 | µg/cm² | C | 10.05 nm |
| P11.7a | Decon Ed 100 | 2.799 | h | C |  |
| P11.7b | Decon Ed 110 | 115.7 | h | C |  |
| P11.8 | Mean free path | 100.3 | km | C | P11.1 RML values in ch11_problems.out.json |

## From `analysis/NUMBERS_ch12.md` (Chapter 12)

## D3 Chapter 12 — number log (thermal environment)

Generated 2026-12-04 by `analysis/ch09_12_numbers.py` from the JSON outputs of the chapter scripts. Labels: **C** calculated, **E** estimated, **A** assumed. Every value quoted in the chapter is in this file; rerun the scripts and this generator before quoting.

Scripts: `analysis/ch12_thermal_env.py` (SGP4 year scan, own view-factor integration, simulator view factor run in a subprocess, read-only) and `analysis/ch12_problems.py`. Environment: `simulation.yaml` (1361 W/m², albedo 0.30, OLR 237; 218/261) and `docs/plan_2026-11/THERMAL_MODEL.md` (albedo 0.25/0.35). Loads: O1 NUMBER_LOG. Cell delivered efficiency 292/1361 from `eps.yaml`.

### §12a Year scan

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N12-01 | β min | -31.17 | deg | C | O1 −31.2 ✓ |
| N12-02 | β max | -20.76 | deg | C | O1 −20.8 ✓ |
| N12-03 | Eclipse fraction min | 0.3537 | — | C | O1 0.351 |
| N12-04 | Eclipse fraction max | 0.371 | — | C | O1 0.372; cylindrical 0.370 ✓ |
| N12-05 | Eclipse min duration | 33.42 | min | C | O1 33.2 |
| N12-06 | Eclipse max duration | 35.06 | min | C | O1 35.2 |
| N12-07 | β* shadow limit | 68.15 | deg | C |  |
| N12-08 | Perihelion flux | 1408 | W/m² | C |  |
| N12-08b | Aphelion flux | 1317 | W/m² | C |  |
| N12-09 | S0 implied by config comment 1414 W/m² | 1367 | W/m² | C | Comment-only inconsistency |
| N12-09b | Cylindrical eclipse fraction, β −20.8 | 0.3697 | — | C |  |
| N12-09c | Cylindrical eclipse fraction, β −31.1 | 0.3568 | — | C |  |

### §12b View factors

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N12-10 | Nadir 1/H² | 0.8615 | — | C |  |
| N12-11 | Max |numeric − closed| | 5.647e-06 | — | C | Two routes ✓ |
| N12-12 | Orientation average | 0.3139 | — | C | Simulator 0.3139 identical ✓ |
| N12-13 | Simulator tumble value | 0.3139 | — | C |  |
| N12-14 | H = a/RE | 1.077 | — | C |  |

### §12c Orbit-average incident flux, configuration environment

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N12-15 | +X total β −20.8 | 380.2 | W/m² | C |  |
| N12-16 | +Y total β −20.8 | 96.01 | W/m² | C |  |
| N12-17 | −Y solar β −20.8 | 303.5 | W/m² | C |  |
| N12-18 | −Y solar β −31.1 | 454.9 | W/m² | C |  |
| N12-19 | +Z solar β −20.8 | 403.6 | W/m² | C | albedo, IR 0 ✓ |
| N12-20 | −Z IR | 204.1 | W/m² | C | = 237 × 0.861 ✓ |
| N12-21 | −Z albedo | 104.2 | W/m² | C |  |
| N12-22 | Wing front solar | 800.4 | W/m² | C |  |
| N12-23 | Wing front total | 885 | W/m² | C |  |
| N12-24 | Wing back total | 165.8 | W/m² | C |  |
| N12-25 | Wing front solar / S0 | 0.5881 | — | C |  |
| N12-26 | −X total β −20.8 | 377.9 | W/m² | C |  |
| N12-27 | +X total β −31.1 | 362 | W/m² | C |  |
| N12-28 | −Y total β −31.1 | 548.5 | W/m² | C |  |
| N12-29 | +Z total β −31.1 | 371.3 | W/m² | C |  |
| N12-30 | Wing front total β −31.1 | 836.7 | W/m² | C |  |

### §12d Cases and equilibrium

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N12-31 | Body absorbed, cold | 68.5 | W | C |  |
| N12-32 | Body absorbed, hot | 78.91 | W | C |  |
| N12-33 | Body cells export, cold / hot | 10.45 | W | C | hot 11.6 |
| N12-34 | Body net, cold | 77.96 | W | C |  |
| N12-35 | Body net, hot | 93.78 | W | C |  |
| N12-36 | Σ εA body | 0.247 | m² | C |  |
| N12-37 | T body cold | -0.02153 | °C | C |  |
| N12-38 | T body nominal | 5.8 | °C | C | Sim network units +8..+22 °C ✓ (2–16 K above) |
| N12-39 | T body hot | 12.89 | °C | C |  |
| N12-40 | T body without internal, cold / hot | -19.42 | °C | C | hot −9.9 |
| N12-41 | Whole spacecraft absorbed cold / hot | 316 | W | C | hot 340.5; Δ 24.5 |
| N12-42 | Wing 2-sided peak cold / hot | 62.59 | °C | C | hot 68.4; eps.yaml 65 °C inside ✓ |
| N12-43 | −Z plate T at avg flux cold / hot | -22.67 | °C | C | hot −9.9 |
| N12-44 | dT/dQ at nominal | 0.8222 | K/W | C | T/(4Q) |
| N12-45 | Body ΔT for Z-93 Δα 0.05 | 0.8623 | K | C | ΔQ 1.05 W |
| N12-46 | Imager island τ | 3.945 | h | C |  |
| N12-47 | Wing τ | 10.91 | min | C |  |
| N12-48 | −Z extra absorbed at albedo 0.5 | 65.54 | W/m² | C |  |
| N12-49 | Net heat diff hot−cold | 15.82 | W | C |  |
| N12-50 | Earth effective T | 254.3 | K | C |  |

### Problems

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| P12.1a | Plate front only | -15.09 | °C | C |  |
| P12.1b | Plate both sides | -56.15 | °C | C |  |
| P12.2 | Albedo flux nadir, sub-solar | 351.7 | W/m² | C | F 0.861 |
| P12.3 | ΔQabs body; ΔT body | 10.41 | W | C | ΔT 12.9 K |
| P12.4 | β* | 68.15 | deg | C |  |
| P12.5 | −Z plate ΔT | 1.648 | K | C | body 0.86 K |
| P12.6 | Cylindrical fraction | 0.3697 | — | C |  |
| P12.7 | Wing τ | 10.91 | min | C |  |
| P12.8 | −Z peak with albedo 0.5 | 22.79 | °C | C | without: 12.8 °C |

## From `analysis/NUMBERS_ch13.md` (Chapter 13)

## NUMBERS — Chapter 13, The geomagnetic field for attitude control

Run 2026-12-01: `python3 ch13_igrf_vs_dipole.py; python3 ch13_mtq_authority.py; python3 ch13_problems.py`
(numpy 2.5, sgp4 2.27, pymsis 0.13 / NRLMSIS 2.1, ppigrf 2.1 for the check only). Inputs: orbit.yaml TLE and
epoch; aocs.yaml (magnetorquers, residual dipole, disturbances, inertia); smo_common/attitude.py dipole constants;
aocs_basic.py magnetometer noise; IGRF-14 coefficients (ch13_igrf14_coeffs.py, from the NOAA file); GFZ Kp file.
Labels: all C (calculated) unless marked. `[ASSUMPTION: Ap = 15 for densities]`, `[ASSUMPTION: 500 nT storm perturbation]`.

| ID | Quantity | Value | Unit | Script | Inputs | Independent check |
|---|---|---|---|---|---|---|
| C13.1 | Own IGRF-14 synthesis vs ppigrf 2.1, max component difference | 0.11 | nT | ch13_igrf_vs_dipole.py | 4 points incl. SAA, Svalbard; 2026.634 | Independent code, same coefficients ✓ |
| C13.2 | B vs −∇V (central differences), max difference | 6.9e-07 | nT | ch13_igrf_vs_dipole.py | SAA point 506 km | Second route ✓ |
| C13.3 | div B relative to |B|/r | 8.5e-11 | — | ch13_igrf_vs_dipole.py | SAA point | Physical law ✓ |
| C13.4 | Degree-1 field at geomagnetic pole / equator, 506 km | 47240.7 / 23620.3 | nT | ch13_igrf_vs_dipole.py | IGRF-14 g10,g11,h11 at 2026.634 | Closed form 47240.7 / 23620.3; ratio 2 ✓ |
| R13.1 | IGRF-14 dipole B0 at 6371.2 km; pole colatitude; pole longitude | 29706.9; 9.14; -72.83 | nT; deg; deg | ch13_igrf_vs_dipole.py | IGRF-14 2025.0 + SV | Matches ch02 dipole_2026 (pole lat 80.86°) ✓ |
| R13.2 | Simulator B0 referred to 6371.2 km; excess over IGRF | 31302; 5.37 | nT; % | ch13_igrf_vs_dipole.py | attitude.py B0 31.2 µT at 6378.137 km | Equals ch02 value 5.37 % ✓ |
| R13.3 | Simulator pole vs IGRF pole separation | 0.27 | deg | ch13_igrf_vs_dipole.py | colat 9.41°, lon −72.7° | — |
| R13.4 | IGRF |B| min / mean / max along 24 h track | 18.33 / 36.19 / 51.76 | µT | ch13_igrf_vs_dipole.py | TLE, 30 s, 2880 samples | ch02 track 18.33/36.19/51.76 ✓; min at 24.2°S 54.7°W (SAA) |
| R13.5 | Simulator dipole |B| min / mean / max | 24.90 / 38.14 / 50.06 | µT | ch13_igrf_vs_dipole.py | same track | NUMBERS.md H2 24.9/38.1/50.1 ✓ |
| R13.6 | Ratio sim/IGRF |B| min / mean / max | 0.742 / 1.080 / 1.815 | — | ch13_igrf_vs_dipole.py |  | ch02 max rel 81.5 % ✓ |
| R13.7 | Magnitude error RMS / max | 6.34 / 18.19 | µT | ch13_igrf_vs_dipole.py |  | ch02 6.34 / 18.19 ✓ |
| R13.8 | Raw angle sim vs IGRF, mean / min (polarity) | 171.3 / 144.9 | deg | ch13_igrf_vs_dipole.py |  | >90° everywhere ⇒ reversed; analytic: sim m̂ at +north pole with B0>0, Earth g10<0 |
| R13.9 | Direction error after sign: mean / RMS / p95 / max | 8.73 / 10.67 / 20.98 / 35.08 | deg | ch13_igrf_vs_dipole.py |  | Equals IGRF degree-1 error (next row) ⇒ truncation ✓ |
| R13.10 | IGRF degree-1 direction error mean / max; magnitude RMS | 8.72 / 34.75; 5.93 µT | deg | ch13_igrf_vs_dipole.py |  | — |
| R13.11 | Vector error RMS / max (sign corrected) | 8.97 / 19.09 | µT | ch13_igrf_vs_dipole.py |  | — |
| R13.12 | MTQ torque min / mean / max (1.6 A·m² ⊥ B) | 2.93e-05 / 5.79e-05 / 8.28e-05 | N·m | ch13_mtq_authority.py | aocs.yaml max_dipole_am2 | aocs.yaml 4.8e-5 at 30 µT inside range ✓ |
| R13.13 | Residual-dipole torque min / max / RMS | 4.18e-08 / 5.2e-07 / 3.42e-07 | N·m | ch13_mtq_authority.py | [0.008,−0.005,0.006] A·m² | ≤ bound |m||B|max 5.79e-07; aocs.yaml ≈5e-7 ✓ |
| R13.20 | Dump authority, h along X: mean sinψ; frac ψ<30°; mean torque; ideal time 0.020 N·m·s | 0.793; 15.5 %; 4.83e-05 N·m; 6.9 min | — | ch13_mtq_authority.py | IGRF body frame NOMINAL | Lower bound vs aocs.yaml measured 25.4/47.6 min ✓ |
| R13.21 | Dump authority, h along Y: mean sinψ; frac ψ<30°; mean torque; ideal time 0.020 N·m·s | 0.987; 0.0 %; 5.72e-05 N·m; 5.8 min | — | ch13_mtq_authority.py | IGRF body frame NOMINAL | Lower bound vs aocs.yaml measured 25.4/47.6 min ✓ |
| R13.22 | Dump authority, h along Z: mean sinψ; frac ψ<30°; mean torque; ideal time 0.020 N·m·s | 0.504; 55.2 %; 2.58e-05 N·m; 12.9 min | — | ch13_mtq_authority.py | IGRF body frame NOMINAL | Lower bound vs aocs.yaml measured 25.4/47.6 min ✓ |
| R13.23 | Aero torque: cfg ρ 2.0e-12; design ρ 6.45e-13 | 2.34e-07; 7.54e-08 | N·m | ch13_mtq_authority.py | A 0.06, d 0.03, CD 2.2, v 7685 m/s | aocs.yaml comment 2.3e-7 ✓ |
| R13.24 | Track-mean NRLMSIS 2.1 ρ F70/F140/F200 | 7.62e-14 / 4.69e-13 / 1.11e-12 | kg/m³ | ch13_mtq_authority.py | Ap 15 [ASSUMPTION], 2026-08-20 | Monotonic ✓; cfg/F200 = 1.80 |
| R13.25 | Aero torque F70/F140/F200; momentum/orbit F200 | 8.92e-09 / 5.48e-08 / 1.3e-07; 0.000738 N·m·s | N·m | ch13_mtq_authority.py |  | Dimensional ✓ |
| R13.26 | Gravity-gradient torque at 1° / 45° pitch | 7.71e-09 / 2.21e-07 | N·m | ch13_mtq_authority.py | |Ix−Iz| = 0.12 kg·m² | aocs.yaml quotes 4.5e-7 with 3μ/R³ΔI (factor 2 definition) — noted |
| R13.27 | Angle error 50 nT at Bmax/Bmin; 500 nT at Bmax/Bmin | 0.055/0.156; 0.55/1.56 | deg | ch13_mtq_authority.py | mag noise 50 nT (aocs_basic.py); 500 nT [ASSUMPTION] | Small angle δB/B ✓ |
| R13.30 | Days with max Kp ≥5/6/7/8/9, Analogue 2016-02-20–2018-02-20 | 74/17/3/1/0 of 731 | days | ch13_mtq_authority.py | GFZ Kp file | Counts monotonic ✓ |
| R13.31 | Days with max Kp ≥5/6/7/8/9, 1957–2025 | 3809/1427/523/175/20 of 25202 | days | ch13_mtq_authority.py | GFZ Kp file | Counts monotonic ✓ |
| R13.32 | Days with max Kp ≥5/6/7/8/9, 2024 | 36/22/13/6/1 of 366 | days | ch13_mtq_authority.py | GFZ Kp file | Counts monotonic ✓ |
| T13.bdot_tau_shorter_pct_mean | B-dot time constant shorter (dipole vs IGRF), mean | 5.525 | % | ch13_problems.py | from rows above | Arithmetic ✓ |
| T13.ratio_sq_max | max (|B|sim/|B|igrf)² | 3.293 | — | ch13_problems.py | from rows above | Arithmetic ✓ |
| T13.min_rod_over_max_res | min MTQ torque / max residual torque | 56.36 | — | ch13_problems.py | from rows above | Arithmetic ✓ |
| T13.mean_rod_over_aero_cfg | mean MTQ torque / aero torque at cfg ρ | 247.6 | — | ch13_problems.py | from rows above | Arithmetic ✓ |
| T13.cfg_over_F140 | cfg ρ / track ρ F140 | 4.266 | — | ch13_problems.py | from rows above | Arithmetic ✓ |
| T13.bias_field_nT_0p15m | Field of 0.0112 A·m² at 0.15 m on axis | 662.5 | nT | ch13_problems.py | from rows above | Arithmetic ✓ |
| T13.mres_2pct_Am2 | Residual dipole at 2 % rule | 0.01133 | A·m² | ch13_problems.py | from rows above | Arithmetic ✓ |
| P13.1 | P13_1_torque_equator_Nm | 3.779e-05 |  | ch13_problems.py |  | see chapter |
| P13.1 | P13_1_Beq_uT | 23.62 |  | ch13_problems.py |  | see chapter |
| P13.2 | P13_2_vec_rms_uT | 8.972 |  | ch13_problems.py |  | see chapter |
| P13.2 | P13_2_mag_rms_uT | 6.34 |  | ch13_problems.py |  | see chapter |
| P13.2 | P13_2_dir_rms_deg | 10.67 |  | ch13_problems.py |  | see chapter |
| P13.3 | P13_3_mres_allow_Am2 | 0.005664 |  | ch13_problems.py |  | see chapter |
| P13.3 | P13_3_eosat_over_allow | 1.974 |  | ch13_problems.py |  | see chapter |
| P13.4 | P13_4_err_min_deg | 0.5534 |  | ch13_problems.py |  | see chapter |
| P13.4 | P13_4_err_max_deg | 1.563 |  | ch13_problems.py |  | see chapter |
| P13.5 | P13_5_frac_psi_lt30 | {"X": 0.1545138888888889, "Y": 0.0, "Z": 0.5517361111111111} |  | ch13_problems.py |  | see chapter |
| P13.6 | P13_6_ratio_cfg_over_F200 | 1.796 |  | ch13_problems.py |  | see chapter |
| P13.6 | P13_6_orbits_to_0p030 | 40.62 |  | ch13_problems.py |  | see chapter |
| P13.6 | P13_6_days_to_0p030 | 2.666 |  | ch13_problems.py |  | see chapter |
| P13.7 | P13_7_noise_err_max_deg | 0.1563 |  | ch13_problems.py |  | see chapter |
| P13.8 | P13_8_B0_2026_nT | 2.971e+04 |  | ch13_problems.py |  | see chapter |
| P13.8 | P13_8_B0_2029_nT | 2.966e+04 |  | ch13_problems.py |  | see chapter |
| P13.8 | P13_8_change_nT | -48.45 |  | ch13_problems.py |  | see chapter |
| P13.8 | P13_8_change_pct | -0.1631 |  | ch13_problems.py |  | see chapter |
| P13.8 | P13_8_pole_move_deg | 0.1242 |  | ch13_problems.py |  | see chapter |

## From `analysis/NUMBERS_ch14.md` (Chapter 14)

## NUMBERS — Chapter 14, Drag, orbital decay and lifetime

Run 2026-12-01: `python3 ch14_lifetime.py; python3 ch14_disposal.py; python3 ch14_storm_drag.py; python3 ch14_problems.py`
(pymsis 0.13, NRLMSIS 2.1 and NRLMSISE-00). Inputs: prop.yaml (B 77.9 kg/m², design ρ, disposal plan, budget);
TLE a = 6871.9 km; mean WGS-84 altitude 505.8 km (H1); SWPC predicted_solar_cycle.json and GFZ Kp/ap/F10.7 file
(cached in analysis/data/ by the Chapter 1 scripts); S5 B = 21 kg/m² (S5 NUMBERS.md finding 1).
`[ASSUMPTION: Ap = 15 except in the storm run]`, `[ASSUMPTION: Cycle 26 = Cycle 24 observed shifted +22.0 yr]`,
`[ASSUMPTION: non-rotating atmosphere in the decay integrals; C_D within B]`. Labels: C unless marked.

| ID | Quantity | Value | Unit | Script | Inputs | Independent check |
|---|---|---|---|---|---|---|
| R14.1 | Global-mean ρ at 513 km, F70/F140/F200 | 8.69e-14 / 5.54e-13 / 1.39e-12 | kg/m³ | ch14_lifetime.py | NRLMSIS 2.1, 4 dates, 15°×5°, Ap 15 | H3 F200 1.4e-12 ✓ |
| R14.2 | Global-mean ρ at 505.8 km, F70/F140/F200 | 9.9e-14 / 6.17e-13 / 1.53e-12 | kg/m³ | ch14_lifetime.py | same | ratio 505.8/513 F140 = 1.115 |
| R14.3 | F200/F70 density ratio at 505.8 km | 15.5 | — | ch14_problems.py |  | H3 "16×" at 513 ✓ order |
| R14.4 | NRLMSIS 2.1 / NRLMSISE-00 at 505.8 km, F140 / F70 | 0.894 / 0.893 | — | ch14_lifetime.py | pymsis version 0 vs 2.1 | Second model ✓ |
| R14.5 | LTAN-orbit average / global mean, F140 (Mar/Jun/Sep/Dec; mean) | 1.134 / 0.732 / 0.976 / 0.953; 0.949 | — | ch14_problems.py | track geometry with LST fixed | Epoch-day ratio 0.759 |
| R14.6 | Scale height at 505.8 km F140; closed-form τ; error vs integration | 65.7 km; 5.02 yr; 6.7 % |  | ch14_lifetime.py | D1 §7.3.3 form | Closed form longer as expected ✓ |
| R14.7 | CIRA-72 method reproduction, natural decay 513 km | 4.955 | yr | ch14_lifetime.py | prop.yaml method | prop.yaml 5.0, H3 4.95 ✓ |
| R14.11 | Sustained F70: life from 513 / 505.8 (B 77.9); 505.8 (B 21) | 27.76 / 24.09; 6.50 | yr | ch14_lifetime.py | R_eff = a − 505.8 km | 513 column = H3 (27.7/5.28/2.35) ✓ |
| R14.12 | Sustained F140: life from 513 / 505.8 (B 77.9); 505.8 (B 21) | 5.28 / 4.70; 1.27 | yr | ch14_lifetime.py | R_eff = a − 505.8 km | 513 column = H3 (27.7/5.28/2.35) ✓ |
| R14.13 | Sustained F200: life from 513 / 505.8 (B 77.9); 505.8 (B 21) | 2.35 / 2.12; 0.57 | yr | ch14_lifetime.py | R_eff = a − 505.8 km | 513 column = H3 (27.7/5.28/2.35) ✓ |
| R14.F.pred | Forecast life: SWPC median + Cycle 24 analogue; from 513 / 505.8 (B 77.9); 505.8 (B 21) | 10.52 / 9.91; 2.37 | yr | ch14_lifetime.py | SWPC JSON to 2030-12; GFZ F10.7obs +22 yr [ASSUMPTION] | Between sustained bounds ✓ |
| R14.F.high75 | Forecast life: upper quartile + analogue; from 513 / 505.8 (B 77.9); 505.8 (B 21) | 9.80 / 9.17; 1.51 | yr | ch14_lifetime.py | SWPC JSON to 2030-12; GFZ F10.7obs +22 yr [ASSUMPTION] | Between sustained bounds ✓ |
| R14.F.low75 | Forecast life: lower quartile + analogue; from 513 / 505.8 (B 77.9); 505.8 (B 21) | 11.15 / 10.38; 4.35 | yr | ch14_lifetime.py | SWPC JSON to 2030-12; GFZ F10.7obs +22 yr [ASSUMPTION] | Between sustained bounds ✓ |
| R14.F.pred_weak26 | Forecast life: median, then F10.7 70; from 513 / 505.8 (B 77.9); 505.8 (B 21) | 22.71 / 19.15; 2.37 | yr | ch14_lifetime.py | SWPC JSON to 2030-12; GFZ F10.7obs +22 yr [ASSUMPTION] | Between sustained bounds ✓ |
| R14.17 | Forecast mean F10.7 over 2026-08..2028-08 | 109.0 | sfu | ch14_lifetime.py |  | Between 70 and 140 ✓ |
| R14.18 | Altitude for 5 yr F70 / 25 yr F70 / 5 yr F140 | 430.5 / 507.7 / 509.6 | km | ch14_lifetime.py | bisection | Consistent with Table 14.2 ✓ |
| R14.20 | F70: track ρ; decay rate; a_D; ΔV/yr B77.9; ΔV/yr B21 | 7.62e-14; 1.62 km/yr; 2.89e-08 m/s²; 0.91; 3.38 m/s |  | ch14_lifetime.py | v_rel 7685 m/s | Dimensional ✓ |
| R14.21 | F140: track ρ; decay rate; a_D; ΔV/yr B77.9; ΔV/yr B21 | 4.69e-13; 9.94 km/yr; 1.78e-07 m/s²; 5.61; 20.81 m/s |  | ch14_lifetime.py | v_rel 7685 m/s | Dimensional ✓ |
| R14.22 | F200: track ρ; decay rate; a_D; ΔV/yr B77.9; ΔV/yr B21 | 1.11e-12; 23.6 km/yr; 4.22e-07 m/s²; 13.33; 49.43 m/s |  | ch14_lifetime.py | v_rel 7685 m/s | Dimensional ✓ |
| R14.24 | prop.yaml design-case ΔV/yr recomputed | 7.56 | m/s | ch14_lifetime.py | ρ 6.45e-13, v 7605 | ×2 = 15.1 m/s budget ✓ |
| R14.25 | 2-yr ΔV: forecast median / upper quartile / B21 median (global mean 505.8) | 7.50 / 10.65 / 27.8 | m/s | ch14_problems.py | monthly forecast | B21 ×77.9/21 scaling ✓ |
| R14.30 | Perigee-lowering ΔV 513→390 / 405 / 360 | 34.32 / 30.09 / 42.81 | m/s | ch14_disposal.py | R 6378.137 spherical | prop.yaml 34.3/30.1/42.8 ✓ |
| R14.31 | CIRA disposal residual life mean / min | 1.46 / 4.17 | yr | ch14_disposal.py | prop.yaml method | prop.yaml 1.5 / 4.2 ✓ |
| R14.32 | Eccentric integrator at e=0 (CIRA, 513 km) | 4.951 | yr | ch14_disposal.py |  | Circular 4.955 ✓ |
| R14.33 | NRLMSIS disposal life sustained F70 / F140 | 6.30 / 1.63 | yr | ch14_disposal.py |  | prop.yaml quotes 7.2 (F70), averaging unrecorded |
| R14.D.2028-08.pred | Disposal from 2028-08, pred: with burn / no burn | 5.00 / 10.44 | yr | ch14_disposal.py |  | Burn always shortens ✓ |
| R14.D.2028-08.low75 | Disposal from 2028-08, low75: with burn / no burn | 5.19 / 10.79 | yr | ch14_disposal.py |  | Burn always shortens ✓ |
| R14.D.2028-08.weak26 | Disposal from 2028-08, weak26: with burn / no burn | 5.81 / 27.13 | yr | ch14_disposal.py |  | Burn always shortens ✓ |
| R14.D.2029-08.pred | Disposal from 2029-08, pred: with burn / no burn | 4.42 / 10.21 | yr | ch14_disposal.py |  | Burn always shortens ✓ |
| R14.D.2029-08.low75 | Disposal from 2029-08, low75: with burn / no burn | 4.47 / 10.37 | yr | ch14_disposal.py |  | Burn always shortens ✓ |
| R14.D.2029-08.weak26 | Disposal from 2029-08, weak26: with burn / no burn | 6.19 / 27.60 | yr | ch14_disposal.py |  | Burn always shortens ✓ |
| R14.40 | Disposal 2028-08 median with apogee 505.8 km | 4.82 | yr | ch14_disposal.py |  | Lower apogee ⇒ shorter ✓ |
| R14.41 | Perigee and ΔV for 5 yr at sustained F70 | 374.5 km; 38.71 m/s |  | ch14_disposal.py | bisection | — |
| R14.42 | Perigee and ΔV for 4 yr, weak Cycle 26, from 2028-08 | 366.9 km; 40.84 m/s |  | ch14_disposal.py | bisection | — |
| R14.50 | May 2024: quiet ρ; peak ρ; ratio; peak time | 1.08e-12; 3.06e-12; 2.83; 2024-05-11T03:00:00+00:00 | kg/m³ | ch14_storm_drag.py | GFZ ap/F10.7; 81-day F10.7 176.2 | Kp max 9, ap max 400 |
| R14.51 | 24-h mean excess from onset (10 May 15 UT) | 1.57e-12 | kg/m³ | ch14_storm_drag.py |  | — |
| R14.52 | Δa and along-track error after 24 h, B77.9 / B21 | 91 m, 6.55 km / 338 m, 24.3 km |  | ch14_storm_drag.py | ds = ¾ n δȧ t² | Numeric 6.55 / 24.29 km ✓ |
| P14.1 | P14_1_dadt_F140_km_yr | 9.941 |  | ch14_problems.py |  | see chapter |
| P14.2 | P14_2_life_B50_F140 | 3.019 |  | ch14_problems.py |  | see chapter |
| P14.2 | P14_2_life_B120_F140 | 7.245 |  | ch14_problems.py |  | see chapter |
| P14.3 | P14_3_dv_F200 | 13.33 |  | ch14_problems.py |  | see chapter |
| P14.4 | P14_4_hp_5yr_F70 | 374.5 |  | ch14_problems.py |  | see chapter |
| P14.4 | P14_4_dv | 38.71 |  | ch14_problems.py |  | see chapter |
| P14.5 | P14_5_ds_B77p9_km | 6.548 |  | ch14_problems.py |  | see chapter |
| P14.5 | P14_5_ds_B21_km | 24.29 |  | ch14_problems.py |  | see chapter |
| P14.6 | P14_6_ratio | 0.8945 |  | ch14_problems.py |  | see chapter |
| P14.7 | P14_7_weak26_yr | 5.813 |  | ch14_problems.py |  | see chapter |
| P14.8 | P14_8_B21_forecast_yr | 2.37 |  | ch14_problems.py |  | see chapter |
| R14.60 | Sustained F10.7 = 250 (ECSS high case, D3-DR-01 sensitivity): global-mean ρ at 505.8 km; lifetime; make-up ΔV/yr (global mean) | 2.53e-12 kg/m³; 1.36 yr; 30.3 m/s | — | ch14_problems.py | B 77.9 | F200 global-mean ΔV 18.3 m/s/yr; monotonic ✓ |

## From `analysis/NUMBERS_ch15.md` (Chapter 15)

## NUMBERS — Chapter 15, Micrometeoroids and orbital debris

Run 2026-12-01: `python3 ch15_mmod.py; python3 ch15_problems.py`. Models: Grün (ECSS-E-ST-10-04C cl. 10.2.4.1 via
SPENVIS-ECSS-MET), focusing/shielding and NASA-90 debris (SPENVIS-METDEB), Cour-Palais single-wall BLE (NASA-MMOD-HB
eqs 4-1, 4-2, 4-5). Geometry geometry.yaml; exposure 2 yr (prop.yaml); epoch 2027.
`[ASSUMPTION: debris 10 km/s, 2.8 g/cm³, horizontal azimuth uniform ±90°]`, `[ASSUMPTION: meteoroid 20 km/s, 1.0 g/cm³ for d_c]`,
`[ASSUMPTION: Al 6061-T6 ρ 2.70 g/cm³, BHN 95, C_t 5.1 km/s]`. Labels: C unless marked.

| ID | Quantity | Value | Unit | Script | Inputs | Independent check |
|---|---|---|---|---|---|---|
| R15.1 | Focusing G; mean shielding ξ; η | 1.941; 0.669; 70.2° | — | ch15_mmod.py | h 505.8 km | Sphere-average check 0.669132 vs 0.669132 ✓ |
| R15.2 | Per-face unblocked meteoroid fraction +Z / horizontal / −Z | 1.000 / 0.711 / 0.115 | — | ch15_mmod.py | cos-weighted hemisphere | Limits 1 and cos²η ✓ |
| R15.3 | Debris face factors ram / side; wing pair | 0.636 / 0.318; 0.405 | — | ch15_mmod.py | azimuth ±90° [ASSUMPTION] | 2/π, 1/π, (2/π)² ✓ |
| R15.4 | S (13-month mean F10.7obs, 2025-08..2026-08) | 139.3 | sfu | ch15_mmod.py | GFZ | — |
| R15.5.0.01 | NASA-90 tumbling flux / Grün plate flux, d ≥ 0.01 cm | 3.13 / 4.67 | m⁻² yr⁻¹ | ch15_mmod.py | 2027 | — |
| R15.5.0.1 | NASA-90 tumbling flux / Grün plate flux, d ≥ 0.1 cm | 0.00991 / 0.00135 | m⁻² yr⁻¹ | ch15_mmod.py | 2027 | — |
| R15.5.1 | NASA-90 tumbling flux / Grün plate flux, d ≥ 1 cm | 4.28e-05 / 4.17e-07 | m⁻² yr⁻¹ | ch15_mmod.py | 2027 | — |
| R15.5.10 | NASA-90 tumbling flux / Grün plate flux, d ≥ 10 cm | 4.78e-06 / 4.13e-11 | m⁻² yr⁻¹ | ch15_mmod.py | 2027 | — |
| R15.6 | Particle-in-box >1 cm vs NASA-90 cross flux | 0.000298 vs 0.000171; ratio 1.74 | m⁻² yr⁻¹ | ch15_mmod.py | ESA-SER2025 1.2e6, 200–2000 km, 10 km/s | Order of magnitude ✓ |
| R15.7 | Handbook check t/d at perforation, glass 5.9 km/s | 3.20 | — | ch15_mmod.py | Cour-Palais | NASA-MMOD-HB Fig 4-2 t/d = 3 ✓ |
| R15.T0.5 | Wall 0.5 mm: d_c debris / meteoroid (normal); N; PNP | 0.132 / 0.139 mm; 1.1030; 0.332 |  | ch15_mmod.py | Al 6061-T6 ρ 2.70, BHN 95, Ct 5.1 [ASSUMPTION] | Scaling ~t^-2.4 ✓ |
| R15.T1 | Wall 1 mm: d_c debris / meteoroid (normal); N; PNP | 0.254 / 0.267 mm; 0.1846; 0.831 |  | ch15_mmod.py | Al 6061-T6 ρ 2.70, BHN 95, Ct 5.1 [ASSUMPTION] | Scaling ~t^-2.4 ✓ |
| R15.T1.5 | Wall 1.5 mm: d_c debris / meteoroid (normal); N; PNP | 0.374 / 0.393 mm; 0.0644; 0.938 |  | ch15_mmod.py | Al 6061-T6 ρ 2.70, BHN 95, Ct 5.1 [ASSUMPTION] | Scaling ~t^-2.4 ✓ |
| R15.T2 | Wall 2 mm: d_c debris / meteoroid (normal); N; PNP | 0.491 / 0.516 mm; 0.0308; 0.970 |  | ch15_mmod.py | Al 6061-T6 ρ 2.70, BHN 95, Ct 5.1 [ASSUMPTION] | Scaling ~t^-2.4 ✓ |
| R15.T2.5 | Wall 2.5 mm: d_c debris / meteoroid (normal); N; PNP | 0.606 / 0.637 mm; 0.0174; 0.983 |  | ch15_mmod.py | Al 6061-T6 ρ 2.70, BHN 95, Ct 5.1 [ASSUMPTION] | Scaling ~t^-2.4 ✓ |
| R15.T3 | Wall 3 mm: d_c debris / meteoroid (normal); N; PNP | 0.720 / 0.757 mm; 0.0110; 0.989 |  | ch15_mmod.py | Al 6061-T6 ρ 2.70, BHN 95, Ct 5.1 [ASSUMPTION] | Scaling ~t^-2.4 ✓ |
| R15.T4 | Wall 4 mm: d_c debris / meteoroid (normal); N; PNP | 0.946 / 0.995 mm; 0.0054; 0.995 |  | ch15_mmod.py | Al 6061-T6 ρ 2.70, BHN 95, Ct 5.1 [ASSUMPTION] | Scaling ~t^-2.4 ✓ |
| R15.8 | Thickness for PNP 0.99 | 3.11 | mm | ch15_mmod.py | bisection | Between 3 and 4 mm rows ✓ |
| R15.9.1 | Wing impacts > 1 mm, 2 yr: debris / met / total | 0.00919 / 0.00201 / 0.0112 | — | ch15_mmod.py | 2 wings, both sides | — |
| R15.9.0.1 | Wing impacts > 0.1 mm, 2 yr: debris / met / total | 2.9 / 6.93 / 9.84 | — | ch15_mmod.py | 2 wings, both sides | — |
| R15.10 | Effective debris area; P(≥1 mm) / P(≥1 cm) / P(≥10 cm), 2 yr | 0.192 m²; 0.0151 / 6.6e-05 / 7.3e-06 |  | ch15_mmod.py |  | Poisson ✓ |
| P15.1 | P15_1_wing_gt0p1mm | {"debris": 2.9029905394551863, "met": 6.934568207163963, "total": 9.837558746619148} |  | ch15_problems.py |  | see chapter |
| P15.2 | P15_2_t_PNP99_mm | 3.113 |  | ch15_problems.py |  | see chapter |
| P15.3 | P15_3_ram_debris | 0.03471 |  | ch15_problems.py |  | see chapter |
| P15.3 | P15_3_ram_met | 0.004337 |  | ch15_problems.py |  | see chapter |
| P15.3 | P15_3_wake_met | 0.004337 |  | ch15_problems.py |  | see chapter |
| P15.4 | P15_4_debris_ratio_800_over_506 | 1.867 |  | ch15_problems.py |  | see chapter |
| P15.4 | P15_4_met_ratio_800_over_506 | 1.048 |  | ch15_problems.py |  | see chapter |
| P15.5 | P15_5_P_ge1cm | 6.563e-05 |  | ch15_problems.py |  | see chapter |
| P15.5 | P15_5_P_ge10cm | 7.335e-06 |  | ch15_problems.py |  | see chapter |
| P15.6 | P15_6_dc_1mm_debris_mm | 0.2544 |  | ch15_problems.py |  | see chapter |
| P15.7 | P15_7_P_ge1mm | 0.01509 |  | ch15_problems.py |  | see chapter |
| T15.debris_share_1p5 | T15_debris_share_1p5 | 0.777 |  | ch15_problems.py |  | arithmetic ✓ |
| T15.ram_share_1p5 | T15_ram_share_1p5 | 0.6059 |  | ch15_problems.py |  | arithmetic ✓ |
| T15.N_1p5 | T15_N_1p5 | 0.06444 |  | ch15_problems.py |  | arithmetic ✓ |
| T15.PNP_1p5 | T15_PNP_1p5 | 0.9376 |  | ch15_problems.py |  | arithmetic ✓ |
| T15.PNP_2p5 | T15_PNP_2p5 | 0.9827 |  | ch15_problems.py |  | arithmetic ✓ |
| T15.PNP_1 | T15_PNP_1 | 0.8314 |  | ch15_problems.py |  | arithmetic ✓ |
| T15.mass_2p5mm_skin_kg | T15_mass_2p5mm_skin_kg | 1.916 |  | ch15_problems.py |  | arithmetic ✓ |
| T15.mass_ram_extra_1mm_kg | T15_mass_ram_extra_1mm_kg | 0.2233 |  | ch15_problems.py |  | arithmetic ✓ |
| T15.PNP_ram2p5_rest1p5 | T15_PNP_ram2p5_rest1p5 | 0.9641 |  | ch15_problems.py |  | arithmetic ✓ |
| T15.met_mass_at_dc1p5_g | T15_met_mass_at_dc1p5_g | 3.171e-05 |  | ch15_problems.py |  | arithmetic ✓ |
| R15.T1.88 | Wall 1.88 mm (Ch. 6 ±X panel Al-eq): d_c debris / meteoroid; N; PNP | 0.463 / 0.486 mm; 0.0360; 0.965 | — | ch15_mmod.py | as above | Between 1.5 and 2.0 mm rows ✓ |

## From `analysis/NUMBERS_ch16.md` (Chapter 16)

## NUMBERS — Chapter 16, Environment specification, verification and space-weather operations

Run 2026-12-01: `python3 ch16_swx_attribution.py; python3 ch16_problems.py; python3 ch16_spec_table.py`.
Inputs: ch07_see_rate.out.json and ch07_edac_scrub.out.json (Chapter 7), ch13_mtq_authority.out.json,
ch14_storm_drag.out.json; obdh_basic.py (SEU constant, scrub model), s12_definitions.yaml (0x031E limit 5),
s19_rules.yaml (OBC_MEMORY_SCRUB, function 51). `[ASSUMPTION: Ch. 7 one-day rate profile repeated daily]`,
`[ASSUMPTION: day 4 SEP day at the Ch. 7 worst-week rate, high-latitude shape]`. Labels: C unless marked.

| ID | Quantity | Value | Unit | Script | Inputs | Independent check |
|---|---|---|---|---|---|---|
| R16.1 | Quiet upsets/day from the Ch. 7 one-day profile; Ch. 7 orbit average (LIS) | 9.73; 10.67 | day⁻¹ | ch16_swx_attribution.py | ch07_see_rate.out.json series_rate, bits 2³¹ | Within Ch. 7 range 5.2–10.7 ✓ |
| R16.2 | Simulator upsets/day; Ch. 7 worst week | 12.96; 248 | day⁻¹ | ch16_swx_attribution.py | obdh_basic.py 1.5e-4 /s | H5 ✓ |
| R16.3 | SAA mask: time share; rate share | 2.29 %; 34.4 % | — | ch16_swx_attribution.py | trapped rate > 10× mean | Ch. 7 trapped share 34 % ✓ |
| R16.4 | Polar mask: time share; rate share | 29.5 %; 51.2 % | — | ch16_swx_attribution.py | GCR rate > 2× mean | — |
| R16.5 | Synthetic week: events physical / expected; uniform / expected | 309 / 306.8; 96 / 90.7 | — | ch16_swx_attribution.py | seed 16; day 4 SEP scaled ×40.0 on GCR part [ASSUMPTION] | Poisson ✓ |
| R16.6 | Daily counts physical; uniform | [4, 7, 8, 259, 13, 11, 7]; [15, 11, 10, 16, 14, 19, 11] | — | ch16_swx_attribution.py |  | — |
| R16.7 | Day-4 / quiet-day mean; day-4 polar share | 31.1; 84.2 % | — | ch16_swx_attribution.py |  | — |
| R16.8.attr_saa_physical | Attribution quiet days, SAA, physical: in-mask / N; share; z | 15 / 50; 30.0 %; 13.1 | — | ch16_swx_attribution.py | binomial vs time share | Null case |z| < 1 ✓ |
| R16.8.attr_saa_sim | Attribution quiet days, SAA, uniform: in-mask / N; share; z | 1 / 80; 1.2 %; -0.6 | — | ch16_swx_attribution.py | binomial vs time share | Null case |z| < 1 ✓ |
| R16.8.attr_polar_physical | Attribution quiet days, polar, physical: in-mask / N; share; z | 27 / 50; 54.0 %; 3.8 | — | ch16_swx_attribution.py | binomial vs time share | Null case |z| < 1 ✓ |
| R16.8.attr_polar_sim | Attribution quiet days, polar, uniform: in-mask / N; share; z | 24 / 80; 30.0 %; 0.1 | — | ch16_swx_attribution.py | binomial vs time share | Null case |z| < 1 ✓ |
| R16.9.sim | FDIR replay (sim): upsets/day; scrubs/day | 12.27; 4.03 | day⁻¹ | ch16_swx_attribution.py | s12 0x031E >5; −3 per 20-min scrub | ~1 scrub per 3 upsets ✓ |
| R16.9.quiet | FDIR replay (quiet): upsets/day; scrubs/day | 9.23; 3.03 | day⁻¹ | ch16_swx_attribution.py | s12 0x031E >5; −3 per 20-min scrub | ~1 scrub per 3 upsets ✓ |
| R16.9.sep | FDIR replay (sep): upsets/day; scrubs/day | 246.67; 37.67 | day⁻¹ | ch16_swx_attribution.py | s12 0x031E >5; −3 per 20-min scrub | ~1 scrub per 3 upsets ✓ |
| R16.10 | Scrub duty: SEP; quiet; simulator | 52.3 %; 4.2 %; 5.6 % | — | ch16_problems.py | 20 min per scrub | Arithmetic ✓ |
| R16.11 | Worst week, expected uncorrectable words: daily scrub; no scrub | 0.0032; 0.023 | per week | ch16_problems.py | ch07_edac_scrub.out.json | Ch. 7 ✓ |
| R16.12 | P16.4 binomial tail P(X ≥ 5), n = 12, p = SAA time share; Ch. 7 expectation | 4.4e-06; 4.1 | — | ch16_problems.py |  | — |
| R16.13 | Analogue storm days G1+ / G3+; mean interval G1+ | 74 / 3; 9.9 d | — | ch16_problems.py | ch13_mtq_authority.out.json | — |
| R16.14 | Appendix D: lines; from scripts; quoted from text | 45; 18; 24 | — | ch16_spec_table.py | all chapter outputs | — |

## GenCube review pass (2026-12-15)

No script was changed and no existing number moved. The rows below are hand arithmetic on values already in this
log, added with the new text; a later pass should move them into the chapter scripts.

| # | Quantity | Value | Unit | Label | Inputs | Check |
|---|---|---|---|---|---|---|
| G-1 | Margin of a 20 krad(Si) part on the solid-sphere dose at 2.5 mm (§6.7, cross-reference to D4-DR-09) | 2.93 | — | C (hand) | 20 / 6.82 (NUMBERS_ch06) | D4 `ch11_rha.py` prints 2.93 from this volume's result file |
| G-2 | Margin on the bare sector dose of a board stated at 10 krad and at 24 krad (§8.4.5) | 3.4; 8.2 | — | C (hand) | 10 / 2.91; 24 / 2.91 | 3.4 is the RDM already printed in §6.6; 24/2.91 = 8.25 |
| G-3 | Ballistic coefficient at S5's 0.265 m² with the 12.378 kg wet mass (§14.1.2) | 21.2 (text: ≈ 21) | kg/m² | C (hand) | 12.378 / (2.2 × 0.265) | 12.40 kg gives 21.3; unchanged to two figures |
| G-4 | Vendor statements, hole-tie values, bake-out and residual-dipole figures quoted in §8.4.5, §9.4.3, §11.6.1, §13.4.1, and ISED decisions D9, D15, D19 in §14.7.1 | as printed | — | K (source) | SOURCES.md section H | each marked to be confirmed against its document |
