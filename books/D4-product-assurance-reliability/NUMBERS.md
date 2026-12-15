# D4 — Number log

Every computed number in the volume, with the script that produces it, its inputs and an independent check. Rerun with `python3 analysis/00_baseline_check.py` (add `--json` for machine-readable output). All values below are from the run of 2026-12-01 (Python 3, numpy 2.5.3, PyYAML 6.0.3; Monte Carlo seed 20261201).

Labels: **[C]** calculated, **[E]** estimated (basis given), **[A]** assumed (`[ASSUMPTION: …]`).

## Inputs read from the configuration

| Input | Value | Source | Label |
|---|---|---|---|
| Design life $T$ | 3.0 y = 26 298 h (365.25 d/y) | `sim/configs/eosat1/subsystems/eps.yaml: array_losses.design_life_years` | config |
| Reaction wheels | 4, pyramid, any 3 span R³ | `subsystems/aocs.yaml: reaction_wheels.count`, comment on 3-of-4 condition number | config |
| Redundancy architecture | OBC A/B cold; transponder P/R cold; PDM A/B cold; magnetometer single; ST1/ST2 | `manual/00_mission_overview.md` §4.3; `manual/02_aocs.md` §2.1 | config |
| Unit failure rates | FIT per type (battery 800, eps 1500, solar_array 400 + one-shot 0.99, obc 1500, transceiver 2000, antenna 100 + one-shot 0.98, reaction_wheel 1500, star_tracker 1500, magnetorquer 100, sun_sensor 300, thermal 100, structure 10, payload 1000, harness 50, default 1000) | `design/configs/reliability_rates.yaml` (C2O planning values, marked unverified in that file) | [A] |
| Dormant ratio (cold spares) | 0.1 | `design/configs/reliability_rates.yaml: dormant_ratio` | [A] |
| Battery | 100 Wh; OCV 24.0–33.6 V; 28.8 V nominal | `eps.yaml: battery.*` | config |
| Bus over-voltage flag | 34.0 V | `simulation.yaml: eps.bus_protection.ov_v` | config |
| Propellant tank | 560 cm³; 22.0 bar BOL; 9.33 bar EOL; 0.400 kg at 1240 kg/m³ | `prop.yaml` | config |
| Power: wing cell area, BOL constant, peak, EOL worst-beta generation, nominal load | 0.120 m²/wing; 292 W/m²; 88.6 W; 45.1 W; 22.9 W | `eps.yaml` (area, K comment); `manual/00_mission_overview.md` §4.2; O1 `NUMBER_LOG.md` power profiles | config / O1 log |

Assumptions specific to the baseline RBD (all to be confirmed; see PLAN.md open question 3 and EOSAT1_EXTENSIONS.md):

- `[ASSUMPTION: EPS FIT 1500 split equally into EPS control/MPPT (750, single) and PDM (750, cold pair A/B)]`
- `[ASSUMPTION: magnetometer and gyro unit have no C2O type and take default_fit 1000 each; the three FOG axes are one block]`
- `[ASSUMPTION: solar wings are 1-of-2 (see H1 check), body panels one block with no deployment]`
- `[ASSUMPTION: star cameras hot-redundant 1-of-2]`
- `[ASSUMPTION: UHF beacon, GPS and propulsion outside the mission-success chain]`
- `[ASSUMPTION: perfect switching (coverage 1) and no common-cause failure in the baseline]`
- `[ASSUMPTION: pressurant is nitrogen, γ = 1.4]` (X7)

## Headline numbers

### H1 — EOSAT-1 mission-success reliability

| Quantity | Value | Label | Script / inputs |
|---|---|---|---|
| $R(3\,\mathrm{y})$, redundant architecture | 0.830 (0.830295) | [C] | `00_baseline_check.py` H1; 18-block RBD on the inputs above |
| $R(1\,\mathrm{y})$, redundant architecture | 0.930 (0.929808) | [C] | same, $t$ = 8766 h |
| $R(3\,\mathrm{y})$, single string (no spares, k units of k-of-n) | 0.629 (0.629318) | [C] | same, `redundant=False` |
| Largest unreliability contributors at 3 y | magnetometer 0.026, gyro unit 0.026, payload 0.026, S-band patch release 0.023, battery 0.021, EPS control 0.020 | [C] | same |
| One wing's share of BOL peak | 0.40 | [E] | 0.120 m² × 292 W/m² / 88.6 W |
| EOL worst-beta orbit-average generation with one wing | ≈ 27 W (27.3) vs nominal load 22.9 W | [E] | 45.1 W × (1 − 0.40); assumes generation scales with the peak share; to be replaced by a `sim/tools/power_budget.py` run |

**Independent check.** Monte Carlo of the same logic with sampled exponential lifetimes and one-shot Bernoulli trials (4 × 10⁵ histories): 0.8300 ± 0.0006 (1σ), −0.4σ from the closed form. Limiting check: at $t$ = 0 the closed form returns only the one-shot probabilities, 0.98 × (1 − 0.01²) = 0.9799 (patch release; wings 1-of-2), and the script reproduces 0.979902; this bounds $R(t)$ from above. Order of magnitude: the C2O table was tuned so a single-string 3U sits at 0.8–0.9 for its first year; EOSAT-1's single-string first-year value from the same table is 0.840 (`system_r(t=8766, redundant=False)`), slightly below that band because EOSAT-1 carries more units (propulsion excluded) than a 3U.

### H2 — Cold-standby OBC pair

| Quantity | Value | Label | Script / inputs |
|---|---|---|---|
| Single OBC, $R(3\,\mathrm{y})$ | 0.9613 | [C] | λ = 1500 FIT, $T$ = 26 298 h |
| Cold pair, d = 0.1 | 0.99917 | [C] | $R = e^{-\lambda T}[1 + (1 - e^{-d\lambda T})/d]$ |
| Limit d → 0 | 0.99924 | [C] | $e^{-\lambda T}(1 + \lambda T)$ |
| Limit d = 1 | 0.99850 | [C] | equals hot parallel $1-(1-R)^2$ = 0.99850 |

**Independent check.** Monte Carlo with 1.6 × 10⁷ histories: 0.99917 ± 0.00001. A separate run during planning (4.8 × 10⁷ histories) gave 0.999169 ± 0.000004 against the closed form 0.999167, and numerical quadrature of the conditioning integral gave 0.999167. The two limits bracket the d = 0.1 value as they must.

### H3 — First-year survival of a launched CubeSat (published Weibull fit)

| Quantity | Value | Label | Script / inputs |
|---|---|---|---|
| $R(365.25\,\mathrm{d})$ after a successful launch | 0.251 | [C] | β = 0.54, η = 200.25 d (KAMINSKIY-GSFC-2015) |
| Weibull median life | 101.6 d | [C] | $\eta(\ln 2)^{1/\beta}$ |
| Hazard at 30 d relative to 365 d | 3.2 | [C] | $(30/365)^{\beta-1}$ |

**Independent check.** The report's non-parametric Kaplan–Meier median is 110 d; the Weibull median of 101.6 d is within 8 %, consistent with the report's moderate fit quality (R² = 0.92). β < 1 gives a falling hazard, which matches the report's own reading of decreasing failure rate.

### H4 — Small-satellite failure fraction, 2009–2016

| Quantity | Value | Label | Script / inputs |
|---|---|---|---|
| Failed or partly failed | 163 of 383 = 0.426 | [C] from published 42.6 % of 383 (JACKLIN-2019) | count rounded from the percentage |
| Wilson 95 % interval | [0.377, 0.476] | [C] | normal-score interval |

**Independent check.** Exact Clopper–Pearson interval by bisection on the binomial CDF: [0.376, 0.477], agreeing with Wilson to 0.002. Review 2026-12-03: the report's Table 3 summed over 2009–2016 gives 160 of 383 (0.418, Wilson [0.369, 0.468]); the 163 used here corresponds to the quoted 42.6 %, and Chapter 4 states both (`ch04_prediction.py`, 4B, `2009-2016 (Table 3)`). Caveat carried to the text: Jacklin presumes failure where no post-launch publication exists, so the fraction is an upper-leaning estimate.

### H5 — Ceramic capacitor rating on the EOSAT-1 bus

| Quantity | Value | Label | Script / inputs |
|---|---|---|---|
| Highest configured bus voltage | 34.0 V | config | max(`soc_100_v` 33.6, `ov_v` 34.0) |
| Minimum rated voltage | 56.7 V | [C] | 34.0 / 0.60 (EEE-INST-002 ceramic factor) |
| Selected standard rating | 63 V | [C] | next standard value ≥ 56.7 V |
| Stress ratio at 34.0 V | 0.54 | [C] | ≤ 0.60 required |

**Independent check.** Reverse calculation: 63 V × 0.60 = 37.8 V allowed, above every voltage any EOSAT-1 config defines (33.4 V bus cap code constant, 33.6 V full-charge OCV, 34.0 V OV flag). The ECSS-Q-ST-30-11C Rev.2 factor for the same family is to be read and compared in Chapter 10.

### H6 — Stored energies for the safety case

| Quantity | Value | Label | Script / inputs |
|---|---|---|---|
| Battery stored energy | 360 kJ | [C] | 100 Wh × 3.6 kJ/Wh |
| Tank ullage at BOL | 237.4 cm³ | [C] | 560 − 400/1.240 cm³ |
| Pneumatic energy, adiabatic expansion to 1 atm (N₂) | 764 J | [C] | $\frac{p_0V}{\gamma-1}[1-(p_a/p_0)^{(\gamma-1)/\gamma}]$ |
| Pneumatic energy, isothermal expansion to 1 atm | 1608 J | [C] | $p_0 V \ln(p_0/p_a)$ |

**Independent check.** Isothermal blowdown of the computed ullage to an empty tank, 22.0 × 237.4/560 = 9.33 bar, reproduces `prop.yaml: tank_pressure_eol_bar` = 9.33, confirming the ullage. The adiabatic value must lie below the isothermal one for any γ > 1, which it does; both scale with $p_0V$ = 522 J (dimensional check). Battery energy exceeds the pneumatic energy by a factor of about 220, so the battery dominates the EOSAT-1 stored-energy hazard.

## Chapter number logs (merged 2026-12-03)

The per-chapter logs below are merged from `analysis/NUMBERS_ch*.md` and `analysis/NUMBERS_appendices.md` by the editorial review; the per-chapter files are kept. All scripts were rerun from a clean shell on 2026-12-03 and reproduced these values; changes made by the review are listed in `REVIEW.md`.

### NUMBERS — Chapter 1 (What product assurance is for)

*From `analysis/NUMBERS_ch01.md`.*

Script: `analysis/ch01_pa_plan.py` (imports `ch03_rbd_eosat1.py`, `ch02_distributions.py`; reads `analysis/data/pa_deliverables.yaml`). Run of 2026-12-01, Python 3.13, numpy 2.5.3, scipy 1.18.1, PyYAML 6.0.3. Labels: [C] calculated, [E] estimated, [A] assumed, [S] from a source.

| # | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|
| 1.1 | 27 | days | [C] | 1A: 28 Feb 2016 (upload) to 26 Mar 2016 (loss), JAXA-HITOMI-2016 §5.1.4 and timeline | Calendar count by hand: 1 day of Feb (29th, leap year) + 26 of March = 27 |
| 1.2 | 0.933 | – | [C] | 1A: 112 / 120 N m s, JAXA-HITOMI-2016 slides 35, 59 | Ratio < 1 consistent with Safe Hold triggered before the limit |
| 1.3 | 0.646 | – | [S] | KAMINSKIY-GSFC-2015 §6.2 (34 zero-day failures of 96) | 62/96 = 0.646 by hand |
| 1.4 | 110 | d | [S] | KAMINSKIY-GSFC-2015 §6.3.1 | – |
| 1.5 | 41.3 %, 6.1 % | – | [S] | JACKLIN-2019 abstract | 24.2 + 11 + 6.1 = 41.3 |
| 1.6 | 0.930 / 0.830 / 0.629 | – | [C] | 1D, from ch03 3A | Same as NUMBERS.md H1 (00_baseline_check.py) |
| 1.7 | 0.34 | – | [S] | KM survival at 365 d, KAMINSKIY-GSFC-2015 Table 6-1 (approximate reading) | Weibull fit gives 0.251 (ch02 2C), below KM as discussed in Ch. 2 |
| 1.8 | 9 power lines, 7 switchable | – | config | 1B, `eps.yaml: power_lines` | Manual 00 §4 lists obc and ttc_rx as non-switchable |
| 1.9 | 18 blocks, 12 single string, 6 redundant | – | [C] | 1B, ch03 BLOCKS | Count in Table 3.4 |
| 1.10 | 0.930 (single-string share), 0.765 (six candidates) | – | [C] | 1B: sums of block 1-R at 3 y: 0.1712/0.1841 and 0.1408/0.1841 | Sum of Table 3.4 single rows by hand |
| 1.11 | SRR 6, PDR 8, CDR 9, QR 6, AR 7, LRR 3 | deliverables | [C] | 1C from pa_deliverables.yaml | Visual count on Fig. 1.2 |
| 1.12 | 2 S-band patches | – | config | 1B, `ttc.yaml: sband_antennas` | Manual 05_ttc §2.3 |

Assumption carried: the PA deliverable slots in `pa_deliverables.yaml` are this book's tailoring for EOSAT-1, informed by ECSS-Q-ST-10C Rev.1 Annex D (informative), not a transcription of it `[ASSUMPTION]`.

### NUMBERS — Chapter 2 (Reliability functions)

*From `analysis/NUMBERS_ch02.md`.*

Script: `analysis/ch02_distributions.py` (reads `design/configs/reliability_rates.yaml`, `sim/configs/eosat1/subsystems/eps.yaml`, `analysis/data/ch03_power_budget.json`; imports `ch03_rbd_eosat1.py` for 2H). Run of 2026-12-01. Section labels (2A…2R) refer to the script output.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 2.1 | Design life $T$ | 26 298 | h | config | 3.0 y × 8766 h | – |
| 2.2 | OBC λ; MTBF | 1.5e-6; 666 667 (76.1 y) | h⁻¹; h | [C] 2A | 1500 FIT [A, X2] | 1e9/1500 by hand |
| 2.3 | λT; R(3 y) one OBC | 0.0394; 0.9613 | – | [C] 2A | | First order 1-λT = 0.9606, error 0.080 % ≈ (λT)²/2 = 0.078 % |
| 2.4 | R(MTBF) | 0.3679 | – | [C] 2B | e^-1 | Weibull R(η) = e^-1 for any β (Fig 2.1) |
| 2.5 | Wheel 120 000 h: R 1/3/5 y | 0.9296 / 0.8032 / 0.6940 | – | [C] 2B | D1 problem data | – |
| 2.6 | Time to R = 0.95 | 6155 h = 0.70 y | h | [C] 2B | -MTBF ln 0.95 | – |
| 2.7 | GSFC Weibull R(30 d), R(365.25 d), R(1000 d), R(η) | 0.699, 0.251, 0.092, 0.368 | – | [C] 2C | β 0.54, η 200.25 d [S] | KM approx. 0.60, 0.34, 0.19 [S]; R(η) = e^-1 |
| 2.8 | Weibull median | 101.6 | d | [C] 2C | η (ln 2)^(1/β) | KM median 110 d, −7.7 % |
| 2.9 | Weibull mean | 350.9 | d | [C] 2C | η Γ(1+1/β) | Numerical ∫R dt = 350.9 d |
| 2.10 | F(365.25 d) | 0.7493 | – | [C] 2C | | Numerical ∫ f dt = 0.7493 |
| 2.11 | h(30)/h(365); h(30); h(365) | 3.16; 6.46e-3; 2.05e-3 | –; d⁻¹ | [C] 2C | | (30/365)^(β−1) independent of η; NUMBERS.md H3 (3.2) |
| 2.12 | Exponential with 110 d median: R(30), R(365), R(1000) | 0.828, 0.100, 0.0018 | – | [C] 2C | λ = ln2/110 d⁻¹ | – |
| 2.13 | Regression on KM points: β, η, r² | 0.329, 243 d, 0.9924 | – | [C] 2D | 3 KM points | scipy.stats.linregress; R(365) from fit 0.319 vs KM 0.34 |
| 2.14 | S-band TX duty | 0.332 | – | [C] 2E | `sim/tools/power_budget.py` contact_stats.tx_duty_with_hold | – |
| 2.15 | Transceiver R(3 y): always on / operating / with dormant | 0.9488 / 0.9827 / 0.9792 | – | [C] 2E | 2000 FIT, d 0.1 [A] | Dormant value between the two limits; λ_eff = 798 FIT = 2000 (0.332 + 0.668×0.1) |
| 2.16 | Ratio of unreliabilities always-on / dormant | 2.47 | – | [C] 2R | | – |
| 2.17 | 1000 FIT, 25 % duty: R always / operating / dormant | 0.9740 / 0.99345 / 0.99149 | – | [C] 2E problem | | Ordering as above |
| 2.18 | Table 2.1 (all rows) | see table | | [C] 2F | C2O table [A] | MTBF = 1e9/FIT |
| 2.19 | Antenna deploy/operate unreliability ratio | 7.6 | – | [C] 2R | 0.02 / 0.0026 | – |
| 2.20 | MTBF/T for OBC | 25.4 | – | [C] 2R | | – |
| 2.21 | Weibull mean/median | 3.45 | – | [C] 2R | | – |
| 2.22 | Lognormal (median 10 y, σ 0.5, illustrative [A]): R(3), R(5), R(10), mean, h(3), h(10) | 0.9920, 0.9172, 0.500, 11.33 y, 0.0148 y⁻¹, 0.160 y⁻¹ | | [C] 2G | scipy.stats.lognorm | R(median) = 0.5 exactly; mean = e^(μ+σ²/2) |
| 2.23 | h(10)/h(3) lognormal | 10.8 | – | [C] 2R | | – |
| 2.24 | EOSAT-1 single-string equivalent constant hazard | 4.23e-4 d⁻¹ = 17 610 FIT | | [C] 2H | −ln(0.629318)/T | – |
| 2.25 | GSFC hazard / single-string hazard at 1 y and 3 y | 4.8 and 2.9 | – | [C] 2H | | – |
| 2.26 | Cold OBC pair R(3 y), benefit 46.5 | 0.99917 | – | [C] ch03 3B | | NUMBERS.md H2 |

### NUMBERS — Chapter 3 (Reliability block diagrams and redundancy)

*From `analysis/NUMBERS_ch03.md`.*

Scripts: `analysis/ch03_rbd_eosat1.py` (sections 3A–3J) and `analysis/ch03_one_wing_power.py` (runs `sim/tools/power_budget.py` externally; output `analysis/data/ch03_power_budget.json`). Run of 2026-12-01; Monte Carlo seed 20261201 (3A), 20261201 + N (3I). Inputs: EOSAT-1 configs, C2O planning rates [A, X2], dormant ratio 0.1 [A, X3], coverage 1 and β 0 baseline [A, X4]. Block assumptions as in NUMBERS.md (EPS split, magnetometer and gyro at default 1000 FIT, star cameras hot, wings 1-of-2, UHF/GPS/propulsion outside).

| # | Quantity | Value | Label | Section | Independent check |
|---|---|---|---|---|---|
| 3.1 | R(3 y), R(1 y) mission success | 0.830295, 0.929808 | [C] | 3A | Monte Carlo 0.8300 ± 0.0006 (4e5, −0.4σ); identical to 00_baseline_check.py H1 |
| 3.2 | Single string R(3 y), R(1 y) | 0.629318, 0.839842 | [C] | 3A | C2O table calibration band 0.8–0.9 first year for a 3U (table header) |
| 3.3 | t = 0 limit | 0.979902 | [C] | 3A | 0.98 × (1 − 0.01²) by hand |
| 3.4 | Sum of block unreliabilities vs 1 − R | 0.1841 vs 0.1697 | [C] | 3A | Rare-event approximation overestimates, as it must |
| 3.5 | Table 3.4 block values | see table | [C] | 3A | Each block by hand from its formula, e.g. patch 0.98 e^(−1e-7×26298) = 0.97743 |
| 3.6 | Gain if block perfect: mag, gyro, payload; patch; battery | 0.0221; 0.0192; 0.0177 | [C] | 3A | R_s/R_i − R_s |
| 3.7 | OBC single; cold d=0.1; d=0; d=1; hot | 0.96132; 0.999167; 0.999242; 0.998504; 0.998504 | [C] | 3B | Quadrature of conditioning integral 0.999167; d=1 equals hot parallel; NUMBERS.md H2 MC 0.99917 ± 0.00001 |
| 3.8 | OBC pair benefit (U ratio) | 46.5 | [C] | 3B | 0.03868/0.000833 |
| 3.9 | U(d=0), U(d=1) | 0.00076, 0.00150 | [C] | 3J | – |
| 3.10 | D1 benchmark series / 3-of-4 | 0.9412 / 0.9977 | [C] | 3C | D1 §15.4.6 values 0.941 / 0.9977 (published benchmark) |
| 3.11 | Wheels Table 3.2 | see table | [C] | 3C | k = n gives series, checked |
| 3.12 | Wheel unreliability series → 3-of-4 at 3 y; factor | 0.1116 → 0.0085; 13.1 | [C] | 3J | – |
| 3.13 | OBC c = 0.95: R, U; U factor; benefit | 0.99728, 0.00272; 3.27; 14.2 | [C] | 3D, 3J | c = 1 recovers 3.7 |
| 3.14 | OBC c = 0.90 / 0.99 | 0.99538 / 0.99879 | [C] | 3J | Between c=0 (0.96132) and c=1 |
| 3.15 | Half-rate single OBC; break-even coverage | 0.98047; 0.506 | [C] | 3D | brentq root; R_pair(c*) = 0.98047 |
| 3.16 | OBC benefit with β = 0.02 / 0.03 (c = 1) | 24.4 / 19.7 | [C] | 3J | Contours of Fig 3.3 |
| 3.17 | Transponder single U | 0.05124 | [C] | 3E | 1 − e^(−2e-6×26298) |
| 3.18 | Transponder pair Table 3.3 | see table | [C] | 3E | β = 0 equals plain cold pair 0.99853 |
| 3.19 | System R(3 y) with β = 0.05 on transponders | 0.8282 | [C] | 3E | Smaller than 0.8303 by U difference ≈ 0.0025 × 0.83 |
| 3.20 | Star hot pair U, β = 0 / 0.05 / 0.10 | 0.00150 / 0.00332 / 0.00515 | [C] | 3E | – |
| 3.21 | Success-run n for p ≥ 0.98 at 90 %; 10 deployments lower bound | 113.97 → 114; 0.794 | [C] | 3F | p^n = 1 − C |
| 3.22 | n for 0.995 at 90 % | 459.4 → 460 | [C] | 3J | – |
| 3.23 | MC histories for 1 % on OBC pair U | 1.20e7 | [C] | 3J | 1/(0.01² U) |
| 3.24 | Sensitivities: mag out; GPS in; EPS single 1500 | 0.8524; 0.8087; 0.8143 | [C] | 3G | NUMBERS.md / EOSAT1_EXTENSIONS X2 (0.814) and PLAN (0.852, 0.809) |
| 3.25 | Magnetometer duplicated (cold) | 0.8521 | [C] | 3G | Below the perfect-magnetometer ceiling 0.8524 |
| 3.26 | Wings 2-of-2: R(3 y), R(1 y) | 0.7972, 0.9051 | [C] | 3G | – |
| 3.27 | Wing one-shot for R(3 y) = 0.80 with 2-of-2; R with 0.995 | 0.9918; 0.8052 | [C] | 3G | brentq |
| 3.28 | Redundant blocks unreliability sum | 0.0129 | [C] | 3J | Sum of six rows of Table 3.4 |
| 3.29 | MC convergence 1e4 / 1e5 / 1e6 | 0.8289 ± 0.0038 / 0.8294 ± 0.0012 / 0.8300 ± 0.0004 | [C] | 3I | Error ∝ 1/√N |
| 3.30 | UHF beacon lifeline R(3 y), R(1 y) | 0.8787, 0.9452 | [C] | 3H | [A] blocks as listed in the script; includes OBC pair |
| 3.31 | Power, worst beta, both wings: generation; nominal / imaging / manoeuvre / continuous / worst loads and ratios | 45.07 W; 22.86/1.971, 26.47/1.702, 25.82/1.745, 46.10/0.978, 46.45/0.970 | [C] | ch03_one_wing_power.py | Matches TOOL_MAP / NUMBER_LOG 45.1 W EOL worst-beta generation |
| 3.32 | Power, worst beta, one wing: generation; loads and ratios; sheds | 27.67 W; 22.90/1.208, 26.47/1.045, 25.82/1.071, 30.55/0.906 (4 sheds), 32.39/0.854 (17 sheds) | [C] | ch03_one_wing_power.py | Planning-pass scaling estimate 27.3 W, +1.4 % (3J) |
| 3.33 | One-wing share of worst-beta generation | 0.614 | [C] | 3G | Lost share 0.386 exceeds the wing's share of deployed cell area (0.120/0.438 = 0.274) because the Sun-tracking wings collect more per m² than the body panels |

Assumptions specific to this chapter: undeployed wing generates nothing and does not shade the −Y body panel `[ASSUMPTION]`; UHF transmitter at the transceiver rate and UHF antenna release at the antenna rate with one-shot 0.98 `[ASSUMPTION]`; β-factor values are sensitivities per X4 `[ASSUMPTION]`.

- Review 2026-12-03: 3G adds the D4-DR-06 consequence, OBC and PDM switchover coverage 0: R(3 y) = 0.7834, R(1 y) = 0.9118 (each pair replaced by its primary alone). Check: 0.830295 × (0.96132/0.999167) × (0.98047/0.999791) = 0.7834 by hand.

### NUMBERS — Chapter 4 (Reliability prediction and its limits)

*From `analysis/NUMBERS_ch04.md`.*

Script: `analysis/ch04_prediction.py` (imports `ch03_rbd_eosat1.py`; sections 4A–4H). Run of 2026-12-01.

| # | Quantity | Value | Label | Section | Independent check |
|---|---|---|---|---|---|
| 4.1 | Predicted R(1 y), R(3 y) | 0.930, 0.830 | [C] | 4A | ch03 3A |
| 4.2 | GSFC Weibull R(1 y); KM | 0.251; 0.34 | [C]/[S] | 4A | ch02 2C |
| 4.3 | Including launch success 0.646: Weibull, KM | 0.162, 0.220 | [C] | 4A | Products by hand |
| 4.4 | KM one-year unreliability / predicted | 9.4 | [C] | 4A | 0.66/0.070 |
| 4.5 | Jacklin 2009–2016: 163/383; Wilson; CP | 0.426; [0.377, 0.476]; [0.376, 0.477] | [C] | 4B | NUMBERS.md H4 (bisection CP) agrees; here CP via beta quantiles |
| 4.6 | Jacklin 2000–2008: 40/139; Wilson; CP | 0.288; [0.219, 0.368]; [0.214, 0.371] | [C] | 4B | 40/140 = 0.286 reproduces the published 28.6 % (count to be checked, CHANGES_ch04) |
| 4.7 | Rise; pooled; z; p; Fisher p | 0.138; 0.389; 2.85; 0.0043; 0.0045 | [C] | 4B | Two methods agree |
| 4.8 | Partial as success: 146/383; Wilson | [0.334, 0.431] | [C] | 4B | 0.382 × 383 = 146.3 |
| 4.9 | Equal apportionment target | 0.9635 | [C] | 4C | 0.80^(1/6) |
| 4.10 | Table 4.2 values | see table | [C] | 4C | Product of ARINC targets 0.8000; product of predictions 0.8303 = ch03 |
| 4.11 | Equal shortfalls EPS, AOCS | 0.0141, 0.0389 | [C] | 4H | – |
| 4.12 | Tier-2 chain: λ sum; MTBF; R(3 y); no prop; R(1 y) | 16.6 per 1e6 h; 60 241 h; 0.646; 0.718; 0.865 | [C] | 4D | Rates copied from design/.../tier2/reliability.py |
| 4.13 | RBD − Tier-2; without propulsion | 0.184; 0.112 | [C] | 4H | – |
| 4.14 | Table 4.1 acceleration factors | see table | [C] | 4E | AF = 1 at 25 °C; hand check 7.73 at 0.5 eV, 60 °C (4H) |
| 4.15 | PDM 750 FIT at 15 °C / 60 °C (0.5 eV) | 382 / 5794 FIT | [C] | 4E | – |
| 4.16 | R(3 y) with avionics at 60 °C, Ea 0.3 / 0.5 / 0.7 eV | 0.7724 / 0.6433 / 0.3567 | [C] | 4E, 4H | Monotonic in Ea |
| 4.17 | Exponential median matched to R(365) = 0.34 | 235 d | [C] | 4H | 365 ln2 / (−ln 0.34) |
| 4.18 | Gamma update: posterior mean; 90 % upper; prior 90 %; MLE | 2221; 3941; 3890; 2852 FIT | [C] | 4F | Mean between prior and MLE; scipy gamma quantiles |
| 4.19 | Posterior mean with prior shape 10 | 2056 FIT | [C] | 4H | – |
| 4.20 | 13 of 13 success lower bound 90 % / 60 % | 0.838 / 0.932 | [C] | 4G | (1 − C)^(1/13) |

Assumptions: planning rate reference temperature 25 °C `[ASSUMPTION]`; activation energies 0.3/0.5/0.7 eV as a sensitivity `[ASSUMPTION]`; gamma prior shape 2 and the 40 unit-year field record are illustrative `[ASSUMPTION]`; Jacklin 2000–2008 count 40 of 139 (see CHANGES_ch04.md).

- Review 2026-12-03: added 4B sensitivity `2009-2016 (Table 3)`: 160/383 = 0.418, Wilson [0.369, 0.468], Clopper–Pearson [0.368, 0.469]; rise test z = 2.70, p = 0.0069 (count from the report's Table 3 summed by period; text §4.5 and Problem 4.1). The `40/140` case is no longer quoted in the text (Table 3 confirms n = 139).

### NUMBERS — Chapter 5 (FMECA)

*From `analysis/NUMBERS_ch05.md`.*

Script: `analysis/ch05_fmeca.py` (run 2026-12-01; Python 3, PyYAML; reads `sim/configs/eosat1/` and `design/configs/reliability_rates.yaml`). Rerun: `python3 analysis/ch05_fmeca.py` (add `--json`). Labels: [C] calculated, [E] estimated, [A] assumed.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Exposure time $T$ | 26 298 | h | config | `eps.yaml: design_life_years` 3.0 × 8766 | same as NUMBERS.md |
| Worksheet rows | 27 | – | [C] | ROWS table in script | count |
| Critical items (ECSS clause 5.3a) | 17 | – | [C] | SN×PN ≥ 6 or catastrophic | hand check of Table 5.5 (each CN = SN×PN) |
| Single-point failures | 6 (EPS-02, EPS-05, TTC-04, AOCS-01, AOCS-04, PLD-01) | – | [C] | architecture | same six units are the six largest H1 contributors (NUMBERS.md H1) |
| Rows at PN 3 (ECSS example scale) | 25 of 27 | – | [C] | Table 5.2 levels | – |
| Critical items, tailored PN scale | 16 (TCS-02 drops) | – | [C] | levels 2e-2/2e-3/2e-4 anchored to X1 budget 0.20 [A] | – |
| Severity 1–2 rows without on-board detection | 4 (EPS-02, EPS-07, TTC-04, AOCS-01) | – | [C] | typed detection refs | – |
| Detection references missing from configs | 0 | – | [C] | fdir/s12/s19/fault_propagation/ttc lookups | every reference resolved against the YAML |
| FDIR rules not cited by any row | 8 of 17 | – | [C] | `fdir.yaml` rules | list printed |
| Example P values: EPS-02 / EPS-04 / EPS-07 / TTC-01 / TTC-04 / AOCS-01 / PLD-01 | 4.20e-3 / 2.10e-3 / 1.97e-3 / 3.11e-2 / 2.00e-2 / 2.60e-2 / 1.31e-2 | – | [C] | unit FIT (X2) × mode fraction [A] × T; one-shot 1 − 0.98 | $P \approx \alpha\lambda T$ agrees to <3 % for all fit rows (small-λT limit) |
| Spearman rank correlation CN vs RPN | 0.90 | – | [C] | RPN mapping S(5,4,3,1), O(1,2,3,5), D(1,3,5) [A] | – |
| RPN top five | EPS-07, EPS-02, TTC-04, AOCS-01, AOCS-02 | – | [C] | as above | – |
| PROP-02 RPN | 5 (rank 19.5 of 27) | – | [C] | sev 1, PN 1, D 1 | – |
| HSIA TTC: P(selected unit fails in 3 y) | 0.0512 | – | [C] | 2000 FIT, T | $1-e^{-\lambda T}$ |
| HSIA TTC: P(spare dead given primary fails) | 0.00260 | – | [C] | d = 0.1 (X3) | closed form and numerical integration (20 000 steps) agree to 5 digits |
| HSIA reboot: reboots to emergency | 5 | – | [C] | `fdir.yaml` > 4; S12 alarm > 3 | – |
| Months to emergency at 1 reboot/month | 5 | month | [A]/[C] | rate assumed | – |
| Ladder SoC: 28.4 / 27.7 / 26.1 / 25.9 V | 45.8 / 38.5 / 21.9 / 19.8 | % | [C] | linear OCV 24.0–33.6 V | reproduces the percentages in `simulation.yaml` comments |
| Ladder gaps (charge, time at 22.9 W) | 7.29 %, 1146 s; 16.67 %, 2620 s; 2.08 %, 328 s | %, s | [C] | 100 Wh; O1 nominal load | dimensional: Wh/W × 3600 = s |
| IR drop at load current | 0.044 (0.88 A) | V | [C] | 22.9 W / 25.9 V; 0.05 Ω | < 0.2 V rung gap |
| Cascade action times | 4, 5, 8 | s | [C] | persist 3 s + delays 1, 2, 5 s | read from YAML |
| Shorted cell (7S): SoC at 27.7 V / 28.4 V | 79.8 / 88.1 | % | [C] | 7/8 of OCV limits (21.0–29.4 V) | – |
| Process FMECA CN (crimp rows) | 18, 18, 12, 6, 2, 4 | – | [C] | scores [A] | critical rule clause 8.4 |
| Problem 5.6 | 0.0157 (PN 3); 0.00263 (PN 3) | – | [C] | 0.4 × 1500 FIT, 3 y / 0.5 y | – |
| Problem 5.3 | 10 | weeks | [C] | 5 reboots × 2 weeks | – |

Assumptions: mode fractions per row (stated in ROWS); TTC-03 P = 0.05 and OBDH-02 P = 0.5 (operational events); PROP-02 P = 1e-6 (design for minimum risk, not quantified); magnetometer boom one-shot 0.98 (C2O antenna value as proxy, EXTENSIONS_ch05.md); severity convention (architecture credited, FDIR not).

### NUMBERS — Chapter 6 (fault tree, command link)

*From `analysis/NUMBERS_ch06.md`.*

Script: `analysis/ch06_fta.py` (run 2026-12-01; numpy, PyYAML; MC seed 20261206, 8 × 10⁶ histories). Rerun: `python3 analysis/ch06_fta.py` (`--json`).

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Top-event window | 48 | h | config | 2 × `cmd_loss_switch_timeout_s` | – |
| Minimal cut sets | 7: {CCF_X}, {XP,XR}, {XP,SW_X}, {OA,OB}, {OA,SW_O}, {PA,PB}, {PA,SW_P} | – | [C] | tree in script; MOCUS + absorption | hand expansion (Section 6.7.2) |
| q(XP) = q(XR) | 0.051237 | – | [C] | 2000 FIT, T | – |
| q(OA) = q(OB) | 0.038679 | – | [C] | 1500 FIT | – |
| q(PA) = q(PB) | 0.019530 | – | [C] | 750 FIT (X2) | – |
| Static rare-event | 4.502710e-3 | – | [C] | hot-spare static q | ≥ MCUB ≥ exact, as required |
| Static MCUB | 4.497212e-3 | – | [C] | | equals exact (disjoint event sets) |
| Static exact (2¹⁰ enumeration) | 4.497212e-3 | – | [C] | | equals RBD to 2e-17 |
| Rare-event excess | 0.122 | % | [C] | | Figure 6.2 curve n = 7 near q ~ 1e-3 |
| Dynamic exact (cold spares d = 0.1) | 2.508503e-3 | – | [C] | $1-\prod(1-Q_{CSP})$ | equals 1 − product of the three H1 RBD blocks; MC 2.476375e-3 ± 1.8e-5 (−1.8σ); further seeds 2.541, 2.490, 2.525e-3 |
| Group Q: transponder / OBC / PDM | 1.466614e-3 / 8.325674e-4 / 2.110279e-4 | – | [C] | | sum ≈ top (rare-event at group level) |
| Static / dynamic | 1.79 | – | [C] | | – |
| Sensitivity (β, c) grid | Table 6.2 (0.00251 … 0.01194) | – | [C] | X4 ranges | β = 0.10, c = 1 equals c = 0.90, β = 0 to 3 digits (both add ≈ λT×ε) |
| Worst/baseline | 4.76 | – | [C] | β 0.10, c 0.90 | – |
| Hidden SPF: OBC c = 0 / PDM c = 0 / both | 0.04029 / 0.02178 / 0.05884 | – | [C] | | MC (both) 0.058854 ± 0.000083; limits: single OBC 0.03868, single PDM 0.01953 |
| Hidden / baseline | 23.5 | – | [C] | | – |
| Coverage in 48 h, c = 0.9 | 0.99 random; 0.90 systematic | – | [C] | two attempts | – |
| Fussell–Vesely (β 0.05, c 0.95, static Q 0.00917) | XP 0.525, CCF 0.286, SW_X 0.266, XR 0.259, OA/OB 0.163, PA/PB 0.042 | – | [C] | static tree | – |
| Rare-event error n = 7: q = 1e-3 / 1e-2 | 0.30 / 3.04 | % | [C] | analytic | – |
| Rare-event error n = 18, q = 0.05 | 49.3 (rare 0.90, exact 0.603) | % | [C] | analytic | – |
| 2-of-3, q = 0.01 | rare 3.00e-4; exact 2.98e-4; error 0.67 % | – | [C] | | binomial |
| Wheels 3-of-4, 3 y: independent / β 0.10 | 0.00852 / 0.01087 (×1.276) | – | [C] | 1500 FIT | – |

Assumptions: X2 rates, X3 dormant ratio, X4 sensitivities; baseline perfect switching; exclusion of patch release based on S8's 39.7 dB uplink margin and the 6 dB stowed penalty in `ttc_basic.py`.

### NUMBERS — Chapter 7 (life testing)

*From `analysis/NUMBERS_ch07.md`.*

Script: `analysis/ch07_life_test.py` (run 2026-12-01; numpy, scipy, PyYAML; seeds 20261207 and 7). Rerun: `python3 analysis/ch07_life_test.py` (`--json`).

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Success run R 0.98, C 0.90 | 113.97 → 114 | trials | [C] | C2O antenna one-shot | approximation 2.303/0.02 = 115 |
| One failure allowed | 194 | trials | [C] | binomial search | – |
| R 0.98 at C 0.60 | 46 | trials | [C] | | – |
| R 0.99 at C 0.90 | 230 | trials | [C] | wing one-shot | – |
| R demonstrated by n = 5/10/20/50 | 0.631 / 0.794 / 0.891 / 0.955 | – | [C] | C 0.90 | $R^n = 0.10$ checked |
| 10 × 1000 h, 0 failures: MTBF lower | 10 914 (60 %); 4343 (90 %) | h | [C] | χ²(C, 2)/(2T) | zero-failure identity −ln(1−C)/T |
| Unit-hours for MTBF 1e6 | 9.16e5 (60 %); 2.30e6 (90 %) | h | [C] | | – |
| λ for R(3 y) = 0.98 | 7.682e-7 | 1/h | [C] | T = 26 298 h | – |
| Zero-failure test, 60 % | 1.193e6 (45.4 units × 3 y; 59 637 h with 20 units = 6.8 y) | unit-h | [C] | | χ² and closed form agree |
| One failure allowed, 60 % | 2.632e6 | unit-h | [C] | χ²(0.6, 4) | – |
| Synthetic fleet | N 120, 106 failures, 14 suspensions | – | [C] | Weibull(0.54, 200.25 d), U(0, 2500 d) censoring [A] | – |
| MLE β, η | 0.566 [0.497, 0.644]; 167.0 d [125.2, 222.8] (90 %) | –, d | [C] | profile likelihood + Fisher CI on logs | covers seeded values |
| Rank regression β, η | 0.584; 159.6 d | –, d | [C] | Johnson + Benard | – |
| Uncensored MLE vs scipy | (0.5730, 165.54) both | –, d | [C] | | scipy.stats.weibull_min.fit(floc=0) |
| CI coverage of β (400 reps) | 0.880 | – | [C] | nominal 0.90 | – |
| From MLE: R(1 y), median | 0.211; 87.4 d | –, d | [C] | | population 0.251, 101.6 d (H3) |
| Hand set (5 F, 3 S) | MLE (1.146, 1444 h); RR (1.114, 1319 h) | – | [C] | Problem 7.5 data | – |
| Complete set (6 F) RR | (1.427, 76.3 h) | – | [C] | Problem 7.2 data | – |
| AF 25→85 °C at 0.4 / 0.7 / 1.0 eV | 13.6 / 96.0 / 678.9 | – | [C] | k = 8.617333e-5 eV/K | – |
| 3 y at 85 °C, 0.7 eV | 274 | h | [C] | | – |
| AF 15→50 °C, 0.7 eV | 21.2 (500 h ≙ 10 593 h ≈ 14.5 months) | – | [C] | tcs.yaml OBC band +10..+20 °C; 50 °C [A] | – |
| First-month survival, no test | 0.699 | – | [C] | GSFC fit | $\exp[-(30/200.25)^{0.54}]$ |
| Constant-rate first month | 0.9940 | – | [C] | from H1 R(1 y) 0.929808 | – |
| Table 7.2 values | see chapter | – | [C] | k = 1, 0.5, 0.25 [A] | k-scaling: hours ∝ 1/k (2358/4716/9431) |
| Hours for 0.90 / 0.95 at k = 1 | 2358 / 12 583 | h | [C] | | – |
| R(1 y) no test → 500 h at k 0.5 | 0.251 → 0.301 | – | [C] | | – |
| 1000 h calendar | 6.0 weeks (24/7); 25 weeks (8 × 5) | – | [C] | | – |

### NUMBERS — Chapter 8 (safety)

*From `analysis/NUMBERS_ch08.md`.*

Script: `analysis/ch08_safety.py` (run 2026-12-01; numpy, PyYAML). Rerun: `python3 analysis/ch08_safety.py` (`--json`).

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Battery energy | 360 | kJ | [C] | 100 Wh | = H6 |
| Battery capacity | 3.47 | Ah | [C] | 100 Wh / 28.8 V | 18650-class cell (~3.5 Ah) |
| Energy per cell; cell voltages | 12.5 Wh; 3.60 V nom, 4.20 V max | – | [C] | 8S1P | Li-ion cell window |
| Short-circuit bound | 672 A; 22 579 W; full energy in 16 s | – | [C] | 33.6 V, 0.05 Ω (model) | upper bound only |
| Ullage BOL | 237.4 | cm³ | [C] | 560 − 400/1.24 | EOL check 9.33 bar = `prop.yaml` |
| p0·V0 | 522.3 | J | [C] | | dimensional check |
| Pneumatic BOL iso / adi (N₂) / adi (He) | 1608 / 764 / 555 | J | [C] | γ 1.4 (X7), 5/3 | adi < iso for γ > 1 |
| Pneumatic EOL iso / adi | 1160 / 613 | J | [C] | isothermal blowdown to 9.33 bar | both → 0 at 1 atm (limit computed 0.0) |
| Battery / tank isothermal | 224 | – | [C] | | – |
| 2 L at 10 bar: iso / adi He | 4579 / 1799 (pV 2000 J; 2.85 × EOSAT-1 iso) | J | [C] | Problem 8.3 | – |
| Inadvertent operation, q = 1e-3 [A] | 1e-3 / 1e-6 / 1e-9 (1, 2, 3 inhibits) | – | [C] | independent | – |
| With β = 0.05 [A] | 2: 5.09e-5; 3: 5.00e-5 | – | [C] | β-factor | common term βq = 5e-5 dominates |
| Independent hardware inhibits in dispenser | S-band TX 3 (4 listed); UHF beacon 3; deployables 3 (4 listed); propulsion 3 (6 listed). Rerun 2026-12-15 on the series chain of three separation switches, one in the return (before: beacon 2 with two switches) | – | [C] | eps.yaml, ttc.yaml, prop.yaml, X8 | CDS 2.3.7/2.3.8/2.1.4 require 3 |
| Battery nameplate energy against the 100 Wh figure (added 2026-12-15) | 100.8 Wh nameplate (S3: 3.5 Ah × 3.6 V × 8); 100.0 Wh configured; excess 0.8 Wh | Wh | [K] | S3 Chapter 6; `eps.yaml` `capacity_wh` | 3.5 × 3.6 × 8 = 100.8 by hand. The 6U specification clause (3.1.5) is to be read and confirmed with the launch provider |
| Separation timer vs CDS 2.4.5 | 30 vs 45 (shortfall 15) | min | [C] | `simulation.yaml` 1800 s | series-baseline finding (V1/V2) |

### D4 — Number log, Chapter 9 (EEE parts)

*From `analysis/NUMBERS_ch09.md`.*

Script: `analysis/ch09_parts.py` (run 2026-12-01, Python 3, numpy, PyYAML). Rerun with `python3 analysis/ch09_parts.py [--json]`.
Labels: [C] calculated, [E] estimated, [A] assumed.

#### Inputs

| Input | Value | Source | Label |
|---|---|---|---|
| Design life | 3.0 y | `eps.yaml: array_losses.design_life_years` | config |
| Level durations | L1 ≥ 5 y; L2 1–5 y; L3 < 1–2 y | EEE-INST-002 §6 | published |
| Risk classes | A > 5 y; B 2–5 y; C < 2 y; D < 1 y | DUGAN-NEPP slide 2 | published |
| PEM burn-in minimum hours (L2/L3) | 160 h @ 125 °C, 300 @ 105, 590 @ 85, 1040 @ 70 | EEE-INST-002 §M4 Table 2 step 7 | published |
| PEM burn-in minimum hours (L1) | 240, 445, 885, 1560 h | same | published |
| PDA limit | 10 % (L2, L3), 5 % (L1) | same, step 11 | published |
| PDM DCL | `analysis/data/ch09_pdm_dcl.yaml` (ratings from TI product pages read 2026-12-01) | SOURCES_ch09.md | published / design |
| PDM unit band | −20 to +60 °C | `tcs.yaml: event_thresholds.temperature_alarm.obc` | [A] A9-1: PDM shares the OBC band |
| PDM path rate | 750 FIT | EXTENSION X2 | [A] |
| Line powers | 6.0, 1.5, 11.0, 5.5, 15.0, 8.0, 4.0, 12.0, 14.0 W | `eps.yaml`; `simulation.yaml: eps.line_power_w` | config |

#### Results

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| Level / risk class for 3.0 y | Level 2 / class B | — | [C] | Read from Fig 9.1 bands |
| Level / class for 0.75 y (P9.1) | Level 3 / class C, D | — | [C] | as above |
| DCL lines / parts | 9 / 90 | — | [C] | Hand sum 1+1+7+9+20+40+9+2+1 = 90 |
| Lines compliant / below policy / open | 4 / 4 / 1 | — | [C] | Table 9.2 row by row |
| Parts below policy | 18 (fraction 0.2) | — | [C] | 1+1+7+9 = 18; 18/90 = 0.2 |
| Plastic Level 3 parts per board | 9 | — | [C] | U1 + Q1 + 7 × TPS2663 |
| Burn-in Ea, pairs | 0.395–0.408 | eV | [C] | Second method: least-squares fit 0.40 eV |
| Burn-in Ea, fit L2/L3 and L1 | 0.40 / 0.401 | eV | [C] | Fit reproduces the table ratio 6.5 (125/70 °C) as 6.479 |
| L1/L2 hours ratio | 1.483–1.5 | — | [C] | Table direct |
| Ea, 105–70 °C pair (P9.6) | 0.397 | eV | [C] | Within the pair range |
| AF 125 °C vs 60 °C (Ea 0.40) | 9.72 | — | [C] | Dimensionless; exp(0.40/kB (1/333.15 − 1/398.15)) |
| 160 h @ 125 °C equivalent at 60 °C | 1556 | h | [C] | 160 × 9.72 |
| Static + dynamic burn-in @ 125 °C | 320 h = 13.3 d | h, d | [C] | 2 × 160 h |
| Static + dynamic @ 85 °C (P9.2) | 1180 h = 49.2 d | h, d | [C] | 2 × 590 h |
| Max rejects, L2 lots of 20 / 30 / 45 | 2 / 3 / 4 | parts | [C] | floor(0.10 N) |
| PDM path R(3 y) | 0.98047 | — | [C] | exp(−750e-9 × 26 298) |
| PDM pair R, independent (hot) | 0.999619 | — | [C] | 1 − (1 − 0.98047)² |
| PDM pair R, β = 0.05 / 0.10 | 0.99867 / 0.997721 | — | [C] | Limit β → 0 returns the independent value |
| Unreliability ratio, β = 0.05 / 0.10 | 3.49 / 5.98 | — | [C] | (1 − R_β)/(1 − R_ind) |
| PDM total line power | 77.0 | W | [C] | Sum of the nine configured powers |
| PDM input current all lines on | 2.67 @ 28.8 V; 3.21 @ 24.0 V | A | [C] | 77.0/28.8; 77.0/24.0 |
| Largest single line current | 0.625 | A | [C] | 15.0 W / 24.0 V |
| ECSS power function at PDM input | yes (> 15 V and > 2 A) | — | [C] | 28.8 V, 2.67 A |

### D4 — Number log, Chapter 10 (derating and WCA)

*From `analysis/NUMBERS_ch10.md`.*

Scripts: `analysis/ch10_derating.py`, `analysis/ch10_wca.py` (run 2026-12-01). Labels as NUMBERS.md.

#### Inputs

| Input | Value | Source | Label |
|---|---|---|---|
| Battery OCV range, nominal | 24.0–33.6 V, 28.8 V | `eps.yaml: battery` | config |
| OV flag; protection ladder | 34.0 V; 28.4 / 27.7 / 26.1 / 25.9 V | `simulation.yaml: eps.bus_protection` | config |
| Shed levels | payload 28.4, cooler 27.8, ttc_tx 27.2, wheels 26.5, prop 26.1 V | `simulation.yaml: eps.load_shed.levels_v` | config |
| OC trips | obc 2.0, ttc_rx 0.3, ttc_tx 1.0, payload 2.5, cooler 1.0, htr_bat 0.5, htr_obc 0.3, wheels 0.8, prop 0.8 A | `simulation.yaml: eps.overcurrent.thresholds_a` | config |
| OBC bands | warn −10/+50, alarm −20/+60 °C; FDIR safe > 65 °C | `tcs.yaml`, `fdir.yaml` | config |
| Battery heater | 8.0 W | `tcs.yaml: heaters[0]` | config |
| Derating factors | listed in script docstring | EEE-INST-002 Table 4; ECSS-Q-ST-30-11C-R2 Tables 6-1, 6-2, 6-19, 6-30, 6-36 | published |
| Monitor CM ratings | 36 / 85 / 65 V | TI-INA226-Q1, TI-INA228-Q1, TI-INA901-SP | published |
| GR712RC power | 1.5 W @ 80 MHz | GR712RC-PAGE | published |
| MOSFET | 100 V, RDS(on) ≤ 15.1 mΩ | TI-CSD19534Q5A | published |
| θ junction-to-unit | 20 K/W | — | [A] A10-1 |
| GR712RC Tjmax | 150 °C | — | [A] A10-2 |
| Heaters resistive at 28.8 V; loads constant power | — | — | [A] A10-3 |
| Divider | R1 340 kΩ, R2 25.5 kΩ, 12-bit ADC, 2.500 V ref | — | [A] A10-4 (design choice) |
| Tolerance budget | resistors ±0.10 % + 25 ppm/K + 0.10 % EOL; ref ±0.20 % + 10 ppm/K + 0.05 %; ADC ±2.5 LSB | — | [A] A10-5 |

#### Results

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| Derating input voltage | 34.0 | V | [C] | max(33.6, 34.0) |
| Ceramic min rating / selected / stress | 56.7 / 63 / 0.54 | V, V, — | [C] | Reverse: 63 × 0.60 = 37.8 V > 34.0 V (H5) |
| ECSS ceramic ratio and min rating @ 95 °C, 105 °C | 0.52 → 65.4 V (100 V part); 0.44 → 77.3 V | — | [C] | Linear interpolation 60 %→40 % over 85–110 °C |
| Tantalum @ 60 °C: ratio, min rating | 0.50, 68.0 V | — | [C] | 34.0/0.50 |
| Monitor CM stress INA226-Q1 / INA228-Q1 / INA901-SP | 0.944 / 0.400 / 0.523 | — | [C] | Allowed 28.8 / 68.0 / 52.0 V (0.8 × rating) |
| OCV slope | 0.096 | V/% SoC | [C] | (33.6 − 24.0)/100 |
| Tj at 50 / 60 / 65 °C unit | 80 / 90 / 95 | °C | [C] | Tu + 1.5 × 20 |
| Tj limit (ECSS and EEE, Tjmax 150) | 110 | °C | [C] | min(110, 150 − 40) |
| Max θ for Tj ≤ 110 at 60 °C | 33.3 | K/W | [C] | (110 − 60)/1.5 |
| If Tjmax = 125: limit, margin, max θ (P10.7) | 85 °C, −5 K, 16.7 K/W | — | [C] | min(110, 85) |
| Heater R; I @ 28.8 / 34.0 V; P @ 34.0 V | 103.68 Ω; 0.278 / 0.328 A; 11.15 W | — | [C] | (34.0/28.8)² × 8.0 = 11.15 W |
| Heater trip / worst current | 1.52 | — | [C] | 0.5/0.328 |
| Heater trip voltage (P10.8) | 51.8 | V | [C] | 0.5 × 103.68 |
| MOSFET VDS stress; loss (heater) | 0.34; 1.62 mW | — | [C] | 0.328² × 0.0151 |
| Cooler line: I, loss, stress (P10.2) | 0.540 A, 4.4 mW, 0.34 | — | [C] | 15.0/27.8 |
| Line currents vs trips | Table 10.2; min margin 1.27 (prop, 82 W iodine line; 1.49 was the former 14 W line) | — | [C] | Constant-power I = P/V checked at 24 V gives larger currents, all still below trips |
| Unit input range against the bus, `prop` (thruster 12–28 V) and `ttc_tx` (transceiver 11–28 V); added 2026-12-15 | stress ratio on the stated maximum 1.214 at the 34.0 V flag, 1.200 at 33.6 V, 1.029 at 28.8 V; bus ≤ 28.0 V only below 41.7 % SoC; lines closed above 26.1 V (21.9 %) and 27.2 V (33.3 %) | — | [C] | 34.0/28 = 1.214 by hand; (28.0 − 24.0)/0.096 = 41.7 %. Ranges: NPT30-I2 product sheet 2021 and the `eps.yaml` comment, both to be confirmed against the documents in force |
| Divider k; full scale; LSB | 0.069767; 35.83 V; 8.75 mV | — | [C] | 25.5/365.5 |
| Resistor / reference worst tolerance | 0.3125 % / 0.295 % | — | [C] | Hand sums |
| WCA @ 26.1 V: EVA | −0.250 / +0.252 | V | [C] | Hand estimate 0.251 V |
| WCA @ 26.1 V: RSS 3σ | 0.232 | V | [C] | Lies between MC 99.73 % (0.204) and EVA (asserted) |
| WCA @ 26.1 V: MC σ, 99.73 %, extremes | 0.077; −0.202/+0.204; −0.243/+0.238 | V | [C] | Extremes inside EVA (asserted); 200 000 samples, seed 20261201 |
| WCA @ 28.8 V / 34.0 V EVA half-width | 0.275 / 0.321 | V | [C] | Scales with V |
| EVA half-width in SoC | 2.6 % (RSS 2.4 %) | % SoC | [C] | 0.252/0.096 |
| Uncommon error between two readings | 0.044 | V | [C] | 2 × 2.5 LSB × 8.75 mV |
| P10.3 variant (1 %, 100 ppm/K, 0.5 %): tolerance; EVA | 1.95 %; ±1.065 V (11.1 % SoC) | — | [C] | Same corner method |

### D4 — Number log, Chapter 11 (radiation hardness assurance)

*From `analysis/NUMBERS_ch11.md`.*

Script: `analysis/ch11_rha.py` (run 2026-12-01), which imports the SpaceCDF screening model `design/packages/spacecdf-common/src/spacecdf_common/physics/radiation.py` (MIT). Labels as NUMBERS.md.

#### Inputs

| Input | Value | Source | Label |
|---|---|---|---|
| Orbit | 513 km, 97.39° | `orbit.yaml` / mission | config |
| Design life | 3.0 y | `eps.yaml` | config |
| Shielding | 2.5 mm Al-eq (sensitivity 1, 2.5, 4 mm) | series baseline register (supersedes X9 = 2 mm) | baseline |
| Polar 500 km × 89°, 5 mm | 333 rad(Si)/y | ALENA2022 Table 3 | published |
| 800 km × 98°, 2.54 mm | 5.57 krad(Si)/y (95 %, solar max) | STEINER2025 | published (upper bound) |
| Part TIDS | GR712RC 300; INA901-SP 50; COTS 20 krad(Si) | GR712RC-PAGE; TI-INA901-SP; D3 proposed X-4 | published / proposed |
| MRDM; RVT threshold; proton RDM | 1.2; 2; 10 | ECSS-Q-ST-60-15C-R1 cl. 5.1r, 5.1y, 5.3cc | published |
| Panel masses and areas | px 0.42 kg / 0.0827 m² etc. | `tcs.yaml: network` | config |
| Payload line | 5.5 W; trip 2.5 A | `eps.yaml`; `simulation.yaml` | config |
| SEL case | 3.3 V rail, η 0.85, +0.3 A | — | [A] A11-1 |
| Simulator SEU | 1.5e-4 s⁻¹ over 256 MB | `obdh_basic.py`; `manual/04_obdh.md` | config (training acceleration) |
| EDAC model | SEC-DED, 32 + 7 bits | — | [A] A11-2 (conservative vs RS EDAC) |
| SEFI mean intervals | 30, 100, 365 d | — | [A] A11-3 |
| Watchdog; reboot rule | 30 s; reboot_count > 4 → emergency | `obdh.yaml`; `fdir.yaml` | config |

#### Results

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| SpaceCDF dose 1 / 2.5 / 4 / 5 mm | 4.52 / 1.81 / 1.13 / 0.90 krad/y; 13.6 / 5.4 / 3.4 / 2.7 krad (3 y) | krad(Si) | [E] | 1/t law: 4.52/2.5 = 1.81 |
| Upper bound at 2.5 mm, 3 y | 16.71 | krad(Si) | [E] | 5.57 × 3.0; above model as expected for 800 km |
| ALENA point scaled | 1.0 krad (5 mm, 3 y) | krad(Si) | [E] | 0.333 × 3 |
| Model / ALENA at 5 mm | 2.7 | — | [C] | Model conservative where data exist |
| RDM upper bound: GR712RC / INA901-SP / COTS 20 krad | 17.953 / 2.992 / 1.197 | — | [C] | 20/16.71 = 1.197; dose 16.4 % below tolerance |
| RDM screening: same parts | 55.56 / 9.26 / 3.70 | — | [C] | 20/5.4 |
| TIDS needed for RDM 2 / 1.2 at upper bound | 33.4 / 20.1 | krad(Si) | [C] | 2 × 16.71; 1.2 × 16.71 |
| Max 3-y dose for X-4 to give RDM 2 | 10.0 (3.33 krad/y) | krad(Si) | [C] | 20/2 |
| D3's computed 3-y doses (read from D3 result files; added 2026-12-15) | 6.82 solid sphere 2.5 mm; 2.91 sector at OBC; 10.61 solid sphere at the 1.88 mm minimum | krad(Si) | [K] D3 | D3 Table 6.5 prints 6.82, 2.91, 10.6 |
| RDM on D3's doses: GR712RC / INA901-SP / COTS 20 krad | 43.98 / 7.33 / 2.93 (2.5 mm); 103.21 / 17.20 / 6.88 (sector); 28.27 / 4.71 / 1.88 (minimum) | — | [C] | 20/6.82 = 2.93; 20/10.61 = 1.88; D3 prints 6.9 for the sector case |
| D4-DR-09 condition (3-y dose ≤ 10 krad(Si)) | met at 2.5 mm (6.82); not met at the 1.88 mm minimum (10.61) | — | [C] | — |
| Panel Al-equivalent px / py / pz / mz | 1.88 / 1.92 / 1.97 / 2.46 | mm | [C] | 0.508 g/cm² ÷ 2.70 g/cm³; baseline 0.675 g/cm² |
| SEL: ΔI bus; rail power | 0.040 A; 0.99 W | — | [C] | 3.3 × 0.3 / (0.85 × 28.8) |
| Payload I nominal; headroom; fraction | 0.191 A; 2.309 A; 0.018 | — | [C] | 5.5/28.8 |
| Local limiter trip | 0.30 A | A | [C] | 1.5 × 0.20 A |
| Upsets/day; per bit per day | 12.96; 6.03e-9 | — | [C] | 1.5e-4 × 86 400 |
| Uncorrectable words/y, scrub 1 h / 1 d / 30 d | 2.8e-5 / 6.8e-4 / 0.02 | y⁻¹ | [C] | n = 32 reproduces D3 H5 4.6e-4 (daily); ratio (39/32)² = 1.49 |
| Daily scrub at ×0.01 / ×0.1 / ×10 / ×100 rate | 6.8e-8 / 6.8e-6 / 6.8e-2 / 6.8 | y⁻¹ | [C] | λ² scaling |
| Scrub period for 1e-3/y at sim rate; ×10; ×100 | 1.47 d; 0.0147 d (21.2 min); 0.212 min | — | [C] | Interval scales as 1/λ² |
| P(emergency within 3 y), SEFI every 30 / 100 / 365 d | 1.000 / 0.984 / 0.185 | — | [C] | Expected count 11.0 at 100 d; Poisson mean 3.0 gives 0.185 |
| Days to 5th reboot (mean) | 150 / 500 / 1825 | d | [C] | 5 × interval |
| Outage per SEFI (min) | 40 | s | [C] | 30 s watchdog + 10 s auto-boot delay |
| P11.1 RDMs at 1 / 2.5 / 4 mm | GR712RC 22.06 / 55.56 / 88.24; INA901-SP 3.68 / 9.26 / 14.71; COTS 1.47 / 3.70 / 5.88 | — | [C] | TIDS/D |
| Spot shield mass (1.5 mm, 5 cm cube) | 60.8 | g | [C] | 6 × 25 cm² × 0.15 cm × 2.70 g/cm³ |
| Dose ratio 4 / 2.5 mm (model) | 0.63 | — | [C] | 3.4/5.4 |
| Energy in latched part, 10 ms | 9.9 | mJ | [C] | 0.99 W × 10 ms |

### D4 — Number log, Chapter 12 (materials and processes)

*From `analysis/NUMBERS_ch12.md`.*

Script: `analysis/ch12_materials.py` (run 2026-12-01). Data: `analysis/data/ch12_eosat1_dml.yaml` (GSFC Outgassing Database records, queried 2026-12-01 through the public search page's data service). Labels as NUMBERS.md.

#### Inputs

| Input | Value | Source | Label |
|---|---|---|---|
| CDS limits | TML ≤ 1.0 %, CVCM ≤ 0.1 % | CDS-R14.1 §2.1.7.1–2 | published |
| ECSS limits | RML < 1.0 %, CVCM < 0.10 %; RML = TML − WVR | ECSS-Q-ST-70-02C cl. 5.5.3.1, 3.2.6 | published |
| Screening test | 24 h at 125 °C, collector 25 °C | ECSS-Q-ST-70-02C | published |
| Material TML/CVCM/WVR | Table 12.1, with record IDs | GSFC-OUTGASSING-DB | published |
| Material masses | Table 12.1 | — | [A] A12-1 |
| FPA envelope | setpoint −20..0 °C, default −15 °C; uncooled max 12.5 °C; alarm −25.5/+17.5 °C | `tcs.yaml` | config |
| Decontamination target | +50 °C (typical) | `manual/09_command_reference.md`; `tcs_basic.py` default | config |
| Galvanic codes | subset | ECSS-Q-ST-70C-R2 Table 5-1 | published |

#### Results

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| Pass both / ECSS only / CDS only / neither | 9 / 2 (M11, M14) / 0 / 4 (M07, M08, M10, M15) | — | [C] | Row-by-row hand check of Table 12.1 |
| RML values (examples) | M07 1.32, M08 4.09, M11 0.85, M14 0.83 | % | [C] | TML − WVR |
| Rejected on CVCM | M10, M15 | — | [C] | CVCM ≥ 0.10 % |
| Condensable inventory (retained 13) | 30.9 | mg | [C] | Hand sum in §12.6.1 |
| Top three | M01 15.0, M02 5.0, M09 4.0 | mg | [C] | mass × CVCM |
| FR-4 share | 0.485 | — | [C] | 15.0/30.9 |
| Near-FPA condensable | 2.4 | mg | [C] | M03 + M04 + M05 + M07 + M11 = 1.6 + 0 + 0.2 + 0.6 + 0 |
| Bound for CVCM = 0.00 entries | 2.45 | mg | [C] | 0.005 % × (15 + 12 + 10 + 12) g |
| FPA below collector | 40 | K | [C] | 25 − (−15) |
| Decontamination above FPA red-high | 32.5 | K | [C] | 50 − 17.5 |
| P12.6: inventory with 20 g coating; FR-4 share | 35.9 mg; 0.418 | — | [C] | 30.9 + 5.0 |

### D4 Chapter 13 — number log

*From `analysis/NUMBERS_ch13.md`.*

Script: `analysis/ch13_harness.py` (run 2026-12-01, Python 3, PyYAML). Figures: `figures/scripts/fig_d4_13_1_joints.py`, `fig_d4_13_2_crimp.py`, `fig_d4_13_3_trip_coordination.py` (import the script's values).

Labels: [C] calculated, [P] published value, [A] assumption.

#### Inputs

| Input | Value | Source | Label |
|---|---|---|---|
| Bus range | 24.0 / 28.8 / 33.6 V | `eps.yaml: battery` | config |
| Line powers | obc 6.0, ttc_rx 1.5, ttc_tx 11.0 (HIGH), payload 5.5, fpa_cooler 15.0, htr_bat 8.0, htr_obc 4.0, aocs_wheels 12.0, prop 14.0 W | `eps.yaml`, `simulation.yaml: eps.line_power_w` | config |
| Overcurrent trips | obc 2.0, ttc_rx 0.3, ttc_tx 1.0, payload 2.5, fpa_cooler 1.0, htr_bat 0.5, htr_obc 0.3, aocs_wheels 0.8, prop 0.8 A | `simulation.yaml: eps.overcurrent.thresholds_a` | config |
| Single-wire vacuum current, 200 °C wire | 26 AWG 3.4, 24 AWG 4.7, 22 AWG 6.5 A | MSFC-STD-3012A App. A | [P] |
| Bundle factor | (29 − N)/28 for N < 15; 0.5 for N ≥ 15 | MSFC-STD-3012A App. A note 1 | [P] |
| Wire temperature-rating factors (vacuum) | 150 °C 0.65; 135 °C 0.45 | MSFC-STD-3012A App. A note 3 | [P] |
| Crimp minimum strength | 28 AWG 35, 26 AWG 45, 24 AWG 60, 22 AWG 65, 20 AWG 110, 18 AWG 170, 16 AWG 250 N | ECSS-Q-ST-70-26C Rev.1 Table B-1 (typical, informative) | [P] |
| Crimp requirement | 75 % of intrinsic wire strength | ECSS-Q-ST-70-26C Rev.1 cl. 5.4.3.2 | [P] |
| Load model | `[ASSUMPTION: electronic loads (incl. prop line) constant power at their load-shed level, 24.0 V if never shed; heaters resistive, rated at 28.8 V, worst case at the 34.0 V OV flag; trip ratio at the 28 V reference of the config comment]` — same convention as `ch10_derating.py` | this chapter / Ch 10 | [A] |
| Load-shed levels | payload 28.4, fpa_cooler 27.8, ttc_tx 27.2, aocs_wheels 26.5, prop 26.1 V; OV flag 34.0 V | `simulation.yaml: eps.load_shed.levels_v; bus_protection.ov_v` | config |
| Harness layout | `[ASSUMPTION: one helical bundle, 9 supply/return pairs, N = 18, 24 AWG, 0.5 m one-way run]` | this chapter | [A] |
| Copper resistivity | 1.724e-8 Ω·m (standard annealed copper) | physical constant | [P] |

#### Results

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| Worst-case and 28 V line currents | Table 13.4 | A | [C] | Identical to `ch10_derating.py` line table (independent implementation) |
| Worst line current | 0.540 (fpa_cooler at 27.8 V) | A | [C] | 15/27.8 by hand |
| Trip / current at 28 V | 1.37 (prop) to 12.73 (payload); trip / worst 1.27 (prop) to 12.91 (payload) (values of Tables 10.2 and 13.x since the iodine baseline; 1.60 and 1.49 were the former module's) | — | [C] | 2.5/(5.5/28) = 12.73 by hand |
| 24 AWG derated, N = 18, 200 °C | 2.35 | A | [C] | 4.7 × 0.5 |
| 24 AWG derated, N = 18, 150 °C | 1.53 (1.5275) | A | [C] | 4.7 × 0.65 × 0.5 |
| 22 AWG derated, N = 18, 200 / 150 °C | 3.25 / 2.11 | A | [C] | 6.5 × 0.5; × 0.65 |
| 26 AWG derated, N = 18, 200 / 150 °C | 1.70 / 1.11 | A | [C] | 3.4 × 0.5; × 0.65 |
| Worst load / 150 °C rating | 0.35 | — | [C] | 0.540/1.5275 |
| Trips above wire rating | payload (200 °C); obc and payload (150 °C) | — | [C] | 2.5 > 2.35; 2.0 > 1.53 |
| 24 AWG resistance | 78.4 | mΩ/m | [C] | dimensional: ρ/A |
| Cooler loop drop (2 × 0.5 m) | 42 mV; 0.15 % of 27.8 V | mV | [C] | 0.540 × 0.0784 × 1.0 |
| All nine lines on, no shed, at 24.0 V | 3.21 | A | [C] | 77.0 W / 24.0 V |
| 24 AWG intrinsic strength / UTS | ≥ 80 N / ≥ 364 MPa | N, MPa | [C] | in range of high-strength Cu alloys (sanity) |
| 26 AWG intrinsic strength / UTS | 60 N / 400 MPa | N, MPa | [C] | 45/0.75; /0.15 |
| Success run, n = 3, C = 0.90 | R ≥ 0.464 | — | [C] | 0.1^(1/3) |
| Passes for R = 0.99, C = 0.90 | 230 | — | [C] | ln0.1/ln0.99 = 229.1 → 230 |
| P(≥1 defect in 40), q = 1e-3 / 1e-2 | 0.0392 / 0.331 | — | [C] | ≈ nq = 0.04 for small q (limiting case) |
| Bundle factor N = 10; 24 AWG 200 °C | 0.679; 3.19 A | — , A | [C] | 19/28 |
| Battery heater at 34.0 V | 11.15 | W | [C] | 8 × (34.0/28.8)²; equals Ch 10 `htr_P_max_W` |
| DWV rating ≥ 2 × highest application voltage | 68 | V | [C] | 2 × 34.0 V (OV flag) |

### D4 Chapter 14 — number log

*From `analysis/NUMBERS_ch14.md`.*

Script: `analysis/ch14_sw_audit.py` (run 2026-12-01). Figures: `fig_d4_14_1_sw_category.py` (logic diagram, no numbers), `fig_d4_14_2_upload_chain.py` (diagram), `fig_d4_14_3_s19_history.py` (imports the script).

| Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|
| FDIR rules | 17 (levels 1: 8, 2: 7, 3: 2) | — | [C] count | `subsystems/fdir.yaml` | `grep -c "parameter:"` = 17 |
| Rules with min_phase / persist_s / on_clear | 2 / 1 / 1 | — | [C] | same | read by eye in the file (wheels_enabled, att_error; att_error; battery > 42 °C) |
| Field/threshold discrepancies | none | — | [C] | same | engine start-up check and `test_sim_consistency.py` assert the same |
| threshold_ref resolution | eps_safe_v 27.7 = 27.7; aocs_safe_v 26.1 = 26.1 | V | [C] | `simulation.yaml: eps.bus_protection` | second implementation (engine) agrees |
| Minimum decision-coverage cases, table logic | 41 | cases | [C] | 2×17 + 2×1 + 2×2 + 1 | hand count |
| Same, every level-2 rule persistent | 53 | cases | [C] | 2×17 + 2×7 + 2×2 + 1 | hand count |
| S12 monitors | 41 | — | [C] | `monitoring/s12_definitions.yaml` | — |
| S19 rules / enabled / event / param | 30 / 29 / 10 / 20 | — | [C] | `monitoring/s19_rules.yaml` | 10 + 20 = 30 |
| S19 actions corrected (rules still in table) | 14 of 30 = 0.47 | — | [C] | header comments: 8 (2026-10-30) + 1 (2026-11-03) + 5 (2026-11-28) | content test `KNOWN_MISROUTED` now empty, consistent |
| Including 1004/1005 (corrected, deleted) | 16 of 32 = 0.50 | — | [C] | same | — |
| Namespace defect 70 | 17 of 26 = 0.65 | — | [P] from file header | `s19_rules.yaml` header | — |
| Open trigger drift | 1001, 2004 | — | config | `KNOWN_TRIGGER_DRIFT` | matches file header |
| OBCP steps | 1: 6, 2: 5, 3: 5, 4: 8 | — | [C] | `obcp/*.yaml` | — |
| CRC-16 undetected random error | 2^-16 = 1.53e-5 (1 in 65 536) | — | [C] | ideal 16-bit check | definition |
| P(≥1 of 100 corrupted loads escapes) | 0.00152 | — | [C] | 1 − (1 − 2^-16)^100 | ≈ 100 × 2^-16 = 0.00153 (rare-event limit) |

### D4 Chapter 15 — number log

*From `analysis/NUMBERS_ch15.md`.*

Script: `analysis/ch15_ncr_cil.py` (run 2026-12-01; imports `analysis/ch05_fmeca.py` silently so the CIL follows the Chapter 5 worksheet). Figures: `fig_d4_15_1_ncr_lifecycle.py` (diagram), `fig_d4_15_2_cil_burndown.py` (imports the script).

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Critical items from the Ch 5 FMECA | 17 (6 SPF, 3 catastrophic) | — | [C] by Ch 5 | `ch05_fmeca.py` | Ch 5 report line "17 critical items; 6 SPF" |
| Added CIL candidates | 3 (HAR-01, LL-01, LL-02) | — | [A] this chapter | Ch 13 finding; ECSS-Q-ST-10-04C Annex C.2 | — |
| CIL size | 20 | — | [C] | 17 + 3 | — |
| Open at PDR / CDR / QR / AR | 20 / 18 / 7 / 0 | — | [C] on `[ASSUMPTION: close-out plan of Table 15.3]` | route per item | closures 2 + 11 + 7 = 20 |
| Same with second magnetometer at CDR | 20 / 17 / 6 / 0 | — | [C] | AOCS-01 moved to CDR | — |
| Battery cycles, 3.0 y | 16 699 | cycles | [C] | 15.24 rev/day (O1 NUMBER_LOG) × 365.25 × 3.0 | 1095.75 d × 1440 / 94.49 min = 16 699 |
| Battery cycles, 5 y | 27 832 | cycles | [C] | same × 5 | proportional |
| Depth of discharge, nominal, EOL, max eclipse | 14.7 | % | [C] | 100 − 85.3 % min SoC (O1 NUMBER_LOG) | `[ASSUMPTION: battery returns to ~100 % each orbit]` |
| Wheel operating hours, 3.0 y | 26 298 | h | [C] | 3 × 8766 | NUMBERS.md T |
| LLIS use, OIG survey | 16/28 = 0.57, Wilson 95 % [0.39, 0.73] | — | [C] from [P] counts | NASA-OIG-IG-12-012 | normal approx. 0.57 ± 0.18 |
| LLIS contribution | 12/28 = 0.43, [0.27, 0.61] | — | [C] | same | normal approx. 0.43 ± 0.18 |
| Major NCR customer notification | 5 working days | — | [P] | ECSS-Q-ST-10-09C Rev.1 cl. 5.2.2.5 | — |
| Battery heater band | ON +5 / OFF +10 °C, 8.0 W | — | config | `tcs.yaml` | manual 03_tcs.md |
| Old ON point vs coldest reachable | +1 °C vs +10 °C (9 K below) | °C | config comment | `tcs.yaml` | — |
| FDIR cold rule below ON point | 4.0 | K | [C] | 5.0 − 1.0 | `fdir.yaml` comment says "4 K under the ON point" |

### D4 Chapter 16 — number log

*From `analysis/NUMBERS_ch16.md`.*

Script: `analysis/ch16_redundancy_vs_test.py` (run 2026-12-01; imports the test-hours model of `analysis/ch07_life_test.py`). Figures: `fig_d4_16_1_census.py`, `fig_d4_16_2_redundancy_vs_test.py` (import the script).

Assumption A16-1: `[ASSUMPTION: the GSFC Weibull (beta 0.54, eta 200.25 d) describes the field survival of a CubeSat of EOSAT-1's class with the baseline architecture; architecture changes scale it by the ratio of RBD reliabilities at the same time (independent mechanisms)]`.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Swartwout: first 13 failed | 9/13 = 0.692 [0.424, 0.873] | — | [C] Wilson on [P] counts | SWARTWOUT-2013 | — |
| Swartwout: first 36 survived and operated | 8/36 = 0.222 [0.117, 0.381] | — | [C] | same | — |
| Swartwout: failures university-led | 27/34 = 0.794 [0.632, 0.897] | — | [C] | same | — |
| Kaminskiy launch success | 62/96 = 0.646 [0.546, 0.734] | — | [C] | KAMINSKIY-GSFC-2015 | — |
| Jacklin 2000–2008 | 40/139 = 0.288 [0.219, 0.368] (published 28.6 %) | — | [C] count rounded from % | JACKLIN-2019 | count 39.8 → 40 |
| Jacklin 2009–2016 | 163/383 = 0.426 [0.377, 0.476] | — | [C] | same | equals NUMBERS.md H4 |
| Two-proportion z, Jacklin periods | z = 2.85, p = 0.0043 (two-sided) | — | [C] | pooled-variance test | — |
| Second magnetometer RBD ratio (cold, d = 0.1) | 1.02626 (3 y); 1.00876 (1 y) | — | [C] | 1000 FIT (X2), T = 26 298 h | hot pair 1 + (1 − e^{−λT}) gives 1.026; d → 0 limit e^{−λT}(1+λT)/e^{−λT} = 1.026 |
| H1 with second magnetometer | 0.830 → 0.852 (+0.022) | — | [C] | H1 0.830295 | hot pair also 0.852 |
| Redundant / single-string ratio, 3 y | 1.319 | — | [C] | H1 0.830295 / 0.629318 | — |
| Field survival, no test: 30 d / 1 y / 3 y | 0.699 / 0.251 / 0.082 | — | [C] | GSFC Weibull | 30 d equals Ch 7 `r_month(0)` (asserted); 1 y equals H3 |
| Survival with test (Table 16.1) | e.g. 500 h, k = 0.5: 0.804 / 0.301 / 0.099 | — | [C] | Ch 7 equivalent-age model | 30 d values equal Ch 7 table |
| Hours equal to second magnetometer, 3 y | 6 / 11 / 23 (k = 1 / 0.5 / 0.25) | h | [C] under A16-1 | root-finding | scales as 1/k (model depends on kh) |
| Hours equal to all redundancy, 3 y | 531 / 1062 / 2123 | h | [C] under A16-1 | same | scales as 1/k |
| 1062 h of continuous running | 6.3 | weeks | [C] | /168 | — |
| Composite 3-y success | baseline 0.082; +500 h (k 0.5) 0.099; 2nd mag 0.084; 2nd mag + 500 h 0.101; single string 0.062; single string + 500 h 0.075 | — | [C] under A16-1 | — | single string = baseline / 1.319 |
| 500 h continuous | 3.0 | weeks | [C] | /168 | — |
| Problem 16.1: Wilson 26/40 | 0.650 [0.495, 0.779] | — | [C] | — | — |
| Problem 16.3: MPPT cold pair (750 FIT) ratio; hours | 1.0197; 3 / 7 / 13 h | — , h | [C] | X2 EPS split | — |
| Problem 16.4: half-width p = 0.5, n = 35 | 0.157 | — | [C] | Wilson | normal approx. 0.166 |
| Problem 16.4: teams per group for 0.10 difference | 392 | — | [C] | (1.96+0.84)² × 0.5 / 0.01 | — |

### D4 Appendices A–F — number log

*From `analysis/NUMBERS_appendices.md`.*

| Appendix | Script | What it produces | Independent check |
|---|---|---|---|
| A | `chA_tables.py` | Table A.1 Weibull median/mean/R(η) for β = 0.5–3; Table A.2 k-of-n values; Table A.3 success-run n; Table A.4 factors 2/χ²(C; 2r+2) | χ²(C;2) = −2 ln(1−C) to 1e-15; k = n gives Rⁿ, k = 1 gives 1−(1−R)ⁿ; β = 1 mean = η; 3-of-4 at 0.98 = 0.9977 (D1 §15.4.6); n(0.98, 0.90) = 114 (Ch 7), n(0.99, 0.90) = 230 (Ch 13) |
| A | (text) | 10 × 1000 h, 0 failures: MTBF ≥ 4343 h at 90 % | equals `ch07_life_test.py` (b) |
| B | `chB_fmeca_table.py` | Table B.1 (27 FMECA rows: 17 critical, 6 SPF, 3 catastrophic) from `ch05_fmeca.py`; Table B.2 (20-item CIL) from `ch15_ncr_cil.py` | rows diffed against the appendix file (identical); counts equal Ch 5 report |
| C | `chC_validation.py` | 20 validation cases, all pass (Table C.1) | each case is itself an independent check (closed form, benchmark, Monte Carlo or second implementation) |
| F | — | Register only; numbers quoted from the chapters' number logs | — |

### Editorial review — independent recomputations (2026-12-03)

Script `analysis/review_independent_checks.py` reaches 21 key results by routes different from the authors' scripts (fresh block product, Markov matrix exponential, numerical hazard integration and root finding, scipy beta quantiles, numerical $\int p\,dV$, Poisson tail). All 21 agree with the book to the stated precision; see `REVIEW.md` §2.3 for the list.
