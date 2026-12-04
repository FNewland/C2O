# NUMBERS — Chapter 11 (The payload data chain and compression)

Run 2026-12-01. Script `analysis/ch11_data_chain.py` (output `ch11_data_chain.out`, `.json`; random seed
20261201, so the synthetic-scene results are reproducible), shared model `ch09_instrument.py`.
Label key: C config, E extension, A assumption.

## Assumptions introduced in Chapter 11

| ID | Assumption | Value | Used in |
|---|---|---|---|
| A11-1 | SpaceWire data character 10 bits per 8 data bits (ECSS-E-ST-50-12) | 10/8 | §11.1.2 |
| A11-2 | Synthetic scenes (structure amplitudes, land texture and spectrum, 60 % cloud at 0.8–1.0 Lmax) | see script | WE 11.1 |
| A11-3 | Simplified CCSDS 121 coder: J = 16, k = 0..10 + no-compression, 4-bit ID (no zero-block or second-extension) | — | WE 11.1 |
| A11-4 | 3-D predictor: mean(W, N) minus scaled previous-band error where it lowers variance | — | WE 11.1 |
| A11-5 | Packet data field 1024 octets; secondary header 10; CFDP IDs and sequence number 2 octets each; offset 4 | — | WE 11.2 |
| A11-6 | Aggregates stored at 16 bits | — | Table 11.1 |
| A11-7 | Daily contact 5.6 h (O1 Ch. 8); 42.5 passes ≥ 10° (O1 NUMBER_LOG); standard day 8 dumps (O1 Ch. 8) | — | WE 11.3 |

## Results

| Quantity | Value | Unit | Label | Section | Independent check |
|---|---|---|---|---|---|
| Pixel rate per band / total | 1.999 / 7.995 | Mpx s⁻¹ | C | A | 8192 × 244; Chapter 5 D8 (1.9988 / 7.9954 MHz) |
| Raw rate at 244 Hz / matched / 16-bit words | 95.9 / 82.9 / 127.9 | Mbit s⁻¹ | C | A | H2; config 96 |
| Focal-plane to HIGH ratio | 750 | — | C | A | 95.94e6/128e3 = 749.6 |
| SpaceWire rate needed, packed / 16-bit | 119.9 / 159.9 | Mbit s⁻¹ | C,A | A | × 10/8 |
| Bytes per 4-band line | 49 152 | B | C | A | 8192 × 4 × 1.5 |
| Raw 2048-line frame | 100.66 | MB | C | A | H2; payload.yaml comment 100.7 MB |
| Readout time of 4 MiB at 95.9 Mbit/s | 0.350 | s | C | A | payload.yaml comment "~0.33 s" (at 96 Mbit/s, MB vs MiB) |
| Raw frames in 20 000 MB store / courseware images | 199 (198.7) / 5000 | — | C | B | |
| Frame / 4 MiB | 24.0 | — | C | P | H2 |
| 4 MiB as full-res lines / strip | 85.3 / 2.46 km | — | C | D | |
| 4 MiB as square crop | 836 px, 27.9 km | — | C | D | |
| 4 MiB as 300 m aggregate (9×9, 16 bit) | 910 px, 7280 B/line, 576 lines × 260 m = 150 km × 273 km | — | C,A | D | |
| 4 MiB as 1 km aggregate (30×30, 16 bit) | 273 px, 2184 B/line, 1920 lines × 866 m = 1663 km × 273 km | — | C,A | D | |
| Noise in DN at Ltyp, 443/560/665/865 | 11.22 / 13.95 / 9.69 / 5.29 | DN | E | C gauss | Chapter 6 model ÷ 9.77 |
| Read noise | 2.56 | DN | E | C | 25/9.77 |
| Open ocean: unit-delay H / Rice bits / 3-D H | 5.79 / 6.10 / 5.58 bits (ratios 2.07 / 1.97 / 2.15) | — | E,A | C | Gaussian closed form per band 6.04/6.35/5.82/4.95 = simulated to 0.01 bit |
| Ocean front | identical to open ocean (5.79 / 6.10 / 5.58) | — | | C | 1 % step ≪ noise |
| Coast and land | 7.68 / 7.69 / 7.22 bits (1.56 / 1.56 / 1.66) | — | | C | |
| Broken cloud | 3.29 / 4.19 / 3.50 bits (3.64 / 2.87 / 3.43); 60 % saturated | — | | C | |
| Rice overhead over entropy, ocean / cloud | 0.31 / 0.90 | bits | | C | |
| Near-lossless (north DPCM), ocean, m = 0/1/2/4/8: H | 5.92 / 4.34 / 3.61 / 2.80 / 1.98 bits | — | | C | Δ ≈ log2(2m+1) |
| — ratio | 2.03 / 2.76 / 3.32 / 4.29 / 6.06 | — | | C | |
| — rmse error | 0 / 0.82 / 1.41 / 2.58 / 4.88 DN; max error = m | — | | C | discrete uniform on {−m..m}: √(m(m+1)/3) = 0.816 / 1.414 / 2.582 / 4.899 |
| Coast m = 1 / 8 ratio | 1.89 / 3.04 | — | | C | |
| Cloud m = 1 / 8 ratio | 4.62 / 9.46 | — | | C | |
| SNR loss, m = 1: 443 / 865 | 0.26 / 1.17 | % | | P | quadrature with noise |
| SNR loss, m = 2: 443 / 865 | 0.79 / 3.39 | % | | P | |
| SNR loss, m = 8: 443 / 865 | 8.3 / 26.5 | % | | P | |
| Half read noise; m=1 gain over m=0 | 1.28 DN; 1.36 | — | | P | 2.76/2.03 |
| Simulator ocean ratio model | 3.5 | — | C | P | 4.0 − 2.5 × 0.2 (payload_basic.py) |
| 25 MB product: user bytes/packet, packets, link bytes | 1000, 25 000, 25.75 MB | — | A | F, P | |
| Overhead | 3.00 % | — | A | F | 30/1000 |
| Channel time: no headers / with packets / planned (0.8) | 1562.5 / 1609 / 1953 s | — | C,A | F, P | |
| Packet share of planner allowance | 12 % (46.5 of 390.6 s) | — | | P | |
| Capacity: standard day / every 10° pass / all contact | 33.6 / 178.3 / 258.0 MB/day | — | C (O1) | E | 5.6 h × 3600 × 128 kbit/s × 0.8 / 8 |
| Raw strips/day | 0.33 / 1.77 / 2.56 | — | | E | |
| Strips/day lossless (2.15) | 0.68 / 3.63 / 5.25 | — | | E | |
| Strips/day near-lossless m = 1 (2.76) | 0.92 / 4.90 / 7.09 | — | | E | |
| Raw frame dump time | 2.18 | h | C | E | H2 |
| One frame per orbit, generated | 1534 MB/day; 5.9 × upper bound; fills store in 13.0 d | — | C | E, P | |
| 4 MiB 300 m scenes per day (every 10° pass) | 42.5 | — | | P | |
| WE 11.4 mix: 20 agg / 10 crop / 12.5 rest | 83.9 / 41.9 / 52.4 MB = 178.3 MB; raw m=1 strip 36.4 MB; track 2993 km | — | | P | sums to capacity |
| Standard day share of mix | 0.188 | — | | P | 8/42.5 |
| Along-track motion per ms of time error | 7.04 m = 0.211 px | — | C | P | v_g × 1 ms |
| 1000 agg lines at 300 m: 16 / 12 bit | 7.28 / 5.46 MB | — | | P | |
