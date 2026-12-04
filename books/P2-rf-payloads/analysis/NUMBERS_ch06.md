# P2 Chapter 6 — number log

Script: `ch06_ais.py` (helper `ch05_orbit_util.py`). Output `ch06_ais.json`. Run 2026-12-01; seeded random numbers
(20261201) make Monte Carlo results reproducible. Inputs: `orbit.yaml` (513.0 km, 6371.0 km, TLE, stations); ITU-M1371 slot
structure (2250 slots/min, 256 bits, 24-bit buffer, 9600 bit/s, BT 0.4); ITU-M2084 (ΔT ≈ 7 s Class A mean, τ 26.7 ms,
k ≈ 1.6, 818 s visibility, 950 km, D/U 10 dB, 1420 ships at 80 %); H1 (EIRP 37.97 dBm, T_sys 344.7 K, 3 dB pol); Ch 3
half-wave monopole pattern (2.15 dBi); ERIKSEN2019 Table 3–4 values.

Assumptions: ship scenarios 150 / 1500 / 3000 in view; random independent polarisation per antenna per message (Faraday
rotation); message 27 at one per 3 min per long-range channel, 160 transmitted bits; target 70° N 135° W (choice).

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| Slot / transmission / guard | 26.67 / 24.17 / 2.50 | ms | 256 bits at 9600 bit/s |
| Guard as range | 750 | km | — |
| Delay nadir / horizon / spread (513 km) | 1.71 / 8.70 / 6.99 (67 bits) | ms | — |
| Delay spread at 950 km | 8.86 | ms | — |
| Ships for full channel load at 7 s | 525 | ships | 2250/4.286 |
| M.2084 formula reproduction (80 %) | 1405 (−1.0 % vs 1420) | ships | published 1420 |
| This model at 950 km (80 %) | 1527 (+7.5 %) | ships | published 1420; geometric k 1.48 vs 1.6 |
| Swath-mean visibility 950 / 513 km; max 513 km | 821 / 559; 703 | s | M.2084 818 s |
| Overlap factor k at 513 km | 1.36 | — | — |
| 80 % capacity at 513 km; without capture | 1542; 1505 | ships | — |
| Single-message success, analytic vs Monte Carlo (40 000), 500 / 1500 ships | 0.2887 vs 0.2893; 0.0262 vs 0.0262 | — | Monte Carlo |
| Scenario Arctic 150: p_msg / P_d | 0.688 / > 0.9999 | — | limit N→1 gives 1 |
| Scenario N. Atlantic 1500: p_msg / P_d | 0.026 / 0.826 | — | — |
| Scenario 3000: p_msg / P_d | 0.0011 / 0.078 | — | — |
| Altitude where N. Atlantic density (7.9×10⁻⁵ km⁻²) hits 80 % | 528 | km | — |
| Footprint area ratio 950/513 | 1.74 | — | — |
| Message 27: transmission / guard | 16.7 / 10.0 | ms | guard > 6.99 ms spread |
| Message 27 p_msg / P_d at 1500; P_d at 3000 | 0.80 / > 0.9999; 0.998 | — | — |
| Diversity (MC 30 000): success X / Z / XZ at 150 | 0.636 / 0.654 / 0.752 (×1.18) | — | — |
| at 1500 | 0.0448 / 0.0348 / 0.0599 (×1.34) | — | fixed-pol case ×1.00 |
| at 3000 | 0.0028 / 0.0016 / 0.0038 (×1.33) | — | NorSat-1 msgs ×1.83 Med, ×1.64 N. Atl. |
| Ship ratio XZ/X at 1500 / 3000 (80 msgs/ship/pass) | 1.02 / 1.28 | — | NorSat-1 ships ×1.51 Med, ×1.01 N. Atl. |
| GMSK 99 % bandwidth BT 0.4 / 0.5 | 9.44 / 9.90 | kHz | MSK limit 1.18 Rb = 11.3 kHz; phase per bit π/2 exactly |
| With ±3.81 kHz Doppler | 17.1 | kHz | < 25 kHz |
| Beaufort target passes/day 0° / 5°; mean pass | 12.5 / 10.5; 9.4 min | — | Inuvik 5°: 10.5/day = O1 log |
| Coverage per day; median / max gap | 118 min (8.2 %); 83 / 383 min | — | — |
| Station in view while target in view | 81 % | — | — |
| Latency from target median / p95 | 0 / 41 | min | — |
| Latency from anywhere mean / median / max | 16.6 / 13.5 / 78.3 | min | O1 log max gap 79.3 min |
| Inuvik–target distance | 196 | km | — |
| Freq. resolution 1/T_tx; cells across 7.6 kHz | 41; 184 | Hz; — | — |
| Problem 6.1: messages per 12 h at 10 s / 7 s | 4320 / 6171 | — | — |
