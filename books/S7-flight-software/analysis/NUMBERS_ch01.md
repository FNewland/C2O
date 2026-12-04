# S7 Chapter 1 — number log

Script: `analysis/ch01_budgets.py` (run 2026-12-01; Python 3, PyYAML). Output: `analysis/ch01_budgets.json`.
Reads `sim/configs/eosat1/` and `analysis/00_baseline_check.json` (H1). Labels: C calculated from configuration,
A assumed (`[ASSUMPTION: …]`), E estimated.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Telecommands in catalogue | 220 | — | C | `commands/tc_catalog.yaml` | agrees with NUMBERS.md inventory and O1 |
| TCs per service | S2 49, S3 4, S5 2, S6 8, S8 120, S9 2, S11 6, S12 7, S13 4, S15 5, S17 1, S18 5, S19 5, S20 2 | — | C | `tc_catalog.yaml` | sum = 220 |
| Configured services / without TCs | 15 / 1 (S1) | — | C | `mcs/pus_services.yaml` | no TC service missing from configuration (script check passes) |
| S8 functions by subsystem | AOCS 24, Payload 20, TTC 20, EPS 17, OBC 15, TCS 13, Prop 11 | — | C | name-prefix grouping of S8 entries | sum = 120 |
| CPU load NOMINAL / SAFE / EMERGENCY | 35 / 25 / 55 | % | C | `obdh.yaml` `cpu_baseline_pct`; `obdh_basic.py` mode offsets 0, −10, +20 | margin to yellow 85 − 35 = 50 points = NUMBERS H5b |
| CPU load at +3σ, by mode | 41 / 31 / 61 | % | C | model noise σ = 2 points (`obdh_basic.py`) | — |
| CPU margin at +3σ, by mode | 59 / 69 / 39 | % | C | E-9 policy [ASSUMPTION: 50/25/10 % at PDR/CDR/launch] | EMERGENCY fails PDR step (S7-DR-02) |
| RAM consumers total | 4 227 968 (4.03 MiB) | octet | C + A | Table 1.6; stored-TC slot 1025 octets = 1017 (CCSDS 232.0-B-4 max TC packet in a 1024-octet frame) + 8 [ASSUMPTION]; kernel 2 MiB, 12 × 32 KiB stacks, 64-octet S12/S5 records, 16-octet parameter entries, 64-frame TM queue, 16-frame TC buffer [ASSUMPTIONS] | calculated part alone (stored-TC tables) = 820 000 octets; with all assumed items doubled 2.55 % of RAM |
| RAM used / margin | 1.58 / 98.42 | % of 256 MiB | C + A | — | assumed share of total 62.0 % |
| Kernel growth factor to reach 50 % PDR limit | 63.0 | — | C + A | (0.5 × 256 MiB − non-kernel) / 2 MiB | — |
| Non-volatile total | 14 548 992 (13.88 MiB) | octet | C | `memory_map.yaml` app_a, app_b, config; `pus_services.yaml` s15 capacity_bytes | stores alone 12.75 MiB |
| NV share of flash | 0.677 (0.727 if 2 × 10⁹ octets) | % | C | 2 GiB (`manual/04_obdh.md` §2.1 "2 GB") | both readings stated |
| Boot PROM | 128 | KiB | C | `boot_rom` + `boot_backup` | — |
| HK generation, all SIDs | 1755.4 | bit/s | C | = NUMBERS H1a | route 2: Σ 8 L/T recomputed = 1755.4; baseline script TMBuilder route = 1755.4 |
| Channel rate / overhead factor | 2021.8 / 1.1518 | bit/s / — | C | (1115/1107)(255/223) | = H1c |
| Duty SAFE / LOW / HIGH | 202.2 / 12.64 / 1.58 | % | C | rungs 1/16/128 kbit/s (`ttc.yaml`) | HIGH = LOW / 8 |
| Boot set generation / channel / SAFE duty | 847.7 / 976.4 / 97.6 | bit/s, bit/s, % | C | SIDs 1, 11 (`simulation.yaml`) | = H1b |
| SID 1 share of total | 47.9 | % | C | 840 / 1755.4 | — |
| P1.3: SID 2 at 1 s | 2673.4 / 3079.1 / 19.24 | bit/s, bit/s, % LOW | C | SID 2 153 octets | difference = 153 × 8 × (1 − 1/4) = 918 bit/s added |
| P1.4: spare generation at SAFE with boot set | 20.5 | bit/s | C | (1000 − 976.4)/1.1518 | only SID 3 (6.67 bit/s) fits; duty then 98.4 % |
| S7-DR-01: manual §5 rates | 2048 / 102.4 / 5.12 | bit/s | C | 256 B @1 Hz, 128 B @0.1 Hz, 64 B @0.01 Hz | config beacon SID 11: 29 octets / 30 s = 7.73 bit/s; NOMINAL +16.7 % vs config |
| P1.6: max NOMINAL baseline for EMERGENCY to meet PDR | 24 | % | C | 100 − 50 − 20 − 3 × 2 | — |
| P1.7: stored-command slots / saving | 800 / 762 400 (18.0 % of RAM total) | — / octet | C | 256 + 512 + 32 slots; 1025 vs 72 octets | 800 × 1025 = 820 000 = stored-TC total above |
| Full-image upload | 1282 s; 2.25 passes of 570 s | s | C | = NUMBERS H4c (not recomputed here); pass length corrected in review from the 514 s `ttc.yaml` comment to the 570 s propagator value (Ch. 10, 11) | 1282/570 = 2.249 |
