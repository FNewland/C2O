# L1 Chapter 8 — Numbers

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
