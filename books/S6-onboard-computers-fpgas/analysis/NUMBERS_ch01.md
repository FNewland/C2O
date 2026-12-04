# S6 — Number log, Chapter 1 (The on-board computer in the spacecraft)

Script: `analysis/ch01_hk_data_rate.py` (output `analysis/ch01_hk_data_rate_output.txt`), run 2026-12-01 against `sim/configs/eosat1/`. Labels: C calculated from configuration; M from a manual; X depends on an extension; A assumption. Other chapter-1 figures are quoted from Chapters 2–4 and from NUMBERS.md (H1a, H1d) and are logged there.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Packet overhead per HK packet | 18 | octets | C | 6 primary + 9 secondary (incl. 6-octet CUC) + 1 SID + 2 CRC (`ecss_packet.py`) | SID 2 packet = 152 octets, equal to the `pus_services.yaml` comment: pass |
| Per-SID packet size and rate | Table 1.2 | octets, bit/s | C | `hk_structures.yaml` pack formats and intervals | Sum of parameter sizes per struct; see below |
| HK rate, all 11 SIDs | 1 737.0 | bit/s | C | Table 1.2 | Packets/day × mean size: 198 720 × 94.4 B = 18.76 MB/day, same as rate route |
| HK volume, all SIDs | 18.76 | MB/day | C | as above | as above |
| HK rate, application SIDs (no beacon) | 1 729.5 | bit/s | C | Table 1.2 | sum check |
| HK rate, default SIDs [1, 11] | 839.5 | bit/s | C | `simulation.yaml housekeeping.default_enabled_sids` | 832.0 + 7.5 |
| Manual 04 §5 NOMINAL | 2 048.0 bit/s; 22.12 MB/day | — | M | 1 Hz × 256 B | ratio to config total 1.179 ("18 % higher") |
| Manual 04 §5 SAFE | 102.4 bit/s; 1.11 MB/day | — | M | 0.1 Hz × 128 B | dimensional |
| Manual 04 §5 boot loader | 5.1 bit/s; 0.06 MB/day | — | M | 0.01 Hz × 64 B | dimensional |
| Beacon rate ratio manual/config | 3.33 (rate), 2.3 (size) | — | C/M | 100 s vs 30 s; 64 vs 28 octets | arithmetic; S6-DR-01 |
| HK store history, all application SIDs (no beacon) | 2.21 h (132 min) | h | C | 18 000 packets / 2.267 packets/s | bytes used 1.64 MiB < 4 MiB partition |
| HK store history, all 11 SIDs (used in R-OBC-02; reviewer 2026-12-04) | 2.17 h (130 min) | h | C | 18 000 packets / 2.300 packets/s | = Ch 5 WE5.3 2.17 h; 1.62 MiB used |
| HK store history, default SIDs | 4.84 h | h | C | 18 000 / (1 + 1/30) | arithmetic |
| History vs longest contact gap | 1.64 (1.67 without beacon) | ratio | C | O1 NUMBER_LOG max gap 79.3 min | R-OBC-02 threshold 1.5 × 79.3 = 119 min |
| Worst-case store bytes | 2.74 | MB | C | 18 000 × 152 octets | < 4.19 MB partition |
| HK generated in one max gap | 1 029 | kB | C | 79.3 min × application SID byte rate | dimensional |
| Clock drift, time to 1 s | 1.037 s/day; 23.1 h | — | C | 12 ppm, 1.0 s threshold | = NUMBERS.md H1a, H1d (stepping check) |
| Orbit period | 5 669.3 | s | C | TLE mean motion 15.24 rev/day | = NUMBERS.md input |
| P1.3 TCS at 8 s | 49.0 bit/s; total 1 779.5 bit/s | — | C | SID 3 49 octets | arithmetic |
| P1.4 AOCS SIDs 2, 7 at 2 s | 2.767 packets/s; 1.81 h | — | C | +0.5 packets/s | 109 min < 119 min threshold |
| P1.7 beacons per 8-min pass | 16 (config); 4.8 (manual) | — | C/M | 480 s / 30 s; 480 s × 0.01 Hz | config comment "10–16 beacons" per pass |
| P1.8 +2σ unit time to 1 s | 13.9 | h | C | 20 ppm | 1/(20e-6)/3600 |

Assumptions used in Chapter 1 text (plain words there): CPU design target 50 % (R-OBC-01); survival range −30 to +80 °C (R-OBC-06); the six requirement thresholds of WE1.1 are proposals for the author.
