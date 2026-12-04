# V1 Chapter 13 — Number log

Scripts (run in this order from the repository root):

    python3 books/V1-assembly-integration-test/analysis/ch13_doppler.py
    python3 books/V1-assembly-integration-test/analysis/ch13_rf_test_matrix.py
    python3 books/V1-assembly-integration-test/analysis/ch13_svt_coverage.py
    python3 books/V1-assembly-integration-test/analysis/ch13_upload.py

Each writes a JSON file of the same name beside it. All values below were produced on 2026-12-01 against
`sim/configs/eosat1/` unmodified (C2O commit 77a9368 baseline of the volume).

## Doppler (ch13_doppler.py)

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| C13.1 | Passes above 5° at the five stations in 48 h | 103 | – | orbit.yaml TLE, SGP4, 1 s step; ground_stations.yaml | Mean pass 441.9 s vs 448 s quoted in ttc.yaml (1.4 %) | calculated |
| C13.2 | Maximum downlink Doppler shift, 2200.0 MHz (Iqaluit) | 52.06 | kHz | as C13.1 | Bound f v/c = 55.84 kHz; overhead closed form at 5°: 51.48 kHz (ratio 1.011) | calculated |
| C13.3 | Maximum downlink Doppler shift at Svalbard | 52.02 | kHz | as C13.1 | as C13.2 | calculated |
| C13.4 | Maximum downlink Doppler rate (Svalbard, 85.6° pass) | 790.7 | Hz/s | as C13.1 | Overhead closed form f v²R/(c r h) = 766.6 Hz/s (ratio 1.031; SGP4 radius 6873.4 km < 6884 km configured) | calculated |
| C13.5 | Maximum uplink Doppler shift, 2025.0 MHz | 47.92 | kHz | as C13.1 | = C13.2 × 2025/2200 | calculated |
| C13.6 | Maximum uplink Doppler rate | 727.8 | Hz/s | as C13.1 | = C13.4 × 2025/2200 | calculated |
| C13.7 | Orbital speed at 6884 km | 7609.4 | m/s | μ = 3.986004418e14 m³/s², R = 6371 km, h = 513 km | dimensional | calculated |
| C13.8 | Highest Svalbard pass in 48 h | 85.6° max elevation, 550 s (9.2 min) | – | as C13.1 | – | calculated |
| C13.9 | SGP4 mean orbit radius | 6873.4 | km | as C13.1 | configured 6884 km; difference explained in D3 (series baseline) | calculated |
| C13.10 | Test offsets (rounded up) | DL ±53 kHz, ramp 800 Hz/s; UL ±48 kHz, ramp 750 Hz/s | – | C13.2–C13.6 | ≥ maxima | calculated |

## Link levels and test matrix (ch13_rf_test_matrix.py)

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| C13.11 | Strongest C/N0 (90°, Inuvik 22.0 dB/K) | 100.3 | dBHz | ttc.yaml EIRP 3.0 dBW + 3.0 dBi, losses | sim/tools/link_budget_ladder.py run as separate process: max diff 0.048 dB over 60 cases | calculated |
| C13.12 | SAFE weakest (5°, Troll 18.5 dB/K): C/N0, margin | 80.6; 48.5 | dBHz; dB | as C13.11 | ladder 48.5 dB | calculated |
| C13.13 | LOW weakest (5°, Troll): margin | 36.5 | dB | as C13.11 | ladder 36.5 dB | calculated |
| C13.14 | HIGH weakest (10°, Troll): C/N0, margin | 84.8; 30.1 | dBHz; dB | min_elevation_deg 10 | ladder 30.1 dB | calculated |
| C13.15 | Threshold C/N0 (implementation loss included): SAFE, LOW, HIGH, UL | 32.1, 44.1, 54.7, 45.6 | dBHz | required 9.6 dB − coding gain (7.5/7.5/6.0/0) + 10 log R_b | dimensional | calculated |
| C13.16 | Threshold + 3 dB C/N0: SAFE, LOW, HIGH, UL | 35.1, 47.1, 57.7, 48.6 | dBHz | as C13.15 | – | calculated |
| C13.17 | Uplink baselines at 5° (Eb/N0; margin): manual 53 dBW/800 K; S8 649 K; planning file 200 W on 7.3 m dish (EIRP 64.2 dBW, gain 41.2 dBi); rfsim constant; spread | 49.3 (39.7); 50.2 (40.6); 60.5 (50.9); 25.0; 35.5 | dB | ttc.yaml losses with cosec atmosphere (2.87 dB), FSPL 165.07 dB at 2111.7 km, 2025 MHz; `[ASSUMPTION: 55 % dish efficiency]` | Ch. 11 (U.margin_db) gives the same 39.7 dB with the cosec atmosphere (review 2026-12-03; was 42.1 dB with 0.5 dB zenith loss); S8 N3 39.7 dB | calculated (V1-DR-16) |
| C13.18 | BER at threshold / threshold + 3 dB (effective 9.6 / 12.6 dB, BPSK) | 9.74 × 10⁻⁶ / 8.06 × 10⁻¹⁰ | – | 0.5 erfc(√(Eb/N0)) | config treats 9.6 dB as the 10⁻⁵ point | calculated |
| C13.18b | Uplink nominal test level (manual values): C/N0 incl. impl. loss | 85.3 | dBHz | Eb/N0 49.3 + 10 log 4000 | – | calculated |
| C13.19 | Test points | 48 DL + 12 UL = 60 | – | 3 rungs × 4 levels × 4 Doppler; UL 3 × 4 | – | calculated |
| C13.20 | Zero-error bits for 10⁻⁵ at 95 % | 2.996 × 10⁵ | bits | N = −ln(0.05)/p | exact binomial ln(0.05)/ln(1 − p) agrees to 4 figures | calculated |
| C13.21 | Demonstration time for 10⁻⁵: SAFE, LOW, HIGH, UL | 299.6, 18.7, 2.3, 74.9 | s | C13.20 / R_b | – | calculated |
| C13.22 | Zero-error bits for 10⁻⁶; time at LOW | 2.996 × 10⁶; 187.2 | bits; s | as C13.20 | – | calculated |
| C13.23 | Test time for the matrix | 5.2 | h | `[ASSUMPTION: 2 min set-up + 1 min record per point; ramp points +2 min]` + C13.21 | – | estimated |

## SVT coverage (ch13_svt_coverage.py)

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| C13.24 | LEOP steps, TCs, verifications (7 cards) | 50, 63, 119 | – | procedures/leop/*.md | second parser agrees | calculated |
| C13.25 | Steps G / S / O | 30 / 17 / 3 (60 / 34 / 6 %) | – | per-step classification in the script (author judgement, stated per step) | sums to 50 | assessed |
| C13.26 | Steps O without a GPS signal simulator | 9 (18 %) | – | 6 GPS-stimulated steps move S → O | – | assessed |

## Software upload (ch13_upload.py)

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| C13.27 | Image slot app_b | 524 288 (512 KiB) | B | memory_map.yaml | – | read |
| C13.28 | CLTU length for 200 B data | 274 | B | packet 218, frame 225, 33 BCH codewords; CCSDS 231.0-B-4 start 2 B, tail 8 B; `[ASSUMPTION: 200 B data per MEM_LOAD]`; TC frame overhead 7 B (typical 5 B header + 2 B FECF) | – | calculated |
| C13.29 | Efficiency | 0.730 | – | 200/274 | product of per-layer ratios agrees | calculated |
| C13.30 | Packets; uplink time | 2622; 1437 s (23.95 min) | – | 4000 bit/s | – | calculated |
| C13.31 | Usable time per pass; passes needed | 353.5 s; 4.07 (five in practice) | – | mean pass 441.9 s × `[ASSUMPTION: 0.8 usable]` | – | calculated |
| C13.32 | Variant 400 B: CLTU, efficiency, time, passes | 498 B, 0.803, 1306 s, 3.69 | – | as above | – | calculated |
| C13.33 | CRC block (MEM_CHECK uint16 length) and number of checks | 32 KiB; 16 | – | max length 65 535 B | 16 × 32 768 = 524 288 | calculated |
