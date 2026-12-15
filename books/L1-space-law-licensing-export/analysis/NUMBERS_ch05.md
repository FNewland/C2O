# L1 Chapter 5 — Numbers

Script: `analysis/ch05_filing.py` (run 2026-12-03; rerun 2026-12-15 with the fee block C5.7; output `ch05_filing.json`). Inputs: `sim/configs/eosat1/orbit.yaml`, `subsystems/ttc.yaml`, `subsystems/eps.yaml`, `analysis/00_baseline_check.json` (H2, H3). Labels: C calculated, R read, A assumed.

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
