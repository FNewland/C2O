# NUMBERS — Chapter 1 (From Feasibility to Disposal: the Systems Engineering Lifecycle)

Script: `analysis/ch01_schedule.py` (run 2026-12-01, `python3 ch01_schedule.py`). Inputs: `analysis/d2_extensions.yaml`
(milestones X-07, ΔV lines, Isp, EOSAT-1 margin rule), `sim/configs/eosat1/orbit.yaml` (`t0_epoch`), `subsystems/prop.yaml`
(masses), STECKLEIN-2004 cost factors (abstract). Month = 30.4375 d. Labels: K config, C calculated, A assumption.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 1.1 | T0 | 2026-08-20 | date | K | orbit.yaml `t0_epoch` | script asserts X-07 launch date = config epoch |
| 1.2 | Review intervals KO→SRR→PDR→CDR→QR→AR→ORR→FRR→LRR→T0→CRR→ELR→MCR | 70 / 119 / 245 / 308 / 112 / 42 / 35 / 22 / 2 / 28 / 704 / 56 | d | A→C | X-07 [ASSUMPTION] | sum KO→T0 = 955 d = total (asserted); milestone order asserted |
| 1.3 | Same in months | 2.3 / 3.9 / 8.0 / 10.1 / 3.7 / 1.4 / 1.1 / 0.7 / 0.1 / 0.9 / 23.1 / 1.8 | months | C | 1.2 | 8.0 and 10.1 equal NUMBERS.md 6.2 |
| 1.4 | ECSS phase durations B / C / D / E / F (boundary at closing review) | 6.2 / 8.0 / 15.2 / 26.0 / 1.8 | months | C | ECSS-M-ST-10C §4.4.3 placement | B+C+D = 29.4 months; KO→T0 31.4 = NUMBERS.md 6.1 |
| 1.5 | Phase share of B+C+D: B / C / D | 21 / 27 / 52 | % | C | 1.4 | sums to 100 % |
| 1.6 | KO→T0; SRR→T0 | 31.4; 29.1 | months | C | 1.2 | 31.4 = NUMBERS.md 6.1 |
| 1.7 | Phase E before launch (ORR→T0); T0→CRR; T0→ELR | 1.9 months; 28 d; 2.00 yr | — | C | 1.2 | ELR = end of prop.yaml 2-yr active phase (NUMBERS.md 6.3); CRR inside O1 Table 12.2 except worst case 31 d (see Ch 9 D2-DR-09) |
| 1.8 | Base effort to add disposal requirement at SRR | 3 | person-weeks | A | [ASSUMPTION] | — |
| 1.9 | Disposal change effort by phase: design / build / I&T / operations | 9–24 / 21–48 / 63–234 / 87–4500 | person-weeks | C | 1.8 × STECKLEIN factors 3–8, 7–16, 21–78, 29–1500 | limiting case: requirements phase factor 1 gives 3 |
| 1.10 | ΔV capability (mean Isp 208 s) | 66.9 | m/s | C | prop.yaml masses | = NUMBERS.md 3.1 |
| 1.11 | Required ΔV without / with disposal line (EOSAT-1 rule) | 24.5 / 64.1 | m/s | C | d2_extensions dv_lines; 5 % + 10 % | 64.1 = prop.yaml TOTAL REQUIRED |
| 1.12 | ΔV margin without / with disposal | +42.4 / +2.8 | m/s | C | 1.10, 1.11 | identity 42.4 − 2.8 = 34.3 × 1.05 × 1.10 = 39.6 (asserted) |
| 1.13 | Disposal line with margins; share of prior margin consumed | 39.6; 93 | m/s; % | C | — | — |
| 1.14 | Propellant for 64.1 m/s at 208 s, 12.0 kg dry | 0.383 | kg | C | rocket equation inverted | < 0.400 kg loaded; ch02_dv_trace.py gives 0.3831 |
| P1.3 | Three late changes, 1 pw base: ranges; geometric means | 3–8, 21–78, 29–1500; 5, 40, 209 | person-weeks | C | STECKLEIN | — |
| P1.4 | 9-month CDR slip: days; new CDR; rigid T0; Phase D compression with T0 fixed | 274 d; 2025-12-16; 2027-05-21; 462→188 d (59 %) | — | C | X-07 | 188 = 462 − 274 |
