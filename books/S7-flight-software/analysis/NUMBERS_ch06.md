# S7 Chapter 6 — Number log (PUS-C commanding, telemetry and the database)

Script: `analysis/ch06_pus_core.py` (run 2026-12-01; flies `smo_simulator.engine.SimulationEngine` as a
reference model; PyYAML; xml.etree). Output: `analysis/ch06_pus_core.json`.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 6-1 | Catalogue: TCs / S8 / S2 on-off devices | 220 / 120 / 48 | — | C | `tc_catalog.yaml` | XTCE MetaCommands = 220 |
| 6-2 | WE6.1(a) reports | TM[1,1] 21, TM[1,3] 19, TM[1,8] 69 (code 0x0007), TM[5,2] 118 (0x030B) | octets | C | engine, phase 6, app, ttc_tx on, beacon off, antenna stowed | Code reading `ttc_basic._tier_refusal`; power-gate variant gives TM[1,2] 0x0004 |
| 6-3 | WE6.1(b) corrupted CRC | accepted (TM[1,1], [1,3], [1,7]) | — | C | last CRC octet inverted | Code reading: `crc_valid` never read on the TC path (S7-DR-61) |
| 6-4 | WE6.1(c) foreign APID 0x03F | accepted | — | C | | Code reading: no APID gate |
| 6-5 | S1 nominal octets per TC | 61 | octets | C | 21+19+21 | |
| 6-6 | S1 failure octets: no notice / WE6.1 / max | 23 / 69 / 184 | octets | C | notice ≤ 160 (FAILURE_REASON_MAX_BYTES) | 6+9+6+1+160+2 |
| 6-7 | Event max octets | 145 | octets | C | aux ≤ 120 | 6+9+2+1+4+1+120+2 |
| 6-8 | Failure codes shared | 50 | — | C | `pus_services.FAILURE_CODES` | — |
| 6-9 | Refusal + event at SAFE | 1.50 raw / 1.73 coded | s | C | 69+118 octets | ×1.1596 (ch05) |
| 6-10 | Request id example TM[1,1] / TM[1,3] | 0x0000402A / 0x002A | — | C | seq 42, APID 1 | (1≪14)|42 = 0x402A (S7-DR-63) |
| 6-11 | SID 2: params, octets now → new, saved | 76; 134→115 param, 153→134 packet; 19 octets, 38.0 bit/s, 2.16 % of HK | | C, A (sub-mode <16) | `hk_structures.yaml`, `parameters.yaml`, 10 AOCS modes | TMBuilder builds 153 octets |
| 6-12 | Gyro-bias S12 limits vs SID 2 range | ±0.5 vs −0.32768…+0.32767 | deg/s | C | int16, scale 100 000 | Range = 32767/1e5 (S7-DR-64) |
| 6-13 | XTCE: parameters 471 vs 458; HK containers for SIDs 1–6, 12; missing 7, 8, 9, 11 | — | — | C | `xtce/eosat1.xml` | All 458 YAML params present (S7-DR-65) |
| 6-14 | Problem 6.3: 64-octet beacon params; booleans | 45; 280 | octets; — | C | 19-octet overhead; SID 11 present 10 octets | |
| 6-15 | Problem 6.8 octets; SAFE time | 229; 1.83 s | | C | 21+19+71+118 | |
