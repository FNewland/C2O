# P2 — Chapter 13 number log (small-satellite SAR)

Script `analysis/ch13_sar_feasibility.py` (JSON `ch13_sar_feasibility.json`, timeline `ch13_take_timeline.npz`), run
2026-12-03. Inputs: **config** `subsystems/eps.yaml` battery (100 Wh, OCV 24.0–33.6 V linear, internal_r_ohm 0.05,
charge_efficiency 0.94); `simulation.yaml` eps.bus_protection (uv 28.4, eps_safe 27.7, aocs_safe 26.1, cascade 25.9 V);
`orbit.yaml` (513.0 km, 6371.0 km, mean motion 15.24 rev/day); **O1 log** nominal worst-beta gen 45.1 / load 22.9 /
margin 22.2 W, min SoC 86.9 %; nominal_imaging load 26.5 W; image dump 262.1 s; **ch12** `ch12_sar.json` (PRF 5520 Hz,
τ 27.2 µs, echo spread 100.0 µs, A_min 1.07 m², v_g 7042 m/s, NESZ −17.8 dB, Sentinel-1 areas); **ch05**
`ch05_adc_sdr.json` (HIGH user rate 109.7 kbit/s, 196.4 MB/day, union contact 14 320 s ≥10°, 19 775 s ≥5°);
**EOP-ICEYE** 4 kW peak, 3.2 × 0.4 m, ~85 kg, 100 MHz. [ASSUMPTION] PA efficiency 0.30; take 60 s at 15 % duty;
electronics 50 W during the take; take starts at SoC 86.9 %; scene 10 s; f_s = 1.2 B, 8+8 bit; BAQ ratio 2; thermal
mass 2 kg × 900 J/(kg K); buffer droop 10 % from 28.8 V; 64 T/R modules; 1 mm surface error; NESZ problem with
η_a 0.7, F 4 dB, L_s 3 dB (as ch12).

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| Average RF / peak DC / average DC / take load | 600 / 13 333 / 2000 / 2050 | W | dimensional |
| Energy per take (PA only) | 34.2 (33.3) | Wh | limiting case zero duty 0.83 Wh |
| Take as fraction of capacity | 34 | % | — |
| Imaging-profile energy per orbit; ratio take / imaging | 5.67; 6.0 | Wh; — | plan check (ratio to imaging energy) |
| Surplus energy per orbit; recharge (energy only) | 35.0; 1.04 | Wh; orbits | numeric with I²R: 1.21 orbits (ratio = drawn/delivered) |
| Takes per day by energy | 14.7 | — | — |
| SoC at 28.4 V / 27.7 V (OCV) | 45.8 / 38.5 | % | linear OCV |
| Stored energy 86.9 % → 28.4 V | 41.1 | Wh | — |
| OCV at start; max transfer V²/4R start / at uv SoC | 32.34; 5230 / 4033 | V; W | — |
| Current, bus voltage, drop at start | 72.1 A; 28.74 V; 3.61 V | — | quadratic root check P = (V−IR)I |
| C-rate at start (3.47 Ah) | 20.8 | C | — |
| Bus crosses uv / eps_safe / aocs_safe / cascade | 5.0 / 14.5 / 36.5 / 39.0 | s | 0.5 s time step |
| Bus at end of take; SoC at end | 24.3 V; 47.2 % | — | — |
| Cell energy / load energy / I²R loss | 39.7 / 34.5 / 5.1 | Wh | balance 0.0 Wh (energy conservation) |
| Max take load for 60 s ≥ 28.4 V; duty | 1116 W; 8.0 % | — | bisection |
| NESZ at bus-limited duty; penalty | −15.1; 2.7 | dB | 10 log(0.15/0.080) |
| Longest 15 % take ≥ 28.4 V; ground length | 4.9 s; 34.5 km | — | bisection |
| Internal resistance for full take | 0.0078 | Ω | bisection |
| Pulse energy; buffer capacitance (10 % droop); pulses per take | 0.362 J; 4.6 mF; 331 200 | — | ½C(V1²−V2²) |
| Heat per take; ΔT of 2 kg; orbit-average | 84 kJ; 46.7 K; 14.8 W | — | — |
| A_min / largest face (0.0827 m²); array / face | 12.9; 15.5 | — | — |
| Incidence where A_min = face; frequency at 30° | 2.9°; 124 GHz | — | A_min recomputed 1.0666 m² = ch12 |
| Range-cubed advantage 500 vs 700 km | 4.4 | dB | 30 log(7/5) |
| 1 mm surface error: phase; gain loss each way | 0.20 rad; 0.18 dB | — | exp(−σ²) |
| Receive window; fraction of PRI (181 µs) | 127.2 µs; 70 % | — | echo spread + τ |
| Rate in window / average raw / after BAQ | 1.92 / 1.35 / 0.674 | Gbit/s | ratio to ch12 P5 (384 Mbit/s) = 0.70/0.20 |
| Scene (10 s, 70.4 km): raw / BAQ | 13.5 / 6.74 Gbit (843 MB) | — | — |
| 60 s take after BAQ; share of store | 5.06 GB; 25 % | — | — |
| Scene downlink at 128 / 109.7 kbit/s | 52 667 / 61 434 | s | — |
| Days of HIGH capacity per scene; ratio to image dump | 4.29; 201 | — | image dump recomputed 262.144 s = O1 |
| X-band for 20 scenes/day ≥10° / ≥5° | 9.4 / 6.8 | Mbit/s | — |
| Peak RF voltage, 4 kW / 62.5 W on 50 Ω | 632 / 79 | V | √(2PR) |
| Mass ratio ICEYE / EOSAT-1 wet | 6.9 | — | — |
| Sentinel-1 area / A_min | 2.7 | — | ch12 values |
| NESZ recomputed (ch12 case) | −17.81 | dB | ch12 −17.81 (0.004 dB from v_s definition) |
| P13.1 capacity for 60 % DoD / to uv | 56.9 / 63.1 | Wh | — |
| P13.2 NESZ at 500 km with 1.28 m²; area for −20 dB; 8:1 dims | −18.1 dB; 1.59 m²; 3.56 × 0.445 m | — | NESZ ∝ A⁻² |
| P13.8 energy at η 0.45; average / peak DC | 23.1 Wh; 1383 / 8889 W | — | — |
