# P2 — Chapter 15 number log (operations) and appendices A–B

Script `analysis/ch15_day_plan.py` (JSON `ch15_day_plan.json`, NPZ `ch15_day_plan.npz`), run 2026-12-03. Inputs:
**config** `orbit.yaml` TLE and five stations (5° masks), `subsystems/ttc.yaml` HIGH min_elevation_deg 10.0;
**ch05** `ch05_orbit_util.py`, `ch05_adc_sdr.json` (user rates 109.7 / 12.5 kbit/s, standby 0.94 W, bottom-up 3.24 W,
LOW capacity 30.9 MB/day); **ch04** T_sys 397.9 K; **O1 log** margin 22.2 W; **EXT** E1 3.5 W, E4 2500 MB, E5 48 B;
`subsystems/payload.yaml` image_size_mb 4. [ASSUMPTION] receive when sub-satellite point ≥ 45° N; A4 rate per unit
receive time; 20 images/day; AIS first on HIGH; STANDBY outside; 24 h from the TLE epoch, 10 s step; HK limits
±3 dB / +6 dB, 150 % overcurrent rule (simulation.yaml comment).

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| Receive duty | 25.0 | % | — |
| Contact ≥5° / ≥10° this day | 19 910 / 14 300 | s | ch05 48 h average 19 775 / 14 320 |
| AIS / imagery produced | 12.0 / 83.9 | MB/day | — |
| HIGH capacity this day | 196.2 | MB | ch05 196.4 MB/day (0.1 %) |
| AIS share; AIS + images share; continuous AIS + images | 6.1 / 48.9 / 67.2 | % | — |
| AIS downlinked / left | 11.97 / 0.02 | MB | closure 0.0 MB |
| Peak AIS in segment 7 | 0.43 MB (0.02 %) | — | — |
| Receive time with station ≥5° / ≥10° | 57 / 42 | % | — |
| Latency HIGH only: median / p95 / max | 1.5 / 43.5 / 81.2 | min | O1 max contact gap 79.3 min |
| Latency with LOW: median / p95 | 0.2 / 39.7 | min | — |
| Payload orbit-average power; margin with plan / continuous | 1.58; 20.6 / 18.7 | W | between 0.94 and 3.5 W limits |
| Energy per orbit with plan; ratio to continuous | 2.49 Wh; 0.45 | — | — |
| HK noise floor nominal / yellow / red | −128.6 / ±3 / +6 | dBm / dB | T_ant 686 K / 1476 K |
| Line current bottom-up / E1 / trip (150 %) | 0.112 / 0.122 / 0.182 | A | — |
| STANDBY current (card Step 1) | 0.033 | A | 0.94 W / 28.8 V |
| P15.1 duty for LOW only | 64.4 | % | ch05 decoded_duty_fitting_low |
| P15.4 Beaufort latency median / p95 | 0.2 / 0.2 | min | Ch. 6: station in view 81 % |
| P15.7 T_ant for +3.5 dB | 783 | K | — |
| P15.8 spare HIGH; extra 4 MB images | 64.3 MB; 15 | — | — |

## Appendices A–B (`analysis/app_reference_tables.py`, JSON `app_reference_tables.json`)

Constants: k = 1.380649e-23 J/K (−228.6 dBW/K/Hz), kT0 −174.0 dBm/Hz; NF↔T_e tables; noise in payload bandwidths;
FSPL at 513 km and 2607.6 km for seven frequencies (check: AIS nadir–horizon 14.12 dB = 20 log(2607.6/513));
field-width sums AIS msg 1/2/3 168, msg 5 424, msg 18 168, msg 27 96, DF17 112, AIS slot 256 bits (internal
consistency of Appendix B tables only); GPS L1 C/A chip 0.978 µs / 293.1 m, 1.0 ms code, 2.046 MHz, 1540 cycles per
chip, C/N0 of −158.5 dBW into 0 dBi at 290 K 45.5 dB-Hz.
