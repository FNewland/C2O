# S3 — Number log, chapter 10 (Power distribution, protection, grounding and EMC)

Pass 1, 2026-12-01. Rerun from `analysis/`:

    python3 ch10_trip_levels.py; python3 ch10_harness.py; python3 ch10_battery_fault.py
    python3 ch10_emc.py; python3 ch10_problems.py

## Assumptions in force (chapter 10)

- [ASSUMPTION: unit input capacitances] obc 100, ttc_rx 22, ttc_tx 100, payload 47, fpa_cooler 220, aocs 220, prop 47 µF; heaters resistive.
- [ASSUMPTION: proposed trip rule 1.5 × Pmax / 24.0 V, rounded up to 0.05 A, floor 0.10 A].
- [ASSUMPTION: harness lengths] obc 0.15, ttc 0.25, payload/cooler 0.35, htr_bat 0.20, htr_obc 0.15, aocs 0.30, prop 0.40 m one way; 60 °C hot case; 1 % drop allocation.
- [ASSUMPTION: array side] 0.45 V Schottky; 4 contacts × 5 mΩ; SADA circuit 0.10 Ω round trip; 0.6 m AWG 26.
- [ASSUMPTION: fuse derating 0.75; battery harness 30 mΩ].
- [ASSUMPTION: POL] 300 kHz, 20 ns edges, 5 V output, 10 µF/10 mΩ input capacitor, 4.7 µH/10 µF stage, 50 Ω LISN; illustrative limit line.
- [ASSUMPTION: battery loop 20 mm × 150 mm; string return along the far panel edge, enclosing half a 209 × 342 mm panel].

## Numbers

| ID | Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|---|
| N10.1 | Trip/I_max ratios: obc, rx, tx, payload, cooler, htr_bat, htr_obc, aocs, prop | 8.00, 4.80, 2.18, 10.91, 1.60, 1.50, 1.80, 1.28, 1.17 (82 W line, 4.00 A trip; former 14 W line 1.37) | — | C | ch10_trip_levels.py; simulation.yaml eps.overcurrent; eps.yaml; aocs.yaml; prop.yaml | e.g. 0.80 A / (15 W/24 V) = 1.28 |
| N10.2 | Fault power before trip at 33.4 V (payload) | 83.5 | W | C | 2.50 × 33.4 | — |
| N10.3 | Payload trip / '150 % at 28 V' rule | 19.44 | — | C | 2.50 / (1.5 × 2.4/28) | — |
| N10.4 | Proposed trips (as Table 10.1) | 0.10 … 0.95; prop 5.15 | A | C | ch10_trip_levels.py | each ≥ 1.5 × I_max |
| N10.5 | Payload fault power, proposed | 11.7 | W | C | 0.35 × 33.4 | — |
| N10.6 | Longest inrush, configured / proposed | 9.19 / 7.73 | ms | C | C V / I | 220e-6 × 33.4/0.8 = 9.19 ms < 50 ms |
| N10.7 | Sum of worst-case line powers; current at 24 V; sum of trips | 148.0 W; 6.17 A; 12.40 A (former 14 W line: 80.0 W; 3.33 A; 9.20 A) | | C | ch10_trip_levels.py | 148.0 − 80.0 = 82 − 14 = 68 W |
| N10.8 | AWG 28/26/24/22 resistance, 20 °C | 212.9 / 133.9 / 84.2 / 53.0 | mΩ/m | C | ch10_harness.py; AWG diameter formula, ρ 1.7241e-8 | published copper tables (e.g. AWG 26 ≈ 0.134 Ω/m) agree to < 1 % |
| N10.9 | Same at 60 °C | 246.4 / 155.0 / 97.5 / 61.3 | mΩ/m | C | × (1 + 0.00393 × 40) | — |
| N10.10 | Drops per line (Table 10.2) | 3.0 … 107.8 on eight lines; prop 673.5 / 423.5 / 266.4 (AWG 28 / 26 / 24), 88.8 in three paralleled AWG 24 pairs | mV | C | ch10_harness.py | prop single pair > 240 mV allocation (S3-DR-27); 266.4 / 3 = 88.8 |
| N10.11 | Total distribution loss at worst-case currents, AWG 26 / 28; without prop (AWG 26); prop in three AWG 24 pairs | 1.559 / 2.479; 0.112; 0.303 | W | C | ch10_harness.py | 0.0888 V × 3.417 A = 0.303 W; 0.112 W is 0.17 % of 66 W |
| N10.12 | Array string at hot EOL MPP: I, V, P | 0.423 A, 37.31 V, 15.79 W | | C | ch10_harness.py with ch09_cell_model × 0.85 | — |
| N10.13 | Array losses: wire, diode, contacts, SADA | 33.3, 190.4, 3.6, 35.8 | mW | C | ch10_harness.py | diode = 0.45 × 0.423 |
| N10.14 | Bottom-up array harness efficiency; gain vs 0.95 | 0.9833; 3.5 % | | C | ch10_harness.py | — |
| N10.15 | Hard short, R0 0.32 / config 0.05 (33.6 V) | 96.0 / 420 | A | C | ch10_battery_fault.py | at 24 V: 68.6 A (proportional) |
| N10.16 | Power dissipated in battery, hard short (R0 0.32) | 2949 | W | C | I² R0 | — |
| N10.17 | Soft short (80 W + 22.9 W) currents at 33.4 / 28.8 / 24.0 V | 3.08 / 3.57 / 4.29 | A | C | ch10_battery_fault.py | < 6 A pin |
| N10.18 | Soft short: net, time 90 % → UV, then to empty after full shed | −57.2 W; 0.772 h; 1.001 h | | C | ch10_battery_fault.py | 44.2 Wh / 57.2 W = 0.772 h |
| N10.19 | Former module (14 W line): max normal battery current; fuse rating min | 3.33 A (discharge), 3.4 A (charge); 4.53 A | | C | ch10_battery_fault.py (`*_former` keys) | 5 A fuse < 6 A pin |
| N10.19a | 82 W line: max discharge; fuse rating min; next standard value | 6.17 A; 8.22 A; 10 A | | C | ch10_battery_fault.py, sum from out/ch10_trips.json; standard values [ASSUMPTION] | 10 A > 6 A pin: sizing does not close |
| N10.19b | 5 A fuse derated: carries; power at 24 V; room beside the 82 W line | 3.75 A; 90 W; 8 W | | C | ch10_battery_fault.py | other eight lines' worst cases sum to 66 W |
| N10.19c | 6 A pins at 24 V: power; room beside the 82 W line | 144 W; 62 W | | C | ch10_battery_fault.py | 62 < 66 W |
| N10.20 | Hard short / 5 A fuse; / 10 A fuse | 19.2; 9.6 | — | C | 96/5; 96/10 | — |
| N10.21 | POL: Iout, duty, fundamental | 2.64 A, 0.183, 0.913 A | | C | ch10_emc.py | 2 I D sinc(D) = 2 × 2.64 × 0.183 × 0.946 = 0.913 |
| N10.22 | Fundamental at LISN: cap only / with LC; attenuation | 59.9 / 15.7 dBµA; 44.2 dB | | C | ch10_emc.py | second-order slope above 23.2 kHz: 40 log(300/23.2) ≈ 44.5 dB |
| N10.23 | LC stage resonance | 23.2 | kHz | C | 1/(2π√(LC)) | — |
| N10.24 | Battery loop moment; string loop moment | 2.39e-3; 1.51e-2 | A m² | C | ch10_emc.py; m = I A | — |
| N10.25 | Residual dipole magnitude (aocs.yaml) | 0.0112 | A m² | C | √(0.008² + 0.005² + 0.006²) | config comment ≈ 0.011 |
| N10.26 | String loop / residual; torques at 30 µT | 1.35; 4.5e-7 vs 3.4e-7 N m | | C | ch10_emc.py | — |
| N10.27 | Eclipse-entry step I R0 | 0.26 | V | C | 0.80 × 0.32 (EXT-S3-05) | EXT-S3-05 quotes 0.26 V |
| P10.1–P10.8 | Answers | see out/ch10_problems.json | | C | ch10_problems.py | 10.8: ΔV = I t/C = 0.795e-3/220e-6 = 3.61 V; 10.4 now 6.17 A and 7.71 A (former 3.33 and 4.17 A) |
| N10.28 | Stack connector, contact current for 30 °C rise in air with 2 / 4 / 6 / 8 / 100 contacts powered | 6.3 / 4.4 / 3.9 / 3.6 / 2.3 | A | R | [SAMTEC-TC0838], read by text extraction (research pass 2026-12); not re-opened | vendor figures 2 to 3 A per pin [PUMPKIN-CSK; GS-TESTDOCK]; vacuum derating not found: to be confirmed |
| N10.29 | Illustrative link-open resistance: 4 × 510 kΩ in parallel with 4 × 1 MΩ; wheel capacitors | 84.4 kΩ; 160 nF | | C | 1/(1/127.5 + 4/1000) kΩ; 4 × 4 × 10 nF | hole-tie values R from [ISIS-ICEPS2-OS], [RL-RW-ICD], to be confirmed |
| N10.30 | Measured residual dipole of two nanosatellites, as delivered / after demagnetisation | 142, 80 / 4, 17 | mA m² | R | [INTA-ANSER], read by text extraction | configured 11.2 mA m² lies in the demagnetised range |
