# P1 Chapter 5 — number log

Script: `analysis/ch05_detector.py` (run 2026-12-01; output `ch05_detector.out`, data `ch05_detector.json`).
Inputs: `sim/configs/eosat1/` (payload, tcs, orbit, mission), `00_baseline_check.json`, X-02/X-04/X-05/X-07,
[PVEDU-SI] silicon absorption, [EMBERGER2024] damage rate, D3 NUMBERS 8-17/8-19. Label key as NUMBERS.md:
C calculated from config, E depends on an extension, A depends on an assumption.

## Assumptions introduced in this chapter

| ID | Assumption | Value | Where used | What would replace it |
|---|---|---|---|---|
| A5-1 | (1−R)·F for the implied collection depth | 0.9 | D1 | Device data |
| A5-2 | Dark-current doubling temperature | 7 K | D4, D7, Fig 5.5 | Measured dark vs T in TVAC (DET-07) |
| A5-3 | Internal sink for cooler power | +12 °C (tcs.yaml derivation) | D4 | S2 network results (Ch. 12 uses them) |
| A5-4 | 1 MeV neutron NIEL in Si | 2.04 × 10⁻³ MeV cm²/g | D7 | ECSS-E-HB-10-12A table value |
| A5-5 | Pixel depleted depth | 3 µm | D7 | Device data |

## Results

| # | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| 5-1 | Absorption depth 1/α at 443/560/665/865 nm | 0.34 / 1.73 / 4.04 / 21.96 | µm | C | Log-interpolation between tabulated points; 560 nm is a table point (5.78e3 cm⁻¹ → 1.73 µm) ✓ |
| 5-2 | Fraction absorbed in 5/10/15/40 µm at 865 nm | 0.204 / 0.366 / 0.495 / 0.838 | — | C | Limit d→∞ → 1 ✓ |
| 5-3 | Collection depth implied by X-04 QE at 865 nm | 8.9 | µm | E, A5-1 | Inverse of 5-2 formula reproduces QE 0.30 ✓ |
| 5-4 | QE limit at 865 nm, 5 µm, ×0.9 | 0.183 | — | A5-1 | 0.9 × 0.204 ✓ |
| 5-5 | Noise budget at Ltyp, 4.098 ms: SNR 443/560/665/865 | 103.8 / 131.7 / 88.0 / 39.5 | — | E | Asserted equal to H3 in script ✓; below √S (106.7/134.0/91.3/45.2) ✓ |
| 5-6 | Read-noise share of variance | 5.2 / 3.4 / 7.0 / 23.3 | % | E | Shares sum to 100 % ✓ |
| 5-7 | Well fill at Ltyp | 28.4 / 44.9 / 20.8 / 5.1 | % | E | S/40 000 ✓ |
| 5-8 | Quantisation step, noise, read noise in DN | 9.77 e⁻/DN, 2.82 e⁻, 2.56 DN | | E | q/√12 ✓ |
| 5-9 | Dark per 4.098 ms at −15 °C | 0.820 | e⁻ | E | 200 × 0.004098 ✓ |
| 5-10 | PTC recovery (seed 1288): K, σd, η | 0.1023 DN/e⁻ (true 0.1024, −0.14 %), 24.95 e⁻ (true 25.02), 0.601 (true 0.600) | | E | Recovers the generating values within 0.3 % (second method: known truth) ✓ |
| 5-11 | Td from generation law at 258 K / 285 K; diffusion law 258 K | 6.71 / 8.11; 3.35 | K | C | Bracket the assumed 7 K (A5-2) ✓ |
| 5-12 | Dark rate at −20/−16/−15/−10/−3/0/+11.5 °C | 121.9 / 181.1 / 200.0 / 328.1 / 656.3 / 883.3 / 2758 | e⁻/s | E, A5-2 | Ratio +11.5/−15 = 13.79 = 2^(26.5/7) ✓ |
| 5-13 | Dark per dwell at same temperatures | 0.50 / 0.74 / 0.82 / 1.34 / 2.69 / 3.62 / 11.30 | e⁻ | E, A5-2 | ×0.004098 ✓ |
| 5-14 | Dark shot / read noise, −15 °C and +11.5 °C | 0.036 / 0.134 | — | E | √(0.82)/25, √(11.3)/25 ✓ |
| 5-15 | SNR 865 nm at −15 °C and +11.5 °C | 39.50 / 39.43 | — | E | Limit dark→0 returns H3 ✓ |
| 5-16 | Temperature where dark shot = read at 4.1 ms | +52.0 | °C | E, A5-2 | Inverse law ✓ |
| 5-17 | Integration for dark shot = read: −15 °C / +11.5 °C | 3.12 / 0.227 | s | E | 625/200, 625/2758 ✓ |
| 5-18 | Offset change for 5 K drift, −15 °C / +11.5 °C | 0.525 / 7.243 e⁻ (0.026 / 0.354 % of 865 signal) | | E, A5-2 | Equals Ch. 12's 0.53 / 7.24 e⁻ ✓ |
| 5-19 | Cooler lift at 15 W, floor, margin at −15 °C | 31.24 K, −19.24 °C, 4.24 K | | C | Equals tcs.yaml comment "sink +12 imaging 31.24 K → −19.24 °C" ✓ |
| 5-20 | Cooler input needed at −20/−15/−10/−8/−5/0 °C | 15.76 / 11.14 / 7.39 / 6.12 / 4.46 / 2.29 | W | C, A5-3 | Inverse of tcs_basic law; P(−15) < 15 W consistent with 5-19 ✓ |
| 5-21 | Heat to lift at −15 °C imaging; Carnot COP | 24.50 W; 9.56 | | C | 0.833 × 27 + 2 ✓; 258.15/27 ✓ |
| 5-22 | TDI stages for SNR 100 at 865 nm: CCD / digital | 6 (108.0) / 7 (104.5) | — | E | M = 1 returns 39.50 (H3) ✓; M = 32 → 254.5 vs √(32S) = 255.8 ✓ |
| 5-23 | TDI slip per stage at 244 Hz; total and MTF at M = 6 | 0.136 px; 0.814 px, 0.749 | | C | 1 − 210.9/244 ✓ |
| 5-24 | Cross-track Earth-rotation velocity at equator; drift at M = 6 | 455.9 m/s; 0.336 px | | C | v_rot·sin(track angle 101.09°) ✓ |
| 5-25 | CTE for <1 % loss, 8192 / 4096 / 2048 transfers | 0.99999877 / 0.99999755 / 0.99999509 | — | C | CTE^n = 0.99 ✓ |
| 5-26 | Loss at CTI 1e-6 / 1e-5 / 1e-4, 8192 transfers | 0.82 / 7.87 / 55.9 | % | C | ≈ n·CTI for small CTI (0.82 %) ✓ |
| 5-27 | Same, 4096 transfers | 0.41 / 4.01 / 33.6 | % | C | ✓ |
| 5-28 | DDD Si, 3 yr, 2.5 mm Al | 4.454 × 10⁷ | MeV/g | D3 | 4.63e9 × 0.00962 = D3 8-19 TNID 4.45e7 ✓ |
| 5-29 | Φeq (1 MeV n) | 2.18 × 10¹⁰ | cm⁻² | A5-4 | DDD/NIEL ✓ |
| 5-30 | ΔI at 20 °C (α = 8.2e-17 / 1.11e-16 A/cm) | 1014 / 1373 | e⁻/s | A5-4, A5-5 | Dimensional A cm⁻¹·cm⁻²·cm³ ✓; two published rates within ×1.35 ✓ |
| 5-31 | ΔI at −15 °C; EOL dark; growth | 31.7 (42.9) e⁻/s; 232 e⁻/s; ×1.16 | | A5-2…5 | Growth factor equal at both temperatures (same law) ✓ |
| 5-32 | ΔI uncooled; EOL dark | 437 (592) e⁻/s; 3195 e⁻/s | | A | ✓ |
| 5-33 | Pixel rate per band / total; bit rate | 2.00 / 8.00 Mpx/s; 95.9 Mbit/s | | C | Equals payload.yaml data_rate_mbps 96 ✓ |
| 5-34 | Pixel time per port, 4 ports | 2.0 | µs | C | ✓ |
| 5-35 | Dynamic range FW/σr | 1600 (64.1 dB) | — | E | ✓ |
| 5-36 | HawkEye 10 µm vs 5.5 µm signal ratio | 3.31 | — | C | (10/5.5)² ✓ |
