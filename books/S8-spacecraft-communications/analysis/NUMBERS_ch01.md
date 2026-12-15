# S8 Chapter 1 — Numbers

Script: `analysis/ch01_requirements_table.py` (run 2026-12-01; output `analysis/ch01_requirements_table.out`). Reads `sim/configs/eosat1/subsystems/ttc.yaml`, `subsystems/eps.yaml`, `planning/ground_stations.yaml`, `rfsim.yaml`, `orbit.yaml`; imports no simulator code. Labels: C calculated, A assumed, X extension, cfg configured value. Margins quoted in Chapter 1 (26.0, 29.1 dB) come from Chapter 3 (`NUMBERS_ch03.md`).

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Uplink / downlink carriers | 2025.0 / 2200.0 | MHz | cfg | `ul_freq_mhz`, `dl_freq_mhz` | — |
| Carrier separation | 175.0 | MHz | C | as above | by hand |
| TC rate | 4000 | bit/s | cfg | `tc_uplink_rate_bps` | — |
| EIRP at 2.0 W | 6.0 | dBW | C | `eirp_dbw` 3.0 + `sc_gain_dbi` 3.0 | exact 10 log 2 + 3 = 6.010; config rounding −0.010 dB |
| PA output at nominal level | 3.01 dBW / 33.01 dBm | — | C | `pa_ref_power_w` 2.0 | 10 log 2 |
| EIRP at PA levels 1.0 / 2.0 / 5.0 W | 2.99 / 6.00 / 9.98 | dBW | C | `pa_*_power_w` | differences ±3.01 dB, +3.98 dB match ttc.yaml comment |
| DC-to-RF efficiency at 1.0 / 2.0 / 5.0 W on 11 W | 9.1 / 18.2 / 45.5 | % | C | eps `transponder_hi_power_w` | 45.5 % vs ttc.yaml "20–35 %" range (finding, Ch 7) |
| PA heat at 2.0 W RF | 9.0 | W | C | 11 − 2 | tcs.yaml 0.85 × 11 = 9.35 W, within 0.35 W |
| Receiver DC | 1.5 | W | cfg | `transponder_rx_power_w` | — |
| TLE period | 94.49 | min | C | mean motion 15.24 rev/day | sphere at 513 km: 94.74 min (0.25 min, altitude definition, D3) |
| Receiver energy per orbit / per day | 2.36 / 36.0 | Wh | C | 1.5 W × period, × 24 h | dimensional |
| Receiver energy per orbit as % of 100 Wh battery | 2.4 | % | C | eps `battery.capacity_wh` 100 | — |
| HK generation | 1759.4 | bit/s | C | Σ 8 L/T over the 11 structures of `telemetry/hk_structures.yaml`, packet = parameters + 19 octets (changed 2026-12-15; was 1378.5 from the `ttc.yaml` comment) | S7 NUMBERS H1a 1759.4 |
| HK channel rate | 2026 | bit/s | C | × 255/223 × 1115/1107 | S7 H1c 2026.4; the `ttc.yaml` comment's 1588 bit/s follows from its stale 1378.5 |
| LOW duty for real-time HK | 12.7 | % | C | 2026 / 16 000 | S7 H1d 12.67 %; `ttc.yaml` comment 9.9 % is stale |
| SID 11 rate | 7.47 | bit/s | C | 28 B / 30 s | manual 7.5 bps |
| SAFE headroom over SID 11 | 134 | × | C | 1000 / 7.47 | ttc.yaml "134x" |
| Beacon burst / duty | 0.224 s / 0.747 % | — | C | 28 B at 1 kbit/s per 30 s | ttc.yaml comment 0.75 % |
| Beacon orbit-average DC | 0.212 | W | C | 0.2 standby + 1.6 × duty | keying part 0.0134 W vs comment 0.013 W |
| Image dump at HIGH | 262.1 | s | C | 4 MiB / 128 kbit/s | ttc.yaml comment 262.1 s |
| Rung steps | 12.04 / 9.03 | dB | C | 10 log 16, 10 log 8 | manual §2.4 |
| Command-loss timeout | 24 | h | C | 86 400 s | — |
| Occupied bandwidths (RF-09) | 3.11 / 49.76 / 99.51 | kHz | C | see NUMBERS_ch02 | manual 3.1 / 49.8 / 99.5 |
| Margin policy (≥ 3 dB worst case; mean − 2σ TM, − 3σ TC) | — | — | X (proposed) | `EXTENSIONS_ch01.md` | YUEN82 §1.3.2.3 criterion |

Problem answers (Chapter 1): 1.4 duty 0.747 %, 0.212 W; 1.7 2.36 Wh, 36.0 Wh, 2.4 %; 1.8 2.99/6.00/9.98 dBW and 9.1/18.2/45.5 % — all from the script above.
