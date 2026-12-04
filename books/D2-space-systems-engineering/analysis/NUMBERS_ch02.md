# NUMBERS — Chapter 2 (Requirements Engineering and Traceability after SRR)

Scripts (run 2026-12-01): `analysis/ch02_requirements_metrics.py` (seed set, metrics, traces, volatility, D2-DR-01, problem
answers), `analysis/ch02_power_allocation.py` (worked example 2B; runs `sim/tools/power_budget.py --profile nominal_imaging
--report json` as a separate process), `analysis/ch02_dv_trace.py` (worked example 2C; perturbs a temporary copy of the
configuration). Config read through `c2o_core.eosat1` (tool T0) with provenance (file, key, git blob SHA). O1 numbers.json
commit 2373ae0. Labels: K config, C calculated, A assumption.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 2.1 | Seed set size: total; MR / SR / SSR / IR / OR | 47; 6 / 15 / 16 / 6 / 4 | — | A | X-04 extended (EXTENSIONS_ch02 E2-2) | — |
| 2.2 | Upward coverage C_up; orphan | 97.6 %; SSR-TCS-002 | — | C | parent graph | 40/41 by hand |
| 2.3 | Downward coverage C_down; childless | 90.5 %; SR-PWR-002, SR-EOL-001 | — | C | child graph | 19/21 by hand |
| 2.4 | Verification-method coverage C_ver; missing | 97.9 %; IR-AOCS-001 | — | C | — | 46/47 by hand |
| 2.5 | Quality findings (ECSS-E-ST-10-06C §8.3.3 terms + 4 structural rules) | 9 requirements (6 defects, 3 false positives) | — | C | quality() | dispositions by reading (Table 2.1) |
| 2.6 | Method assignments SR-A / SR-T / SSR-T / OR-D | 12 / 8 / 12 / 3 | — | C | matrix | — |
| 2.7 | TBD/TBC at SRR (TBD, TBC); open at SRR / PDR / CDR | 9 (5, 4); 9 / 5 / 2 | — | A→C | closure review per item | burn-down monotone; 2 open at CDR = SR-STR-001, SSR-STR-001 |
| 2.8 | Traces: with a trace / automatic / pass / fail | 40 / 33 / 32 / 1 (SR-MASS-001) | — | C | c2o_core reader | SR-MASS-001 fail = X-02 (12.40 > 12.00 kg) |
| 2.9 | GSD; swath (513 km) | 33.39 m; 273.5 km | — | C | payload.yaml pitch, focal length, pixels; mission.yaml altitude | payload.yaml comment 33.4 m / 273 km |
| 2.10 | Image dump time 4 MiB at 128 kbit/s | 262.1 | s | C | payload.yaml, ttc.yaml | O1 log 262.1 s |
| 2.11 | Images stored (20000 MB / 4.0 MB) | 5000 | — | C | payload.yaml | payload.yaml comment ~5000 |
| 2.12 | Pointing 3σ in NOMINAL | 0.060 | deg | C | aocs.yaml control.modes.NOMINAL 0.020° 1σ | — |
| 2.13 | Impact sets: MR-002 / SR-PWR-001 | 3 / 8 requirements | — | C | descendants | MR-002 misses SR-EOL-001 and SR-PL-001 changed by X-10(a) (taught) |
| 2.14 | 2B nominal-imaging lines (W): AOCS / OBC / TX / cooler / imager / RX | 9.38 / 6.00 / 3.60 / 3.41 / 2.60 / 1.50 | W | K (tool) | power_budget.py worst beta day 345 | sum 26.49 vs tool load 26.47 (0.013 W tool averaging) |
| 2.15 | MEV sum; weighted maturity | 29.18 W; 10.2 % | — | C | categories A/C/D (X-03 logic), ESA 5/10/20 % | bounded by all-A 27.8 W and all-D 31.8 W |
| 2.16 | ESA required generation (MEV × 1.20); excess vs 45.1 W | 35.0; 10.1 | W | C | ESA 20 % system margin | = NUMBERS.md 2.5 (35.0 W, assumed 10 % mean maturity) |
| 2.17 | Margin vs capability on CBE / on MEV | 41.2 / 35.3 | % | C | 45.1, 26.5 (reported) | 41.2 = NUMBERS.md 2.3 |
| 2.18 | Allocation ceiling gen/1.20; reserve; allocations sum; held by system | 37.6; 8.4; 33.4; 4.2 | W | C | half reserve distributed pro rata [ASSUMPTION: split rule] | 33.4 + 4.2 = 37.6 (printed check) |
| 2.19 | Unit allocations AOCS / OBC / TX / cooler / imager / RX | 11.80 / 7.20 / 4.32 / 4.68 / 3.56 / 1.80 | W | C | 2.18 rule | sum 33.4 |
| 2.20 | SR-DV-001 live: ΔV; margin | 66.9; +2.8 | m/s | C | prop.yaml (blob 0bd867d547) | = NUMBERS.md 3.1/3.4 |
| 2.21 | SR-DV-001 with m_p = 0.380 kg in temp copy: ΔV; margin | 63.6; −0.5 | m/s | C | perturbed copy (blob f51e0d81b0) | linear sensitivity 164 m/s/kg × 0.020 kg = 3.3 m/s = 66.9 − 63.6 |
| 2.22 | Propellant for exactly 64.1 m/s | 0.3831 | kg | C | inverted rocket equation | lies between 0.380 (fail) and 0.400 (pass) |
| 2.23 | Volatility (events / 47): Phase B / C / D / total | 12.8 / 4.3 / 8.5 / 25.5 % (6 / 2 / 4 / 12 events) | — | C | X-10 dated per E2-1 | 6+2+4 = 12 |
| 2.24 | D2-DR-01 raw frame; ratio to image_size_mb | 100.7 MB; 25.2 | — | C | 8192 × 4 × 12 bit × 2048 lines (comment) | payload.yaml comment 100.7 MB |
| 2.25 | D2-DR-01 dump time at HIGH for compression 1 / 1.5 / 4 | 6291 / 4194 / 1573 s = 14.0 / 9.3 / 3.5 mean passes (449 s) | — | C | 128 kbit/s; mean pass 449 s (power_budget.py contact statistics) | 100.7e6 × 8 / 128000 = 6294 s by hand (decimal MB) |
| 2.26 | D2-DR-01 frame fraction fitting one mean pass (60 s overhead, compression 4) | 24.7 | % | C | — | — |
| P2.2 | Pointing remainder; two / three equal shares | 0.080; 0.0566 / 0.0462 | deg | C | RSS | 0.0566 × √2 = 0.080 |
| P2.3 | C_up; C_ver for 120 reqs, 10 MR, 6 orphans, 9 no method | 94.5; 92.5 | % | C | — | 104/110; 111/120 |
| P2.5 | Images per mean pass, 60 s / 120 s overhead; time left | 1 (127 s); 1 (67 s) | — | C | 449 s, 262.1 s | — |
| P2.7 | Volatility (12+3+2)/180 | 9.4 | % | C | — | — |
| P2.8 | SR-DV-001 failure threshold | 0.3831 | kg | C | = 2.22 | — |
