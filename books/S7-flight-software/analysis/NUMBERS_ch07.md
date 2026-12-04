# S7 Chapter 7 — Number log (On-board time)

Script: `analysis/ch07_clock_budget.py` (run 2026-12-01; imports the simulator's `CucTime` and
`TCScheduler` as second routes). Output: `analysis/ch07_clock_budget.json`.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 7-1 | Drift nominal / +3σ / failed | 1.037 / 2.074 / 43.2 | s/day | C | `obdh.yaml` 12, 4, 500 ppm | = H3a, H3b, H3d |
| 7-2 | Time to 1 s: nominal / +3σ / failed | 23.1 h / 11.57 h / 33.3 min | | C | | 24/1.037 = 23.1 |
| 7-3 | Time to 0.1 s: nominal / +3σ | 2.31 / 1.16 | h | C | | |
| 7-4 | Error after 7 days nominal / +3σ | 7.26 / 14.52 | s | C | | 7× daily |
| 7-5 | 8-h sync, +3σ error | 0.691 | s | C | | |
| 7-6 | CUC resolution; roll-over | 15.259 µs; 2136-02-07 (136.10 yr) | | C | 2 fine, 4 coarse octets; `mission.yaml` epoch | Closed form 2^32/(365.25×86400) |
| 7-7 | P-field level 2 / level 1 | 0x2E / 0x1E | — | C | CCSDS 301.0-B-4 §3.2 | Bit layout 0 010 11 10 |
| 7-8 | Example 2027-03-15T09:30:00.250 | coarse 858375000, fine 16384, `33 29 C3 58 40 00` | | C | | Simulator `CucTime.from_datetime` identical |
| 7-9 | 3-octet fine resolution | 59.6 | ns | C | 2^-24 | |
| 7-10 | Light time nadir / 5°; variation | 1.711 / 7.044; 5.333 | ms | C | slant 2111.7 km | rfsim.yaml 1.71 ms |
| 7-11 | Leap seconds since epoch; TAI−UTC 2000 / now | 5; 32 / 37 | s | C | IERS Bulletin C Leap_Second.dat (Bulletin 72) | IANA leap-seconds.list agrees |
| 7-12 | J2000.0 TT − mission epoch | 64.184 s (J2000.0 = 11:58:55.816 UTC) | s | C | TT−TAI 32.184 | |
| 7-13 | Epoch-label error along orbit | 488 | km | C | v = 7.605 km/s | |
| 7-14 | 0.1 s along ground track | 704 | m | C | 7.039 km/s | |
| 7-15 | WE7.3 offset after 3 days at 24 ppm | 6.22 closed form; 6.0 TCScheduler route | s | C | | Agree within 1 s tick |
| 7-16 | Reboot tag horizon | 26.92 | years | C | tag ≈ 849.3e6 s | |
| 7-17 | Clock-step cases (A,B,C due +2,+3,+4; inserted C,A,B) | none: 2,3,4; +5 s: all at tick 1, order C,A,B; −5 s: 7,8,9 | ticks | C | simulator TCScheduler | |
| 7-18 | S11 capacity declared / accepted | 256 / 300 of 300 | — | C | `pus_services.yaml` | |
| 7-19 | Holdover one orbit at +3σ; slew of 1 s at 100 ppm | 0.136 s; 2.78 h | | C | 94.49 min (O1) | |
| 7-20 | RTC through 3 orbits at 24 ppm | 0.408 | s | C | | |
| 7-21 | Problem 7.7 bounds | 1.497 to 2.136 (1.816 ± 0.320) | s | C, A (Δ = 0.850 s example; ≤1 frame queue) | LOW frame 0.6395 s | |
| 7-22 | Clock event example | 89 | octets | C | 64-char aux | |
