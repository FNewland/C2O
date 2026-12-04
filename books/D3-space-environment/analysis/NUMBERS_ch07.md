# D3 Chapter 7 — number log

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

## EDAC and scrubbing (C), W = 67 108 864 codewords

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
