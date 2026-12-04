# S5 Chapter 1 — numbers

Run 2026-12-01: `python3 -I ch01_baseline.py` then `python3 -I ch01_problems.py` (both write JSON beside them).
Inputs: `sim/configs/eosat1/orbit.yaml`, `subsystems/prop.yaml`; constants from `tools/c2o_core` (WGS-84 μ, R_E, f;
EGM96 J₂). sgp4 2.27 (WGS-72, as the simulator). Optional: pymsis 0.13 (NRLMSIS 2.1) for S5-DR-01.
Labels: C calculated, CFG configuration, A assumption.

| Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|
| Keplerian a from n = 15.24 rev/day | 6871.93 | km | C | ch01_baseline | NUMBERS H1a 6871.93; period from 2π√(a³/μ) = 94.49 min |
| SGP4 Brouwer mean a | 6868.88 | km | C | ch01_baseline (Satrec.a) | orbit.yaml comment 6868.9 km |
| a − R_E | 493.79 | km | C | ch01_baseline | arithmetic |
| Period | 94.49 | min | C | 1440/15.24 | 2π√(a³/μ): identical |
| Circular speed at a | 7.616 | km/s | C | √(μ/a) | vis-viva at T-0 osculating state 7.616 (ch02) |
| Mean / min / max geocentric distance, 24 h | 6873.39 / 6863.63 / 6880.12 | km | C | SGP4 10 s steps | mean − Keplerian a = 1.46 km; mean − Brouwer a = 4.50 km |
| Altitude, simulator convention (WGS-84 f on 6371 km a), mean / min / max | 512.9 / 503.0 / 530.1 | km | C | ch01_baseline `ecef_to_sim_lla` | orbit.yaml comment 513 (503–530): reproduced |
| Altitude, WGS-84 geodetic, mean / min / max | 505.8 / 495.9 / 523.0 | km | C | ch01_baseline | series baseline 505.8 km (D3); astropy height at T-0 agrees to 1 mm (ch02) |
| Altitude above 6371 km sphere, mean / min / max | 502.4 / 492.6 / 509.1 | km | C | ch01_baseline | — |
| Decomposition of 513 − (a − R_E) = 19.21 km | 7.14 + 10.51 + 1.46 (+0.11 rounding) | km | C | ch01_problems p2 | mean WGS-84 radius under the track 6367.6 km (c2o_core `mean_ground_track_radius`) gives 10.53 km |
| Surface radius change equator → 82.6° | 21.03 | km | C | ch01_baseline | WGS-84 a − r(82.6°) |
| Geodetic height range over 24 h | 27.13 | km | C | ch01_baseline | — |
| Δv capability at Isp 196 / 208 / 220 s | 63.03 / 66.88 / 70.74 | m/s | C | rocket equation, prop.yaml masses | prop.yaml 66.9; NUMBER_LOG 63.0–70.7 |
| Δv capability, blowdown integrated | 65.79 | m/s | C | 00_baseline_check h2 | prop.yaml 65.8; lies inside the bounds |
| Total impulse at 208 s | 815.9 | N s | C | m_p Isp g₀ | — |
| Total firing time | 4055 | s | C | 00_baseline_check | 816 N s / 4055 s = 0.20 N mean thrust, between 0.33 and 0.14 N |
| End pressure | 9.33 | bar | C | isothermal blowdown | prop.yaml 9.33 |
| Ullage at BOL | 237.4 | cm³ | C | 560 − 400/1.240 | prop.yaml 237 |
| Thrust at EOL | 0.140 | N | C | 0.33 × 9.33/22 | prop.yaml 0.14 |
| Δv linearised, I g₀ m_p / m̄ | 66.88 | m/s | C | ch01_baseline | equals rocket equation to 0.01 % (mass ratio near 1) |
| Speed change r = 6891.1 vs a = 6871.9 km | 0.14 | % | C | ch01_baseline | NUMBERS consistency item 3 |
| S5-DR-01: NRLMSIS 2.1 global-mean scale height 480–540 km, F10.7 = 140 | 64.69 | km | C | ch03_density | — |
| S5-DR-01: density ratio ρ(505.8 km)/ρ(513 km) | 1.118 | – | C | exp(7.24/64.69) | NRLMSIS evaluated at both heights: 1.118 |
| S5-DR-01: drag make-up at WGS-84 mean altitude | 8.45 | m/s per yr | C | 7.556 × 1.118 | — |
| S5-DR-01: extra 2-yr requirement with 5 % and 10 % | 2.07 | m/s | C | 2 × 7.556 × 0.118 × 1.05 × 1.10 | compare margins +1.6 / +2.7 m/s (NUMBERS H5a) |
| P1.1: a, T, a − R_E for n = 15.06 | 6926.57 / 95.62 / 548.44 | km / min / km | C | ch01_problems | — |
| P1.7: Δv with 0.500 kg at 196 / 208 / 220 s | 78.46 / 83.27 / 88.07 | m/s | C | ch01_problems | — |
| P1.8: 1 m/s burn time BOL / EOL | 37.6 / 85.7 | s | C | m Δv / F | — |
| O1 positions and budget lines (Table 1.2) | as prop.yaml | m/s | CFG | NUMBERS H3a–H5a | reproduced by 00_baseline_check |
