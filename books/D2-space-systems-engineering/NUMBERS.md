# D2 number log — Space Systems Engineering Through the Lifecycle

Every computed or assumed number the volume rests on. Produced by `analysis/00_baseline_check.py`
(run 2026-12-01, rerun 2026-12-04 on the iodine propulsion baseline, `python3 00_baseline_check.py --json baseline_results.json`) from the EOSAT-1
configuration at O1 number-log commit **2373ae0** (`books/O1-spacecraft-mission-operations/numbers.json`)
and the proposed extensions in `analysis/d2_extensions.yaml` (argued in `EOSAT1_EXTENSIONS.md`).
Labels: **C** calculated, **E** estimated (basis given), **A** `[ASSUMPTION: …]`, **K** read from config.

## H1 — Mass budget through the lifecycle

Rerun 2026-12-04 on the iodine propulsion baseline (`prop.yaml` after commit 5cc6af0). The former values (LMP-103S
module) are given in brackets where they moved.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 1.1 | Dry mass (prop.yaml `sc_dry_mass_kg` = aocs.yaml `mass_properties.mass_kg`) | 12.00 | kg | K | config | asserted equal in script |
| 1.2 | Sum of the tcs.yaml network node masses (structure 3.20, panels 1.49, wings 2.14, OBC 0.35, battery 0.60, TT&C 0.30, payload 1.10, AOCS 0.90, propulsion unit dry 0.822) | 10.90 [11.23] | kg | C | tcs.yaml `network.nodes`; battery from its capacitance; propulsion unit = brochure wet 1.2 kg − 0.378 kg iodine (THRUSTME-NPT30, d2_extensions.yaml `prop_unit_wet_mass_kg`) | battery 0.5×900+0.1×896 = 539.6 J/K vs 540; propulsion from tcs.yaml capacitances (600 + 200 − 0.378×145)/896 = 0.832 kg, within 0.01 kg |
| 1.3 | Unallocated dry mass (1.1 − 1.2) | 1.10 (9.1 %) [0.77] | kg | C | — | 0.77 kg node gap + 0.33 kg saved by the iodine unit (1.15 → 0.82 kg), which prop.yaml holds as margin (series baseline) |
| 1.4 | Equipment maturity allowance over CBE, Phase A/B categories | 10.4 [10.1] | % | C | categories in d2_extensions.yaml [ASSUMPTION: unit categories per X-03]; 5/10/20 % ESA SRE-PA/2011.097 | bounded by all-A (5 %) and all-D (20 %) limiting cases |
| 1.5 | Phase A wet mass incl. 20 % system margin and 2 % propellant residual | 16.29 [16.27] | kg | C | D1 Table 8.4; SRE-PA residual 2 % | — |
| 1.6 | Phase B (PDR) wet mass, 10 % system margin | 14.96 [14.95] | kg | C | as 1.5 | — |
| 1.7 | Phase C (CDR) wet mass, 5 % system margin, payload/AOCS/prop matured | 14.09 [14.06] | kg | C | as 1.5 | — |
| 1.8 | Phase D wet mass (measured, 0 % system margin, 2 % residual) | 12.39 [12.41] | kg | C | — | hand: 12.00 + 0.378×1.02 = 12.386 kg |
| 1.9 | Margin against CDS Rev 14.1 6U typical maximum 12.00 kg, Phases A/B/C/D | −35.7 / −24.7 / −17.4 / −3.2 [−35.6 / −24.6 / −17.2 / −3.4] | % | C | CDS Rev 14.1 Table 1 | bare wet mass 12.378 kg exceeds 12.00 kg by 0.378 kg before any margin; all-A 0 %-system limiting case 12.986 kg = 1.05×12.0+0.3856 by hand |
| 1.10 | Allocation needed for zero margin at PDR | 14.96 [14.95] | kg | C | = 1.6 | the allocation is a dispenser/launcher figure owned by V2 (X-02) |

**Reading.** As configured, EOSAT-1 (12.378 kg wet) does not fit the CDS 6U "typical maximum" of 12.00 kg,
which CDS §2.2.10.1 allows to be exceeded only by mission-specific agreement. Under the D1 margin schedule the
allocation would have had to be about 15 kg at PDR. D2 uses this as its configuration-control and waiver case
(Chapters 6, 8 and 10), and asks the editor to rule on the allocation (open question Q1). The lighter iodine unit
raises the predicted masses slightly, because its saving moves from a category-C item to the category-D
unallocated line.

## H2 — Power margin at end of life

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 2.1 | EOL orbit-average generation, worst-beta day (β = −31.2°) | 45.1 | W | K (tool) | O1 numbers.json ← `sim/tools/power_budget.py --profile all` | analytic lower bound from tracked wings only: K_EOL × 0.24 m² × cos 31.2° × (1−0.351) = 35.6 W; body cells add the rest |
| 2.2 | Orbit-average load, nominal operations with imaging | 26.5 | W | K (tool) | same | — |
| 2.3 | Power margin against EOL capability (2.1−2.2)/2.1 | 41.2 | % | C | — | exceeds GSFC-STD-1000 Rev I Table 1.06-1 thresholds 25/20/15/10/5 % (pre-A…D) at every phase |
| 2.4 | Power margin over load (2.1−2.2)/2.2 | 70.2 | % | C | — | matches tool's margin ratio 1.70 |
| 2.5 | ESA rule: required EOL generation = load × 1.10 (mean maturity) × 1.20 (system) | 35.0 | W | C | [ASSUMPTION: load-weighted mean maturity 10 %]; SRE-PA/2011.097 | 35.0 < 45.1 W, closes |
| 2.6 | Continuous imaging, worst beta: margin against capability | −2.2 | % | C | tool: gen 45.1 / load 46.1 W | tool reports 12 load-shed events; the operating rule (duty ≤ 77.9 %) is the verification closure |
| 2.7 | Array constant K, BOL / EOL (3 yr linear ageing 0.9175) | 291.2 / 267.2 | W/m² | C | eps.yaml loss stack | eps.yaml comment quotes 292 / 267.9 (rounding of ageing and temperature factors) |

## H3 — Delta-V budget under two margin philosophies, and the thruster's life budget

Iodine thruster (prop.yaml since 2026-12-04): 0.378 kg iodine, Isp 1165 s, 0.80 mN; ΔV lines as flown in 20-min
arcs (eccentricity 1.50/0.928 = 1.62, disposal 34.32/0.964 = 35.60 m/s). Former values in brackets.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 3.1 | Capability, rocket equation, Isp 1165 s | 354.3 [66.9 at 208 s] | m/s | C | prop.yaml `isp_s`, masses | series expansion agrees to 0.01 m/s (ch13); numerical integration 354.3 (review_independent_checks) |
| 3.2 | Deterministic requirement (calculated 40.20 + maintenance 16.73) | 56.93 [55.5] | m/s | K | prop.yaml dV budget comment | disposal 34.32 m/s re-derived by vis-viva; /0.964 = 35.60 |
| 3.3 | Required, EOSAT-1 rule (+5 % Phase C, +10 % operations reserve) | 65.75 [64.1] | m/s | C | prop.yaml | prop.yaml TOTAL REQUIRED 65.76 sums the rounded margins (56.93 + 2.85 + 5.98) |
| 3.4 | Margin under EOSAT-1 rule | +288.6 (+439 %) [+2.8] | m/s | C | — | — |
| 3.5 | Required, ESA SRE-PA rule (5 % on calculated, 100 % on orbit maintenance) | 75.67 [74.0] | m/s | C | SRE-PA/2011.097 | 40.20×1.05 + 16.73×2 = 42.21 + 33.46 by hand |
| 3.6 | Margin under ESA rule | +278.7 [−7.2] | m/s | C | — | — |
| 3.7 | ΔV per 20-min arc at N1 | 0.0776 | m/s | C | 0.80 mN × 1200 s / 12.378 kg | design note §3.4 |
| 3.8 | Starts for 65.75 m/s (one per arc) | 848 (7.8 × the 109 qualified) | — | C | 3.3 / 3.7; RAFALSKYI-2021 (109 cycles) | variable-mass arc simulation gives 848 ± 3 (review_independent_checks) |
| 3.9 | Firing time; total impulse | 283 h (18.8 % of 1500 h); 814 N·s (14.8 % of 5500 N·s) | h; N·s | C | m0 × Δv / F; m0 × Δv | impulse from propellant used × ve: 812 N·s (0.3 % lower, mass decreases) |
| 3.10 | Power ratio, one arc per orbit, EOL worst β | 1.15 (45.1 / 39.2 W) against 1.10 | — | K (sim) | design note §11.1 (`sim/tools/power_budget.py`, manoeuvre profile) | — |

## H4 — Cost

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 4.1 | D1 illustrative mass-CER hardware total at EOSAT-1 masses (7 subsystems) | 6 573 [6 672] | kCAD | C | D1 §16.1.3 coefficients (not fitted to data, per D1) | — |
| 4.2 | D2 bottom-up for the same 7 lines | 924 | kCAD | A | [ASSUMPTION: scaled from D1 §16.1.6 lines; X-06] | — |
| 4.3 | CER / bottom-up ratio | 7.1 [7.2] | — | C | — | same order as D1 §16.1.5 ratios 6–37 at 3U masses |
| 4.4 | Bottom-up hardware / total incl. launch, ground and 2-yr operations | 944 / 2 108 | kCAD | A | X-06 | line sum checked in script |
| 4.5 | Monte Carlo P50 / P70 / P80 (200 000 draws, independent elements, D1 §16.4.1 distributions) | 2 126 / 2 209 / 2 261 | kCAD | C | seed 20261201 | moment method (normal approx.): mean 2 132, σ 158 → P80 ≈ 2 265 kCAD, within 0.2 % |
| 4.6 | Point estimate percentile; P80/P50 | P45; 1.064 | — | C | — | D1 found P47 and 1.06 for EOSat-3U, same structure |

## H5 — Earned value (teaching data set)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 5.1 | BAC (Phase B–D development lines, excl. launch, ground, ops) | 1 256 | kCAD | A | X-06 | — |
| 5.2 | PV / EV / AC at month 15 of 31 | 691 / 603 / 703 | kCAD | A | [ASSUMPTION: 55 % / 48 % / 56 % of BAC] | — |
| 5.3 | CPI / SPI | 0.857 / 0.873 | — | C | — | — |
| 5.4 | EAC = BAC/CPI; AC+(BAC−EV); AC+(BAC−EV)/(CPI·SPI) | 1 465 / 1 356 / 1 576 | kCAD | C | NASA EVM Handbook formulas | identity AC+(BAC−EV)/CPI = BAC/CPI = 1 465 holds |
| 5.5 | TCPI to BAC | 1.182 | — | C | — | hand: (1 256−603)/(1 256−703) = 653/553 = 1.181; the remaining work would need 38 % better efficiency than the CPI achieved |
| 5.6 | Time-based schedule estimate 31/SPI | 35.5 | months | C | — | implies T0 slip ≈ 4.5 months if no action |

## H6 — Review schedule

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 6.1 | Phase B kick-off to T0 | 31.4 | months | A | [ASSUMPTION: milestone dates X-07]; T0 = orbit.yaml `t0_epoch` 2026-08-20 | script asserts T0 equals config and milestones are ordered |
| 6.2 | PDR→CDR / CDR→QR | 8.0 / 10.1 | months | A | X-07 | — |
| 6.3 | T0 to ELR | 2.00 | years | C | ELR at end of prop.yaml 2-year active phase | EPS sized for 3 yr (eps.yaml) — 1 yr design-life margin (X-08) |

---

# Iodine propulsion revision, 2026-12-04

All scripts rerun on 2026-12-04 after `prop.yaml` moved to the iodine thruster. The table lists every chapter
number that moved, with its script; where a row of the chapter logs below disagrees with this table, this table
holds. Numbers that describe the former module on purpose (Chapters 1, 3, 6 history; Chapter 12 §12.6.2) keep
their former values, computed from `analysis/_former_prop.py`.

| Ch | Quantity | Former | Now | Script |
|---|---|---|---|---|
| 1 | Disposal line on the iodine baseline: with margins; share of margin; starts | — | 41.1 m/s; 12.5 % of 329.7 m/s; 459 of 848 (54 %) | ch01_schedule.py 1B |
| 2 | Traces: pass / fail | 32 / SR-MASS-001 | 31 / SR-MASS-001, SSR-PROP-001 (D2-DR-20) | ch02_requirements_metrics.py |
| 2 | Volatility Phase D; Phases B–D | 4 events, 8.5 %; 12, 25.5 % | 5 events, 10.6 %; 13, 27.7 % | ch02_requirements_metrics.py 2D |
| 2 | Propellant at which SR-DV-001 just fails (P2.8) | 0.3831 kg | 0.0693 kg | ch02_requirements_metrics.py |
| 3 | Equipment allowance × system margin at PDR | 21.1 % | 21.5 % | 00_baseline_check.py |
| 3 | D2-DR-02 on the iodine baseline: EOSAT-1 / ESA rule; break-even maintenance margin | +2.8 / −7.2 m/s; 57 % | +288.6 / +278.7 m/s; 1766 % | ch03_tailoring.py dr22() |
| 4 | SysML roll-up: wet mass; unallocated part; prop part | 12.40; 0.77; 1.15 kg | 12.38; 1.10; 0.82 kg | ch04_sysml_rollup.py |
| 5 | Wet mass excess over CDS; ∂Δv/∂mp | 0.40 kg (3.3 %); 164.5 m/s per kg | 0.378 kg (3.2 %); 923.0 m/s per kg | ch05_interfaces.py 5C |
| 5 | P5.6 impulse of one firing; lbf·s; true/modelled Δv | 10.56 N·s; 2.374; 852/191 mm/s (0.33 N, 32 s) | 0.960 N·s; 0.2158; 77.6/17.4 mm/s (0.80 mN, 1200 s) | ch05_interfaces.py |
| 5 | ICD rows IF-EPS-PROP-01, IF-PROP-AOCS-01, IF-TCS-PROP-01 | catbed 12 W, valves 2 W; 1.65 mN m; catbed ≥ 180 °C | 60 + 20 + 2 W, 82 W rating, 4.0 A trip; 4.0 µN m; reservoir 80–110 °C | ch05_interfaces.py N2 |
| 6 | State S6 (ECR-006): ΔV required, margin | — | 65.75 m/s, +288.6 m/s | ch06_change_impact.py |
| 6 | Iodine split at 213 mg/arc: active, disposal, residual, left | — | 58.6 g (275 arcs), 97.8 g (459), 19 g, 202.6 g | ch06_change_impact.py |
| 6 | 6B node sum; unallocated; structure if remainder | 11.23; 0.77; 3.97 kg | 10.90; 1.10; 4.30 kg | ch06_change_impact.py 6B |
| 6 | Configuration digest; "ruling" count | 6cf555907ed3; 26 | ed672bcb669c; 25 | ch06_change_impact.py 6D |
| 6 | P6.2 wet after +0.2 kg imager at CDR; P6.7 sum, weighed | 14.294 kg, −19.1 %; 11.96, 12.06 kg | 14.323 kg, −19.4 %; 11.64, 11.74 kg [ASSUMPTION: problem data] | ch06_change_impact.py |
| 7 | Table 7.3/7.4 rows; compound allowance A/B/C; all-A/all-D; +10 % allocation at CDR | see H1 | 32.5/21.5/14.2 %; 15.506/17.666 kg; 15.66 kg | ch07_margins.py 7A |
| 7 | Capability with the 19 g residual unusable; iodine for 65.75 m/s | 65.5 m/s (2 %) | 336.3 m/s; 69.3 g | ch07_margins.py 7C |
| 7 | Drag 1.5 ×: required, margin; zero-margin drag factor | 72.8, −5.9 m/s; 1.16 | 74.48, +279.8 m/s; 17.5 | ch07_margins.py 7C |
| 7 | Starts per line (drag/ecc/biasing/CAM/commissioning/disposal) | — | 195/21/39/6/13/459 | ch07_margins.py 7C |
| 7 | Start reserve reached at drag factor; reserve 1.1 × 459 | — | 1.38; 505 against 500 | ch07_margins.py 7C |
| 7 | Margin history QR/AR (ΔV) | +2.8 m/s | +288.6 m/s (S6) | ch07_margins.py 7D |
| 8 | Disposal trade scores (propulsive / sail); lead; smallest lead; flip weight | 3.05 / 3.60; 0.55; 0.375; 0.297 | 3.00 / 3.60; 0.60; 0.423; 0.304 | ch08_disposal_trade.py 8B |
| 8 | P8.3 propulsive scores (operations / launch / regulator) | 2.65 / 3.65 / 2.85 | 2.45 / 3.60 / 2.80 | ch08_disposal_trade.py |
| 8 | TPM MEV wet SRR/PDR, CDR/QR, AR; ΔV TPM QR/AR; ΔV alarm | 13.63, 13.41, 12.41; +2.8 WATCH; 3.2 | 13.64, 13.44, 12.39; +288.6 OK; 3.3 | ch08_disposal_trade.py 8C |
| 9 | PDR pack: mass, ΔV margins | −24.6 %, +2.8/−7.2 m/s | −24.7 %, +288.6/+278.7 m/s | ch09_reviews.py 9A |
| 9 | P9.5 CDR margin; P9.8 ELR margins | 5.9 %; +3, +6.7 m/s | 5.7 %; +220 m/s, +58 starts over reserve, +99 over the campaign | ch09_reviews.py |
| 10 | R-02 margins design / ram-face / 1.5 × drag (ΔV) | +2.78 / −0.38 / −5.94 m/s | +288.57 / +285.41 / +279.85 m/s | ch10_risk_reserve.py |
| 10 | R-02 spare starts design / ram-face / 1.5 × | — | +75 / +39 / −23; reserve reached at 1.38 × | ch10_risk_reserve.py |
| 10 | P10.2 trigger | 8.75 m/s/yr (1.16 ×) | 10.4 m/s/yr (1.38 ×) | ch10_risk_reserve.py |
| 10 | Table 10.5 ΔV margins A1/A2/A3; wet masses; P10.5 wet | +2.8/+42.4/+42.4; 12.40/12.70/12.40; 12.90 | +288.6/+329.7/+329.7; 12.38/12.68/12.38; 12.88 kg | ch10_risk_reserve.py 10C |
| 11 | CER propulsion line; total; ratio | 1.15 kg, 444 kCAD, 2.2; 6 672; 7.2 | 0.82 kg, 345 kCAD, 1.7; 6 573; 7.1 | ch11_cpm.py |
| 12 | Iodine TRA: impulse used/rated; per wet kg; starts and hours against qualification | — | 814/5500 N·s; 678/4583 N·s/kg; 7.8 × cycles, 2.4 × hours | ch12_readiness.py 12C |
| 13 | SR-DV-001 closure; limiting case | 66.9 vs 64.1 m/s; EOL 63.0 | 354.3 vs 65.76 m/s; 336.3 above residual | ch13_verification.py 13E |
| 14 | ELR: ΔV remaining; hours; starts; margin over reserve; break points ΔV/h/starts | 45.7 m/s; —; —; 7.7 m/s; 1.51 (1.44) | 333.0 m/s; 1408 h; 575; +75 starts; 20.4 / 20.1 / 1.38 | ch14_operations_eol.py 14B |
| 14 | Starts at ELR at 1.5 × drag; reserve over disposal (ΔV / starts) | 38.1 m/s; 10.8 % | 477; 12.4 % / 8.9 % | ch14_operations_eol.py 14B |
| 14 | Iodine left: rocket equation; with simulator losses | 67 g (44 g blowdown) | 316 g; 203 g | ch14_operations_eol.py 14C |
| 14 | Decommissioning; notice; notice before ELR; report due; MCR before report | 2028-09-18; 2028-03-18; 156 d; 2028-11-17; 32 d | 2028-09-25 [ASSUMPTION: ELR + 35 d]; 2028-03-25; 149 d; 2028-11-24; 39 d | ch14_operations_eol.py 14A |
| 14 | P14.3; P14.4; P14.8 | 37.9 m/s, 5.9 m/s; 1.0 yr; 30.1 m/s, 492.3 km | 613 starts, 113 spare; 0.77 yr; 30.1, 31.2 m/s, 492.3 km | ch14_operations_eol.py |
| 16 | Unit audit: total, ids, non-id, unit, unknown | 614, 156, 458, 300, 57 | 623, 157, 466, 307, 58 | ch16_lessons.py |

# Chapter number logs (merged 2026-12-01)

The per-chapter number logs below were written with each chapter and are merged here by chapter in the integrating review of 1 December 2026; the files remain in `analysis/`. All scripts were rerun from a clean shell on that date with no failures, and every value below was compared with the rerun output and the chapter text (REVIEW.md, step 2). Finding identifiers have been updated to their final D2-DR-nn form.

<!-- merged from analysis/NUMBERS_ch01.md -->

## NUMBERS — Chapter 1 (From Feasibility to Disposal: the Systems Engineering Lifecycle)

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

<!-- merged from analysis/NUMBERS_ch02.md -->

## NUMBERS — Chapter 2 (Requirements Engineering and Traceability after SRR)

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

<!-- merged from analysis/NUMBERS_ch03.md -->

## NUMBERS — Chapter 3 (Standards, Tailoring and the Project's Plans)

Script: `analysis/ch03_tailoring.py` (run 2026-12-01). Inputs: applicability matrix and Appendix H decisions typed in the
script (D2 proposal); ECSS-E-ST-10C Rev.1 Table A-1 rows read by column position from the PDF text (typed in the script);
NPR 7123.1D SE-07…SE-23 (sections 3.2.2.1…3.2.18.1); `analysis/d2_extensions.yaml` (margins, ΔV lines, Isp);
`subsystems/prop.yaml` (masses, density, tank, pressures, interlocks). Labels: K config, C calculated, A assumption.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 3.1 | Applicability matrix entries; A / M / N | 32; 9 / 23 / 0 (rerun 2026-12-15; EEE components moved from N to M to agree with D4, owner ruling) | — | A→C | Table 3.1 [ASSUMPTION: D2 tailoring decisions] | by branch M 1A 4M; E 6A 11M; Q 8M; U 1A; launch 1A (sums 32) |
| 3.2 | NPR 7123.1D App. H process rows FC / T / NA | 7 / 10 / 0 | — | A→C | Table 3.2 | script asserts IDs SE-07…SE-23 in order (17) |
| 3.3 | Table A-1 rows (to CDR-start rows); documents expected at PDR; finalised at PDR | 29; 23; 10 | — | C | ECSS-E-ST-10C Rev.1 Table A-1 | finalised list matches rows whose last cross is PDR |
| 3.4 | EOSAT-1 project documents carrying the PDR set | 7 | — | A | EOSAT_DOC map | every PDR DRD mapped (asserted) |
| 3.5 | Compound allowance limiting cases: all-D Phase A; all-A Phase C | 44; 10.25 | % | C | 1.2×1.2, 1.05×1.05 | = D1 §8.4 text (44 %, ~10 %) |
| 3.6 | D2-DR-02 ΔV capability; required EOSAT-1 rule; ESA rule; margins | 66.9; 64.1; 74.0; +2.8 / −7.2 | m/s | C | prop.yaml; ESA-MARGIN | = NUMBERS.md 3.1–3.6; ESA by hand 40.84 + 33.2 |
| 3.7 | Option 2 propellant for 74.0 m/s; increment; volume; wet mass | 0.4436 kg; +44 g; 358 cm³ of 560 (now 323); 12.44 kg | — | C | rocket equation; density 1240 kg/m³ | 0.400/1240 = 323 cm³ (prop.yaml comment) |
| 3.8 | Option 2 ullage; end-of-blowdown pressure | 202 cm³; 7.95 bar (now 9.33; floor 6.0) | — | C | isothermal P·V = const, 22 bar BOL | now: 22 × 237/560 = 9.33 bar (prop.yaml) |
| 3.9 | Option 3 (405 km perigee, 30.1 m/s) ESA-rule requirement; margin | 69.6; −2.8 | m/s | C | prop.yaml comment 405 km / 30.1 m/s | (38.9 − 34.3 + 30.1) × 1.05 + 33.2 |
| 3.10 | Break-even margin on maintenance lines (5 % on calculated) | 57 | % | C | (66.9 − 40.84)/16.6 − 1 | — |
| P3.7 | Total allowance with 10.1 % equipment, system 20 / 10 / 5 % | 32.1 / 21.1 / 15.6 | % | C | NUMBERS.md 1.4 | 1.101 × 1.10 − 1 = 21.1 % by hand |

<!-- merged from analysis/NUMBERS_ch04.md -->

## NUMBERS — Chapter 4 (Model-Based Systems Engineering with Open Tools)

Scripts (run 2026-12-01): `analysis/ch04_sysml_rollup.py` (parses the ```sysml listing in `chapters/04_mbse_open_tools.md`;
compares with tcs.yaml nodes and with `sim/tools/power_budget.py` lines run as a separate process) and
`analysis/ch04_exchange_audit.py` (4B chain numbers; 4C carriage audit with asserted source patterns in
`design/packages/spacecdf-agents/src/spacecdf_agents/exporters/`; stdlib ReqIF round trip of the Chapter 2 seed set; problem
answers). The SysML listing was not parsed by the SysML v2 pilot implementation in this pass (no network route to its
release); the numbers are checked by the regex parser. Labels: K config, C calculated, A assumption.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 4.1 | Parts parsed; parts named in dryMass and load sums | 11; 11 / 11 | — | C | listing | completeness asserted (no missing, no duplicates) |
| 4.2 | Model dry mass; wet mass | 12.00; 12.40 | kg | C | part masses + 0.400 kg | node sum 11.23 + unallocated 0.77 = 12.0 (tcs.yaml, prop.yaml); largest part difference 0.000 kg |
| 4.3 | Model load; generation; ratio | 26.49 W; 45.1 W; 1.70 | — | C | part powers; O1 log | largest difference to power_budget.py lines 0.003 W; tool load 26.47 W; tool ratio 1.70 |
| 4.4 | SR-MASS-001 evaluation; excess | FALSE; 0.40 kg | — | C | allocation 12.00 kg (CDS) | = Ch 2 trace FAIL |
| 4.5 | SR-PWR-001 evaluation; 1.10 × load | TRUE; 29.14 W | — | C | — | — |
| 4.6 | Imager +0.200 kg: wet mass; excess | 12.60; 0.60 | kg | C | 4.2 + 0.2 | arithmetic |
| 4.7 | Images in memory; dump at HIGH; at LOW | 5000; 262.1 s; 2097 s (35.0 min) | — | C | payload.yaml, ttc.yaml | 262.1 = O1 log |
| 4.8 | Derived raw frame; ratio to image_size_mb | 100.7 MB; 25.2 | — | C | 8192 × 4 × 12 × 2048 / 8 | payload.yaml comment 100.7 MB |
| 4.9 | Readout / HIGH downlink ratio | 750 | — | C | 96 Mbit/s / 128 kbit/s | — |
| 4.10 | Fields kept (of 12): ReqIF / Capella / SysML v2 / ECSS-E-TM-10-25; typed | 12 / 5 / 2 / 3; 2 / 3 / 2 / 3 | — | C | exporter source audit | every entry backed by an asserted source pattern |
| 4.11 | Stdlib ReqIF round trip of 47 reqs: changed fields (str / JSON) | 127 in 47 reqs / 0 | — | C | seed set | JSON round trip identity |
| 4.12 | MBSE break-even (300 h / (6 − 2) h) | 75 | changes | A→C | [ASSUMPTION: problem data] | — |
| 4.13 | Changes and updates (×3) at 25.5 % volatility: 47 / 200 requirements | 12, 36 / 51, 153 | — | C | NUMBERS_ch02 2.23 | — |
| P4.3 | Imager current, imaging / standby, 5.0 V | 1.10 / 0.48 | A | C | eps.yaml 5.5 / 2.4 W | = NUMBERS_ch05 5.5 |

<!-- merged from analysis/NUMBERS_ch05.md -->

## NUMBERS — Chapter 5 (Interface management)

Script: `analysis/ch05_interfaces.py` (run 2026-12-01; output `ch05_interfaces.log`, `ch05_results.json`).
Inputs: `sim/configs/eosat1` (eps.yaml, ttc.yaml, payload.yaml, prop.yaml, simulation.yaml, mission.yaml,
planning/ground_stations.yaml) and O1 `numbers.json` (commit 2373ae0). Labels: K config, C calculated, A assumption.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 5.1 | Bus range (battery OCV 0–100 %) | 24.0–33.6 | V | K | eps.yaml battery | midpoint 28.8 V = datasheet nominal (asserted) |
| 5.2 | OCV slope | 0.096 | V/% | C | 5.1 | matches simulation.yaml comment "24.0 + 0.096 × SoC%" |
| 5.3 | Protection levels in SoC: UV 28.4 / EPS safe 27.7 / AOCS safe 26.1 / cascade 25.9 V | 45.8 / 38.5 / 21.9 / 19.8 | % | C | simulation.yaml bus_protection | equals the SoC rungs quoted in simulation.yaml comments |
| 5.4 | Shed levels in SoC: payload 28.4, cooler 27.8, TX 27.2, wheels 26.5, prop 26.1 V | 45.8 / 39.6 / 33.3 / 26.0 / 21.9 | % | C | O1 log; simulation.yaml load_shed | order asserted equal to simulation.yaml |
| 5.5 | Imager rail current, imaging / standby | 1.10 / 0.48 | A | C | 5.5 W, 2.4 W on 5.0 V | datasheet 1100 mA / 470 mA quoted in eps.yaml |
| 5.6 | Converter input current, 33.6 → 24.0 V | 193–270 | mA | C | [ASSUMPTION: η = 0.85] | ratio 1.40 = 33.6/24.0 (constant-power load) |
| 5.7 | Payload + cooler imaging power | 20.5 | W | C | 5.5 + 15.0 | — |
| 5.8 | v_ground / GSD / swath / matched line rate at 450 km | 7.137 km/s / 29.3 m / 239.9 km / 243.7 Hz | — | C | payload.yaml optics | payload.yaml derivation: 7.140, 29.3, 240, 243.8 |
| 5.9 | Same at 513 km | 7.039 km/s / 33.4 m / 273.5 km / 210.8 Hz | — | C | mission.yaml altitude | payload.yaml quotes 33.4 m, 273 km, ~211 Hz |
| 5.10 | Readout configured / matched at 513 km | 95.9 / 82.9 | Mbit/s | C | 244 Hz vs 210.8 Hz | 8192×4×12×244 = 95.9 (payload.yaml 96) |
| 5.11 | Along-track over-sampling; along-track sample | 15.7 %; 28.8 m | — | C | 244/210.8 | v_g/244 Hz by hand 7039/244 = 28.8 m |
| 5.12 | Physical raw frame vs ICD image | 100.7 MB vs 4 MiB (ratio 24) | — | C | 8192×4×12×2048 bit | payload.yaml quotes 100.7 MB |
| 5.13 | Slant range / FSPL at 5° | 2111.7 km / 165.79 dB | — | C | 513 km, 2200 MHz | link_budget_ladder.py prints the same |
| 5.14 | Atmospheric loss at 5° | 2.87 | dB | C | 0.5 × sin30/sin5 | ttc_basic docstring: 2.87 dB |
| 5.15 | C/N0, Eb/N0, required, margin (HIGH, Troll, 5°) | 80.64 / 29.57 / 3.60 / 26.0 | dB(Hz), dB | C | ttc.yaml, ground_stations.yaml | sim/tools/link_budget_ladder.py "26.0 dB"; O1 log 26.0 (asserted) |
| 5.16 | LOW rung margin at same geometry | 36.5 | dB | C | — | step 10.53 dB = 10log8 + 1.5 dB coding difference |
| 5.17 | HIGH margin at 450 km, slant range | 26.7 dB, 1944.5 km | — | C | — | +0.72 dB = 20log(2111.7/1944.5) − Δatm/derate unchanged |
| 5.18 | Margin after 10 dB power cut | 16.0 | dB | C | 26.0 − 10 | arithmetic |
| 5.19 | Dump time one 4 MiB image at 128 kbit/s | 262.1 | s | C | payload, ttc | O1 log 262.1 s |
| 5.20 | Wet-mass excess over CDS 12.00 kg | 0.378 (3.2 %) [0.40 (3.3 %) with the former module] | kg | C | prop.yaml; CDS Table 1 | by hand 12.0+0.378−12.00 |
| 5.21 | dΔv/dm_p at 1165 s, 12.378 kg [former: 208 s, 12.40 kg] | 923.0 m/s/kg (9.23 m/s per 10 g) [164.5 m/s/kg (1.64 m/s per 10 g)] | — | C | rocket equation derivative | finite difference of 7C capability agrees to 1 % |
| 5.22 | Interface register | 30 internal over 22/28 pairs (D 11, E 7, M 6, T 5, R 1); 7 external | — | C | REG/EXT lists from configs | D1 typical range 18–22 pairs |
| 5.23 | lbf→N factor; impulse missing | 4.4482; 77.5 % | — | C | 0.45359237 × 9.80665 | MCO-MIB: factor 4.45 |
| P5.1 | AOCS 15 W bus current | 0.625 / 0.446 | A | C | 24.0 / 33.6 V | — |
| P5.3 | UHF beacon at 5°: FSPL, C/N0, Eb/N0, margin | 151.76 / 63.64 / 33.64 / 31.5 | dB | C | ttc.yaml beacon block, flat 0.2 dB atm, no derate | — |
| P5.5 | Real-time HK share of LOW | 9.9 | % | C | 1588 bit/s (ttc.yaml) | ttc.yaml quotes 9.9 % |
| P5.6 | Impulse 0.80 mN × 1200 s; as lbf·s; error; Δv true/modelled | 0.960 N·s; 0.2158; 0.744 N·s; 77.6 / 17.4 mm/s | — | C | prop.yaml thrust; one 20-min arc | — |
| 5.24 | Thruster stated supply range against the bus; in-range band (rerun 2026-12-15) | 12–28 V on 24.0–33.6 V; line closed above 26.1 V (21.9 %), in range to 28.0 V (41.7 %); band 19.8 points; over-range up to 5.6 V | — | C | NPT30-SHEET [to be confirmed against the current datasheet]; simulation.yaml shed level | by hand (28.0 − 24.0)/0.096 = 41.7 % |
| 5.25 | S-band transceiver stated supply range against the bus; in-range band (rerun 2026-12-15) | 11–28 V on 24.0–33.6 V; line closed above 27.2 V (33.3 %), in range to 28.0 V (41.7 %); band 8.3 points | — | C | eps.yaml comment on the reference part [to be confirmed against the vendor datasheet]; simulation.yaml | 41.7 − 33.3 = 8.3 (rounded from 8.33) |
| 5.26 | Measured stack joint conductance quoted against the configured 0.6 W/K | about 0.04 W/K two-board stack; 0.0125 W/K per spacer; series range 0.0125–0.05 W/K per corner path | W/K | K (source) | PATADIA; EOSAT1_SERIES_BASELINE | not computed here; S2 owns the consequence |

<!-- merged from analysis/NUMBERS_ch06.md -->

## NUMBERS — Chapter 6 (Configuration management)

Script: `analysis/ch06_change_impact.py` (run 2026-12-01; output `ch06_change_impact.log`, `ch06_results.json`).
Inputs: `sim/configs/eosat1` (prop.yaml, eps.yaml, payload.yaml, tcs.yaml, aocs.yaml), `analysis/d2_extensions.yaml`,
O1 `numbers.json` (2373ae0), `sim/tools/power_budget.py` (cooler window 300–1600 s in nominal_imaging).
ECR dates are a D2 extension (`EXTENSIONS_ch06.md`).

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 6.1 | ΔV capability, mean Isp 208 s | 66.88 (66.9) | m/s | C | prop.yaml | = NUMBERS 3.1 |
| 6.2 | Drag make-up 2 yr at 513 km | 15.1 | m/s | K/C | ρ 6.45e-13, v 7605, B 77.9 | a_D = 2.394e-7 m/s² → 15.1 m/s (re-derived) |
| 6.3 | Circular speed 513 km | 7605 | m/s | C | μ, R_E | prop.yaml uses 7605 |
| 6.4 | Disposal 513 → 390 km perigee | 34.32 | m/s | C | vis-viva | prop.yaml 34.3 |
| 6.5 | Ballistic coefficient | 77.9 | kg/m² | C | 12.0/(2.2×0.07) | prop.yaml 77.9 |
| 6.6 | Cooler duty in nominal_imaging; 5 W under-billing | 0.2293; 1.15 W | — | C | 1300 s / 5669 s (T = 94.49 min) | — |
| 6.7 | S0 (SRR): ΔV req / margin; load / power margin; GSD / swath; dump; life | 56.2 / +10.6 m/s (+18.9 %); 34.35 W / 23.8 %; 9.0 m / 45.0 km; 50 000 s; 1.7/4.8 yr | — | C | 450 km drag 42.6 (prop.yaml comment); OBC 15 W; cooler 10 W; old imager 5000 px × 20 µrad; 800 MB | — |
| 6.8 | S1 (ECR-001) | GSD 29.3 m, swath 239.9 km, dump 262.1 s; other values as S0 | — | C | payload.yaml optics at 450 km | payload.yaml 29.3 m / 240 km |
| 6.9 | S2 (ECR-002) | ΔV req 24.5, margin +42.4 m/s (+173.2 %); GSD 33.4; swath 273.5; life 5.0/14.2 yr | — | C | 513 km | drag removed 27.5 m/s; margin ratio S2/S1 3.99 |
| 6.10 | S3 (ECR-003) | load 25.35 W, power margin 43.8 % | — | C | OBC −9 W | Δ = 9/45.1 = 20.0 points (asserted) |
| 6.11 | S4 (DCR-004) | load 26.50 W, power margin 41.2 % | — | C | cooler +5 W × 0.2293 | Δ = −2.54 points |
| 6.12 | S5 (ECR-005) | ΔV req 64.1, margin +2.8 m/s (+4.3 %); life 1.5/4.2 yr | — | C | +34.3 m/s | = NUMBERS 3.3/3.4 and 2.3 (asserted) |
| 6.13 | ECR-005 increase in required ΔV | 39.6 | m/s | C | 34.3 × 1.155 | arithmetic |
| 6.14 | Propellant split active / disposal / left | 0.145 / 0.211 / 0.044 | kg | K | prop.yaml blowdown comment | sums to 0.400 kg (asserted) |
| 6.15 | Sum of mass nodes; unallocated | 11.230; 0.770 (6.4 %) | kg | C | tcs.yaml nodes; battery/prop recovered from capacitance | = NUMBERS 1.2/1.3; prop dry 1.150 vs prop.yaml 1.15 |
| 6.16 | Structure node if it were the remainder | 3.97 | kg | C | 3.20 + 0.77 | — |
| 6.17 | Wet excess over SR-MASS-001 | 0.40 (3.3 %) | kg | C | — | = 5.20 |
| 6.18 | Manifest: controlled files; digest; YAML files in tree; "ruling" occurrences | 12; 6cf555907ed3…; 101; 26 | — | C | SHA-256 over subsystems/*.yaml, orbit, mission, simulation (2026-12-01) | reproducible on rerun; changes with any byte |
| P6.2 | Imager +0.2 kg at CDR | +0.231 kg → 14.294 kg; −19.1 % | — | C | cat C 10 %, system 5 % | 0.2 × 1.10 × 1.05 by hand |
| P6.7 | Reconciliation: item sum; weighed; unexplained | 11.96; 12.06; 0.10 | kg | A (teaching data) | problem data | — |

[ASSUMPTION] The six states hold generation at the as-built 45.1 W (worst beta, EOL) so that only the change under study moves the power margin; the non-drag ΔV lines (6.1 m/s) are assumed unchanged between 450 and 513 km.

<!-- merged from analysis/NUMBERS_ch07.md -->

## NUMBERS — Chapter 7 (Budgets and margins)

Script: `analysis/ch07_margins.py` (run 2026-12-01 after `ch06_change_impact.py`; output `ch07_margins.log`,
`ch07_results.json`). Inputs: `sim/configs/eosat1`, O1 `numbers.json` (2373ae0, power profiles from
`sim/tools/power_budget.py`), `analysis/d2_extensions.yaml` (X-01, X-03), `analysis/baseline_results.json`.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 7.1 | Dry MEV SRR/PDR; CDR | 13.218; 13.005 | kg | C | X-03 categories; 5/10/20 % | — |
| 7.2 | System margin SRR/PDR/CDR/AR | 2.644 / 1.322 / 0.650 / 0 | kg | C | D1 Table 8.4 | — |
| 7.3 | Wet predicted SRR/PDR/CDR/AR | 16.269 / 14.947 / 14.063 / 12.408 | kg | C | + 0.408 kg prop incl. 2 % residual | equal to 00_baseline_check.py H1 (asserted); AR by hand 12.00 + 0.408 |
| 7.4 | Margin vs 12.00 kg | −35.6 / −24.6 / −17.2 / −3.4 | % | C | CDS 14.1 | = NUMBERS 1.9 |
| 7.5 | Limiting cases Phase A all-A / all-D | 15.528 / 17.688 | kg | C | — | bracket 16.269 |
| 7.6 | Allocation for +10 % at CDR | 15.63 | kg | C | 14.063/0.90 | — |
| 7.7 | All-C at PDR; difference to EOSAT-1 mix | 14.928 kg (−24.4 %); 0.019 kg | — | C | — | — |
| 7.8 | Compound allowance (EOSAT-1 mix) SRR/PDR/CDR | 32.2 / 21.2 / 13.8 | % | C | — | all-A 26.0 / all-D 44.0 % at Phase A as D1 §8.4.2 |
| 7.9 | Power margin nominal imaging, worst β: vs capability / over load / ratio | 41.2 % / 70.2 % / 1.70 | — | C | gen 45.1, load 26.5 W | tool's margin ratio 1.70 |
| 7.10 | ESA rule required generation | 35.0 | W | C | 26.5 × 1.10 × 1.20 [ASSUMPTION: mean maturity 10 %] | = NUMBERS 2.5 |
| 7.11 | Max-eclipse β margin | 43.8 | % | C | 47.0 / 26.4 W | — |
| 7.12 | Continuous imaging margin | −2.2 | % | C | 45.1 / 46.1 W | = NUMBERS 2.6 |
| 7.13 | Sustainable imaging duty at 1.10; break-even | 78.0; 95.7 | % | C | nominal 22.9, continuous 46.1 W | tool (unrounded loads) 77.9 % |
| 7.14 | K BOL / ageing / K EOL | 291.2 / 0.9175 / 267.2 | W/m², —, W/m² | C | eps.yaml loss stack | eps.yaml quotes 292 / 267.9 |
| 7.15 | Wings-only lower bound; body share; body cell area | 35.6 W; 9.5 W; 0.198 m² | — | C | 0.240 m², cos 31.2°, 1 − 0.351 | = NUMBERS 2.1 check |
| 7.16 | ΔV capability mean / BOL / EOL / blowdown | 66.9 / 70.7 / 63.0 / 65.8 | m/s | C/K | prop.yaml | BOL = O1 log 70.7 |
| 7.17 | Lines calculated / maintenance / total | 38.9 / 16.6 / 55.5 | m/s | K | prop.yaml | — |
| 7.18 | Required EOSAT rule; margin; margin vs blowdown | 64.1; +2.8 (+4.3 %); +1.7 | m/s | C | ×1.05×1.10 | prop.yaml TOTAL 64.1 |
| 7.19 | Required ESA rule; margin | 74.0 (40.8 + 33.2); −7.2 | m/s | C | SRE-PA | hand arithmetic |
| 7.20 | Capability with 2 % residual unusable; margin | 65.5; +1.4 | m/s | C | 8 g unusable | — |
| 7.21 | Propellant for 64.1 m/s | 0.383 | kg | C | rocket equation | < 0.400 |
| 7.22 | Drag 1.5×: required; margin | 72.8; −5.9 | m/s | C | — | — |
| 7.23 | Drag factor for zero margin | 1.16 | — | C | (66.9/1.155 − 55.5)/15.1 + 1 | — |
| 7.24 | Disposal reserve 34.3 × 1.10 | 37.7 | m/s | C | — | prop.yaml policy ≥ 38 m/s |
| 7.25 | 1 / 2 images at 128 kbit/s; % of 450 s mean pass | 262.1 / 524.3 s; 58 / 117 % | — | C | O1 mean pass 7.5 min | O1 "58 %" in ttc.yaml comment |
| 7.26 | Store capacity; with 50 % margin | 5000; 3333 | images | C | 20 000 MB / 4 MB | — |
| 7.27 | Link margin above 3 dB requirement | 23.0 | dB | C | 26.0 − 3 | — |
| 7.28 | Pointing 0.020° from 513 km: 1σ / pixels / 3σ / swath fraction | 179 m / 5.4 / 537 m / 0.20 % | — | C | aocs.yaml NOMINAL σ | small-angle 513 km × 3.49e-4 = 179 m |
| 7.29 | Margin history (mass %, power %, ΔV m/s) SRR/PDR/CDR/QR/AR | −35.6/23.8/+10.6; −24.6/23.8/+42.4; −17.2/41.2/+42.4; −17.2/41.2/+2.8; −3.4/41.2/+2.8 | — | C | ch06 states S0, S2, S4, S5, S5 | AR = H1/H2/H3 |
| P7.8 | Burn-rate fit: slope; month 14; 10 % crossing | −0.738 %/month; 19.7 %; month 27.2 | — | C | teaching data | least squares by hand |

<!-- merged from analysis/NUMBERS_ch08.md -->

## NUMBERS — Chapter 8 (Design definition, trades, TPMs)

Script: `analysis/ch08_disposal_trade.py` (run 2026-12-01 after ch05–ch07; output `ch08_disposal_trade.log`,
`ch08_results.json`). Inputs: prop.yaml decay and disposal figures; SpaceCDF `disposal.py` sail calibration
(effective area 0.38 × deployed, CanX-7); ch05–ch07 results.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 8.1 | Product tree nodes: system / level 2 / level 3 / total | 1 / 8 / 31 / 40 | — | C | subsystems/*.yaml | — |
| 8.2 | Natural B | 77.9 | kg/m² | K/C | 12.0/(2.2×0.07) | prop.yaml 77.9 |
| 8.3 | Sail: deployed area, mass, volume | 4.0 m², 0.80 kg, 0.5U | — | A | [ASSUMPTION: CanX-7-class sail; replace with a datasheet] | — |
| 8.4 | Sail effective area; B with sail; ratio | 1.59 m²; 3.66 kg/m²; 0.047 | — | C | 0.07 + 0.38 × 4.0; mass 12.80 kg | — |
| 8.5 | Lifetime with sail, mean / solar min | 0.23 / 0.67 | yr | C | t ∝ B (exact for fixed atmosphere) | limiting case B → 77.9 returns 5.0 yr (asserted) |
| 8.6 | Propulsive residual life margin at solar min | 16 % below 5 yr | — | C | 4.2 yr (prop.yaml) | — |
| 8.7 | Weighted scores prop / sail / natural | 3.05 / 3.60 / 4.00 (natural fails must) | — | C | Table 8.2 weights and scores | hand sum for prop 3.05 |
| 8.8 | Lead sail over prop; smallest under ±20 % | 0.55; 0.375 (launch mass ×1.2) | points | C | renormalised weights | closed-form ΔS' of §8.3.2 |
| 8.9 | Launch-mass weight at which decision flips | 0.297 | — | C | bisection | closed form: other criteria contribute 1.35 at weight 0.80; 1.6875(1−w) = 4w → w = 0.2967 |
| 8.10 | Smallest sail area meeting 5 yr at solar min (0.8 kg) | 0.374 | m² deployed | C | — | — |
| 8.11 | Sail mass at which 4 m² sail reaches 5 yr | 83.9 | kg | C | — | never binding |
| 8.12 | Propulsive option share of capability; propellant | 51 % (34.3/66.9); 211 g of 400 g | — | C | prop.yaml | — |
| 8.13 | Area-time product at solar min prop / sail / natural | 0.29 / 1.06 / 0.99 | m²·yr | C | A × life | — |
| 8.14 | TPM table by review (MEV wet, power, ΔV, link, GSD) | see Table 8.4 | — | C | ch05–ch07 | AR column = H1, H2, H3, 26.0 dB, 33.4 m |
| 8.15 | Alarm levels: power thr+5; ΔV 3.2 m/s; link 6 dB; GSD 33 m | — | — | A | [ASSUMPTION: D2 TPM policy] | — |
| 8.16 | GSD design-to value under SR-PL-001 (40 m) | 35 | m | A | [EXTENSION, EXTENSIONS_ch08.md] | GSD headroom 1.6 m at 513 km |
| P8.3 | Stakeholder weights: (prop, sail, natural) ops / mass / regulator | (2.65, 3.85, 4.20) / (3.65, 2.90, 4.20) / (2.85, 4.25, 3.00) | — | C | problem weights | — |
| P8.4 | TPM series first WATCH / RED | CDR / AR | — | C | problem data | — |

<!-- merged from analysis/NUMBERS_ch09.md -->

## Numbers for Chapter 9 — Technical Reviews from SRR to End of Life

Script: `analysis/ch09_reviews.py` (run 2026-12-01: `python3 ch09_reviews.py --json ch09_results.json`). It reruns
`00_baseline_check.py` for H1–H3 and reads `ch13_results.json` (Chapter 13's VCD sample) for 9B.
Labels: C calculated, K from config/baseline, A `[ASSUMPTION]` (teaching data set, EXTENSIONS_ch09).

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 9.1 | Review intervals KO→SRR, SRR→PDR, PDR→CDR, CDR→QR, QR→AR, AR→ORR, ORR→FRR, FRR→LRR, LRR→T0, T0→CRR, CRR→ELR, ELR→MCR | 70, 119, 245, 308, 112, 42, 35, 22, 2, 28, 704, 56 | d | C | X-07 milestones | sum KO→T0 = 955 d = 31.4 months = H6 6.1 |
| 9.2 | PDR→CDR / CDR→QR | 35.0 (8.0 months) / 44.0 (10.1 months) | weeks | C | X-07 | = H6 6.2 |
| 9.3 | PDR wet mass, margin vs 12.00 kg | 14.95; −24.6 | kg; % | C | H1 | = NUMBERS 1.6, 1.9 |
| 9.4 | Power margin vs GSFC Phase B threshold | 41.2 vs 15 | % | C | H2 | = NUMBERS 2.3 |
| 9.5 | ΔV margin EOSAT rule; ESA rule | +2.8 (+4.3 %); −7.2 (req 74.0) | m/s | C | H3 | = NUMBERS 3.4, 3.6 |
| 9.6 | Requirements; SR allocated; with method; TBD/TBC; share | 205; 88 % (44/50); 95.6 % (196/205); 11/7; 8.8 % | — | A/C | E9-1, X-04 sizes | counts sum to 205 |
| 9.7 | Risk bands at PDR | 1 critical, 3 high, 3 medium | — | C | X-09, D1 bands | scores 20,12,12,10,9,8,6 |
| 9.8 | Scorecard: must-pass fail / partial; outcome | 1 / 2; GO WITH ACTIONS | — | C | D1 Table 16.5.2 rule | rule stated in text |
| 9.9 | RIDs raised, withdrawn, rejected, valid (major/minor), closed at collocation, with action, to board | 64, 5, 4, 55 (8/47), 21, 34, 3 | — | A | E9-2 | 64−9 = 55; 21+34 = 55 |
| 9.10 | Expected open actions at CDR (closed form / MC) | 0.73 / 0.74 | — | C | τ 6 and 14 wk [A], 26 minor + 8 major actions, 35.0 wk | Monte Carlo 20 000 runs |
| 9.11 | Time to 90 % of actions closed | 18.3 | weeks | C | as 9.10 | limiting case τ→0 closes at once |
| 9.12 | P(≥1 major action open at CDR) | 0.496 (MC 0.494) | — | C | as 9.10 | Monte Carlo |
| 9.13 | Genesis AU CDR rate | 1.62 | min/chart | C | 148 charts, 4 h (GENESIS-MIB RC 3.2) | 240/148 by hand |
| 9.14 | EOSAT-1 PDR reading effort single / double; per reviewer; per day | 82 / 164 h; 13.7 / 27.3 h; 1.8 h/day | — | C | 820 pages, 6 min/page, 6 reviewers, 15 days [A, E9-4] | dimensional: pages × min / 60 = h |
| 9.15 | NCRs raised (major); open at QR (major); open at AR (major) | 27 (5); 11 (3); 6 (2) | — | A | E9-3 | matches 6 open-NCR requirements of Ch 13 sample at AR |
| 9.16 | VCD sample closures QR / AR | 8 of 10 / 14 of 20 planned | — | K | ch13_results.json | Chapter 13 70 % |
| 9.17 | LEOP + commissioning duration; CRR slack worst case | 15–31 d; −3 d | d | C | O1 Table 12.2; CRR T0+28 d | 1+14, 3+28 by hand |
| P2 | Review reading hours; days | 280; 22.4 (→23) | h; d | C | problem data | — |
| P3 | Open actions at QR; P(major open) | 0.16; 0.144 | — | C | problem data | — |
| P5 | CDR mass margin vs 14.95 kg | 5.9 | % | C | H1 Phase C 14.06 kg | — |
| P7 | Genesis redesign reading | 90 | h | C | 3 × 300 × 6/60 | — |
| P8 | ΔV above policy / bare burn | +3 / +6.7 | m/s | C | 41, 38, 34.3 | — |
| 9.18 | P(one major action open at CDR) | 8.2 % | — | C | e^(−35/14) | — |

<!-- merged from analysis/NUMBERS_ch10.md -->

## Numbers for Chapter 10 — Risk Management through the Lifecycle

Script: `analysis/ch10_risk_reserve.py` (run 2026-12-01, `--json ch10_results.json`); reruns `00_baseline_check.py`.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 10.1 | X-09 scores R-01…R-07 | 20, 12, 9, 12, 8, 6, 10 | — | C | X-09 L, C | L×C by hand |
| 10.2 | ECSS-M-ST-80C example cells (L1–5 → A–E, illustration) | E4 VH, C4 M, C3 L, C4 M, B4 L, B3 L, B5 M | — | C | ECSS-M-ST-80C Fig 5-5 | read from figure |
| 10.3 | Sum of scores PDR / CDR | 77 / 57 | — | C | X-09; E10-1 CDR scores | difference 20 = (20−6)+(12−6) |
| 10.4 | Likelihood midpoints L1–L5 | 0.025, 0.125, 0.35, 0.65, 0.90 | — | A | D1 Table 15.2.1 ranges | midpoints of stated ranges |
| 10.5 | Cost reserve P80−P50; P80−point | 135.4; 153.5 | kCAD | C | H4 | = NUMBERS 4.5 |
| 10.6 | Phase B–D burn rate | 40.5 | kCAD/month | C | BAC 1 256 / 31 | — |
| 10.7 | R-01 impact; EMV PDR / CDR | 92.2; 83.0 / 11.5 | kCAD | A/C | 15 % of 615 kCAD launch [A, E10-1] | p×C by hand |
| 10.8 | R-04 impact; EMV PDR / CDR | 181.5; 63.5 / 22.7 | kCAD | A/C | 60 kCAD + 3 × 40.5 [A, E10-1] | p×C by hand |
| 10.9 | Total discrete EMV PDR / CDR; share of reserve | 146.6 / 34.2; 108 % / 25 % | kCAD; % | C | 10.5, 10.7, 10.8 | MC mean 146.9 (200 000 draws) |
| 10.10 | Discrete-risk cost P80 (MC); P(both) | 273.8; 0.315 | kCAD; — | C | as 10.9 | limiting cases: both certain 273.8, both remote 6.8 |
| 10.11 | Proposed PDR reserve level P80 + EMV | 2 408 | kCAD | C | 2 261 + 146.6 | — |
| 10.12 | R-04 mitigation: cost; ΔEMV; net; slip removed | 45 [A]; 40.8; −4.2; 0.67 months | — | C | L3→L2 | (0.35−0.125)×181.5 by hand |
| 10.13 | Mass cut to avoid the RFD at PDR | 2.95 (25 % of dry) | kg | C | H1 Phase B 14.95 vs 12.00 | — |
| 10.14 | ΔV margin: design; ram-face area (×1.181); drag ×1.5 | +2.78; −0.38; −5.94 | m/s | C | prop.yaml lines, factor 1.155, cap 66.9 | design case = NUMBERS 3.4 |
| 10.15 | Lifetime factor with ram-face area; natural min; after burn min | 0.846; 12.0; 3.56 | —; yr | C | t ∝ B | analytic (t = B∫da/(ρva)) |
| 10.16 | Configured area from B, m, C_D | 0.0700 | m² | C | B 77.9, m 12.0, C_D 2.2 | = 0.07 configured |
| 10.17 | Drag device: target B; total area; device area; area ratio | 23.04; 0.243; 0.173; 3.47 | kg/m²; m²; m²; — | C | device 0.30 kg [A, E10-3] | t ∝ B exact in prop.yaml model |
| 10.18 | A2 lifetimes mean / min / F70 bound | 1.5 / 4.2 / 9.8 | yr | C | prop.yaml natural 5.0/14.2/33 × 0.296 | ratio = B ratio |
| 10.19 | ΔV margin without disposal line | +42.4 | m/s | C | (55.5−34.3)×1.155 vs 66.9 | — |
| P2 | Trigger rate; extra ΔV; ratio | 8.75; 2.41; 1.16 | m/s/yr; m/s; — | C | design 7.55 m/s/yr | — |
| P3 | Impact; EMV | 210; 73.5 | kCAD | C | burn 50 kCAD/month | — |
| P4 | R-08 EMV; total; share | 5.0; 151.6; 112 % | — | C | — | — |
| P5 | Area; device; wet | 0.247; 0.177; 12.90 | m²; m²; kg | C | device 0.50 kg | — |

<!-- merged from analysis/NUMBERS_ch11.md -->

## Numbers for Chapter 11 — Cost, Schedule and Earned Value

Script: `analysis/ch11_cpm.py` (run 2026-12-01, `--json ch11_results.json`); reruns `00_baseline_check.py`.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 11.1 | WBS roll-up: 1 / 2.1 / 2.2 / 2.3 / 2.4 / 3 / 4 / 5; total | 123 / 644 / 300 / 76 / 113 / 615 / 47 / 190; 2 108 | kCAD | A/C | X-06 | asserted = H4 total |
| 11.2 | Space segment; share; launch+ground+ops | 1 133; 53.7 %; 852 | kCAD | C | 11.1 | — |
| 11.3 | CPM check network: end; critical path; float C, E | 14; A-B-D-F; 4, 4 | weeks | C | hand network | solved by hand, asserted |
| 11.4 | EOSAT network milestone weeks SRR/PDR/CDR/QR/AR | 10/27/62/106/122 | weeks | C | E11-1 | = X-07 dates |
| 11.5 | Floats E, H, I, P, S | 17, 11, 4, 26, 2 | weeks | C | E11-1 | — |
| 11.6 | Prop ordered at CDR: finish; push on integration | 114; 18 | weeks | C | 62+52; 114−96 | — |
| 11.7 | Required delivery week; schedule margin; % of KO→AR | 130.0; 8.0; 6.6 % | weeks | A/C | delivery 2026-07-06 [A, E11-2] | — |
| 11.8 | R-04 expected draw | 4.6 | weeks | C | 0.35 × 3 months | — |
| 11.9 | Cost of using the full margin | 74.5 | kCAD | C | 1.84 months × 40.5 | — |
| 11.10 | CER per line (structure, EPS, TT&C, OBDH, AOCS, prop, payload) and ratios | 507/1 192/486/546/823/444/2 672; 25.4/10.8/6.9/14.4/4.4/2.2/8.9 | kCAD; — | C | D1 CERs, tcs masses | total 6 672, ratio 7.2 = H4 |
| 11.11 | MC independent P50/P70/P80 (H4) | 2 126/2 209/2 261 | kCAD | C | H4 | moments 2 265 |
| 11.12 | Copula ρ=0: P50/P70/P80, sd | 2 127/2 210/2 262, 158 | kCAD | C | same seed | agrees with H4 to 1 kCAD |
| 11.13 | Copula ρ=0.3: P50/P70/P80, sd; P80−P50; P80/P50 | 2 121/2 261/2 348, 263; 227; 1.107 | kCAD | C | ρ = 0.3 all pairs | analytic sd 265 |
| 11.14 | Independent P70 as percentile of ρ=0.3 run | 63 | % | C | — | — |
| 11.15 | PV/EV/AC; CV/SV; CPI/SPI | 691/603/703; −100/−88; 0.857/0.873 | kCAD; — | C | X-11 | = H5 |
| 11.16 | EAC (CPI, budget, composite); VAC; TCPI; TCPI/CPI | 1 465, 1 356, 1 576; −209; 1.182; 1.38 | kCAD; — | C | NASA-EVM formulas | identity AC+(BAC−EV)/CPI = BAC/CPI |
| 11.17 | PV curve beta(2, b): b | 2.358 | — | C | I(15/31) = 0.55 | — |
| 11.18 | Earned schedule; SPI(t); forecast | 13.62 months; 0.908; 34.1 months | — | C | 11.17 | second method vs T/SPI = 35.5 |
| 11.19 | Slip SPI$ / ES; margin; late by (ES) | 4.5 / 3.1; 1.8 months; 5.6 weeks | — | C | — | — |
| P2 | 12-activity network: duration; critical; J float | 31; A-B-D-G-I-K-L; 7 | weeks | C | problem | — |
| P3 | Expected draw; distribution | 1.45 months; 0:0.52, 2:0.13, 3:0.28, 5:0.07 | — | C | — | — |
| P4 | P50; P70 | 2 125; 2 182 | kCAD | C | numpy percentile (linear) | — |
| P5 | sd for ρ = 0, 0.3, 1 | 116.6, 131.1, 160.0 | kCAD | C | — | — |
| P6 | CV, SV, CPI, SPI, EAC, VAC, TCPI | −58, −38, 0.855, 0.900, 1 053, −153, 1.116 | — | C | — | — |
| P8 | Underfunding vs need / vs BAC | 14.3 % / 16.7 % | — | C | — | — |

<!-- merged from analysis/NUMBERS_ch12.md -->

## Numbers for Chapter 12 — Technology, Manufacturing and Integration Readiness

Script: `analysis/ch12_readiness.py` (run 2026-12-01, `--json ch12_results.json`); imports `ch11_cpm.py`.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 12.1 | System minimum TRL SRR / PDR / CDR | 4 / 5 / 6 | — | C | X-05 | — |
| 12.2 | Units below TRL 6 at PDR (NPR 7120.5F, ECSS-E-HB-11A); below TRL 7 (GAO) | imager; imager + propulsion | — | C | X-05 | — |
| 12.3 | Hold PDR for EM test: PDR/CDR/QR/AR weeks | 44/79/123/139 | weeks | C | Ch 11 network | slip = EF(D) − EF(PDR) = 17 |
| 12.4 | AR slip; margin; late by | 17; 8; 9 | weeks | C | — | — |
| 12.5 | Imager delta-PDR | week 44 (2024-11-11) | — | C | EF(D) | — |
| 12.6 | Propulsion total impulse (mean Isp) | 816 (0.82 kN s) | N s | C | 0.400 kg × 208 s × g0 | BOL Isp 220 s gives 863 N s (+5.8 %), consistent with H3 66.9 vs 70.7 m/s |
| 12.7 | Module wet mass; impulse per wet kg | 1.55; 526 | kg; N s/kg | C | 1.15 dry + 0.400 | — |
| 12.8 | Ratio of requirement to SST-SOA listed impulse: EPSS C1K, BGT-X5, Moog, MPS-130 | 2.04, 1.43, 1.63, 0.74 | — | C | SST-SOA Table 4-3 | — |
| 12.9 | Impulse per wet kg: C1K, BGT-X5, MPS-130 | >333, 380, 647 | N s/kg | C | SST-SOA Table 4-3 | — |
| P7 | Total impulse 0.50 kg at 215 s | 1 054 | N s | C | — | — |
| P8 | EM 20 wk, PDR held: PDR week; slip; late | 38 (2024-09-30); 11; 3 | weeks | C | Ch 11 network | — |

<!-- merged from analysis/NUMBERS_ch13.md -->

## NUMBERS — Chapter 13, Verification Planning and Close-out

Script: `analysis/ch13_verification.py` (run 2026-12-01; `python3 ch13_verification.py` runs `sim/tools/power_budget.py --profile all --report json` and stores the raw output in `ch13_power_budget_run.json`; `--cached ch13_power_budget_run.json` reuses it). Results: `ch13_results.json`. Configuration: `sim/configs/eosat1` at O1 number-log commit 2373ae0. Labels: C calculated, K read from config/tool, A assumption.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 13.1 | VCD sample size; lines by level M/S/SS/I/O | 30; 3/17/3/4/3 | lines | A | D2 VCD (X-04 seed + 13 lines, EXTENSIONS_ch13) | counts asserted to sum to 30 |
| 13.2 | Lines using T/A/D/I/R; lines with two methods | 17/16/7/4/3; 17 | lines | C | as 13.1 | method count ≥ line count (multi-method lines) |
| 13.3 | Planned closure at CDR/QR/AR/ORR/CRR; cumulative | 8/2/10/7/3; 8/10/20/27/30 | lines | A | D2 verification plan | sum 30 asserted |
| 13.4 | Closed at CDR/QR/AR (cumulative, status at AR) | 6/8/14 | lines | C | as 13.1 | 14 closed + 6 open = 20 due by AR |
| 13.5 | Closed by AR as share of lines due | 14 of 20 = 70.0 | % | C | — | — |
| 13.6 | Closed with RFD / by operating rule / open NCR or finding / in-orbit | 1 / 1 / 6 / 3 | lines | C | — | status counts sum to 30 |
| 13.7 | power_budget.py exit status (gate: `nominal` ratio ≥ 1.10, no shed) | 0 (pass) | — | K | tool run 2026-12-01 | script re-applies the gate to the JSON |
| 13.8 | Worst-beta day and β; deepest-eclipse day and β | 345, −31.2; 95, −20.8 | day, ° | K | tool | as O1 number log |
| 13.9 | Worst-beta generation; loads quiescent/nominal/nominal imaging/manoeuvre/continuous | 45.07; 19.81/22.86/26.47/25.82/46.10 | W | K | tool | ratio = gen/load recomputed, agreement 1e-9 |
| 13.10 | Worst-beta ratios quiescent/nominal/nominal imaging/manoeuvre/continuous | 2.275/1.971/1.702/1.745/0.978 | — | C | — | continuous < 1 with 12 shed events, SoC min 40.0 % (limiting case = R-06) |
| 13.11 | Deepest-eclipse generation; nominal/nominal imaging/continuous load; ratios | 46.99; 22.93/26.39/46.57; 2.049/1.780/1.009 | W, — | K/C | tool | continuous: 0 shed, SoC min 54.6 % |
| 13.12 | Imaging duty keeping ratio 1.10 at worst beta (design); breakeven | 77.9; 95.5 | % | C | tool | recomputed (45.07/1.10 − 22.86)/(46.10 − 22.86) |
| 13.13 | Requirement case (`nominal_imaging`) passes 1.10 rule | yes (1.70 worst) | — | C | — | finding: tool gate does not test this profile (D2-DR, Appendix G) |
| 13.14 | Procedures LEOP/commissioning/nominal/contingency/emergency; total | 7/13/17/30/6; 73 | — | K | procedure_index.yaml | sum = 73 = O1 card count |
| 13.15 | Static audit: procedures scanned; findings | 73; 0 | — | K | sim/tools/procedure_audit.py (report redirected to a temp dir) | — |
| 13.16 | Separation timer; command-loss timeout | 1800 s (30.0 min); 86 400 s (24.0 h) | s | K | simulation.yaml; ttc.yaml | — |
| 13.17 | Separation timer minus CDS 45-minute rule | −900 | s | C | CDS Rev 14.1 rule as recorded in the series baseline | — |
| 13.18 | Success-run n for (R, C) = (0.90, 0.90), (0.95, 0.90), (0.99, 0.90), (0.90, 0.50) | 21.85→22, 44.89→45, 229.11→230, 6.58→7 | trials | C | n = ln(1−C)/ln R | binomial: R^n ≤ 1−C < R^(n−1) asserted; R^n = 0.0985, 0.0994, 0.0991, 0.4783 |
| 13.19 | Lower reliability bound after 5 / 1 successes at 90 % | 0.631 / 0.100 | — | C | R_L = (1−C)^(1/n) | limiting case n = 1 gives 1−C |
| 13.20 | ΔV capability mean Isp / BOL / EOL Isp; required; margin | 66.9 / 70.7 / 63.0; 64.1; 2.8 (4.3 % of requirement) | m/s | C | prop.yaml masses, Isp 208/220/196 s | series expansion x − x²/2 + x³/3 = 66.88 m/s |
| 13.21 | P13.3: lines due; closed; closed share; departures share | 136; 125; 91.9 %; 10.4 % | — | C | problem data | — |
| 13.22 | P13.4: decibel headroom 26 − 3 | 23 | dB | C | — | — |
| 13.23 | P13.7: trials for R = 0.98, C = 0.90 | 113.97 → 114 | trials | C | — | — |
| 13.24 | FlatSat start (PDR + 3 months) | October 2024 | — | A | X-07 | PDR 2024-07-15 |

<!-- merged from analysis/NUMBERS_ch14.md -->

## NUMBERS — Chapter 14, Transition to Operations, In-Orbit SE and End of Life

Script: `analysis/ch14_operations_eol.py` (run 2026-12-01). Results: `ch14_results.json`. Inputs: `sim/configs/eosat1/subsystems/prop.yaml`, `orbit.yaml`, `analysis/d2_extensions.yaml` (milestones, ΔV lines, Isp 208 s). μ = 398 600.4418 km³/s², R_E = 6378.137 km, g0 = 9.80665 m/s².

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 14.1 | AR→ORR, ORR→FRR, FRR→LRR, LRR→T0, T0→CRR, CRR→ELR, ELR→MCR | 42, 35, 22, 2, 28, 704, 56 | days | C | X-07 dates | script asserts T0 = orbit.yaml t0_epoch (2026-08-20) |
| 14.2 | ORR→T0; T0→ELR | 59 d; 2.00 yr | — | C | X-07 | ELR = end of prop.yaml 2-year active phase |
| 14.3 | Decommissioning (assumed ELR + 28 d) | 2028-09-18 | date | A | [ASSUMPTION: six burns and passivation within 28 days] | — |
| 14.4 | Latest ISED notice (6 months before decommissioning); days before ELR | 2028-03-18; 156 | date, d | C | notice rule as summarised in O1 Table 19.2 | calendar subtraction |
| 14.5 | Final report due (60 d after decommissioning); MCR before that date | 2028-11-17; 32 | date, d | C | O1 Table 19.2 | — |
| 14.6 | Disposal ΔV, vis-viva 513 → 513 × 390 km | 34.32 | m/s | C | μ, R_E | equals prop.yaml 34.3 m/s |
| 14.7 | Perigee after burns 1–6 of 5.72 m/s | 492.3, 471.7, 451.2, 430.7, 410.3, 390.0 | km | C | vis-viva inverted | O1 Table 19.3: 492, 471, 451, 431, 410, 390 (within 1 km) |
| 14.8 | Perigee sensitivity (finite difference) / linear small-ΔV 4r/v | 3.58 / 3.62 | km per m/s | C | — | second method |
| 14.9 | Capability mean Isp / blowdown-integrated | 66.9 / 65.8 | m/s | C / K | prop.yaml | Chapter 13 series check |
| 14.10 | Active-phase lines (drag 15.1 + ecc 1.5 + SMA 3.0 + CAM 0.6 + cal 1.0) | 21.2 | m/s | K | prop.yaml | sum by hand |
| 14.11 | Remaining at month 12 | 54.3 | m/s | C | [ASSUMPTION: consumption timing, see script] | — |
| 14.12 | Remaining at ELR mean / blowdown; margin over 38 m/s | 45.7 / 44.6; 7.7 | m/s | C | — | 66.9 − 21.2 by hand |
| 14.13 | Remaining after disposal mean / blowdown | 11.4 / 10.3 | m/s | C | — | — |
| 14.14 | Remaining at ELR at 1.5 × design drag | 38.1 | m/s | C | — | 45.7 − 7.55 |
| 14.15 | Drag multiplier where reserve is just met, mean / blowdown | 1.51 / 1.44 | — | C | — | 1 + (45.7 − 38)/15.1 by hand |
| 14.16 | Reserve over disposal ΔV | 10.8 | % | C | 38/34.3 − 1 | — |
| 14.17 | Propellant left after all deterministic lines, mean-Isp rocket equation | 67 | g | C | — | prop.yaml blowdown figure 44 g (lower Isp late in blowdown) |
| 14.18 | Lifetime margin 4.2 yr vs 5 yr; NRLMSIS case over rule | 16 %; 2.2 yr | — | C | prop.yaml 4.2, 7.2 yr | — |
| 14.19 | Ram face / configured drag area | 1.18 (18 % larger) | — | C | 0.0827/0.07 m², series baseline | — |
| 14.20 | Telecommands: total; critical; caution; normal; unclassed; writers unclassed | 220; 5; 15; 1; 199; 6 | — | K | tc_catalog.yaml via ch16_lessons.py | counts sum to 220 |
| 14.21 | P14.3: remaining at ELR; spendable drag make-up | 37.9; 5.9 | m/s | C | problem data | — |
| 14.22 | P14.4: years of extension at 7.55 m/s/yr | 1.0 | yr | C | 7.7/7.55 | — |
| 14.23 | P14.8: ΔV to 405 km perigee; perigee after one 5.72 m/s burn | 30.1; 492.3 | m/s, km | C | vis-viva | prop.yaml quotes 30.1 m/s for 405 km |

<!-- merged from analysis/NUMBERS_ch15.md -->

## NUMBERS — Chapter 15, Tailoring SE for CubeSats and University Teams

Script: `analysis/ch15_tailoring.py` (run 2026-12-01). Results: `ch15_results.json`.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 15.1 | Full document set from the cited DRDs; tailored set | 35; 12 | documents | A | mapping in script (ECSS-E-ST-10, -10-02, -10-06, -10-24, M-ST-10/40/60/80, Q-ST-10, Q-ST-10-09; O1) | mapping table printed and checked by hand |
| 15.2 | Reduction ratio | 2.9 | — | C | 35/12 | — |
| 15.3 | Tailored documents merging ≥ 2 originals; originals generated by script; replaced | 9; 7; 2 | — | C | — | 33 mapped + 2 replaced = 35 |
| 15.4 | ECSS reviews SRR→MCR; board reviews; polls | 11; 4; 3 | — | A | D2 university plan | every ECSS review mapped once |
| 15.5 | Team model: members, h/week, weeks/yr; KO→T0 | 12, 8, 40; 2.61 yr | — | A | [ASSUMPTION]; X-07 | — |
| 15.6 | Labour; SE at 10–15 %; per document; people-equivalent | 10 040 h; 1 004–1 506 h; 84–126 h; 1.2–1.8 | — | C | [ASSUMPTION: 10–15 % share] | brackets X-06's 13 % PM/SE/MA factor |
| 15.7 | Share of launch team present at SRR/PDR/CDR/QR/AR/ORR (24-month stay) | 0.00/0.00/0.29/0.71/0.86/0.92 | — | C | f = max(0, (24 − g)/24) | Monte Carlo 200 000 draws, seed 1: 0.000/0.000/0.288/0.708/0.863/0.920 |
| 15.8 | Months before T0 of SRR/PDR/CDR/QR/AR/ORR | 29.1/25.2/17.1/7.0/3.3/1.9 | months | C | X-07 | — |
| 15.9 | Term boundaries KO→T0 | 7 | — | C | 1 Jan, 1 May, 1 Sep | listed: 2024-05-01 … 2026-05-01 |
| 15.10 | SRR→PDR | 3.9 | months | C | X-07 | — |
| 15.11 | P15.3 (18-month stay): SRR/PDR/CDR/QR/AR/ORR | 0/0/0.05/0.61/0.82/0.89 | — | C | — | — |
| 15.12 | P15.8: labour; SE; per document | 9 412 h; 941–1 412 h; 78–118 h | — | C | 15 × 6 × 40 × 2.61 | — |
| 15.13 | Error-cost factors (integration/test; operations) | 21–78; 29 to >1500 | × | K | STECKLEIN-2004 | — |

<!-- merged from analysis/NUMBERS_ch16.md -->

## NUMBERS — Chapter 16, Lessons from Documented Failures

Script: `analysis/ch16_lessons.py` (run 2026-12-01). Results: `ch16_results.json`.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 16.1 | Causes; per case MCO/MPIAT/Genesis/Columbia/Hitomi | 14; 3/2/3/3/3 | — | A | typed from the reports as paraphrased in the chapter | — |
| 16.2 | Causes direct/contributing/organisational | 4/5/5 | — | A | as 16.1 | sum 14 |
| 16.3 | Causes per process: interfaces, verification, reviews, margins, CM, risk and culture, ops change | 2, 6, 4, 3, 2, 5, 3 | — | C | as 16.1 | — |
| 16.4 | 1 lbf·s in N·s; share of impulse missing if lbf·s read as N·s | 4.448222; 77.5 % | — | C | exact definition (0.45359237 kg × 9.80665 m/s²) | 1 − 1/4.448222 |
| 16.5 | Numeric leaf values in subsystems/*.yaml; identifiers; with unit in name; dimensionless by name; unknown | 614; 156; 300; 101; 57 | — | C | heuristic rules in script | classes sum to 614 |
| 16.6 | Share of non-identifier keys with unit; unknown | 65.5 %; 12.4 % (of 458) | — | C | — | spot check: fdir thresholds (17), battery.voltage_nom, surface normals |
| 16.7 | Telecommands total/critical/caution/normal/none | 220/5/15/1/199 | — | K | tc_catalog.yaml | sum 220 |
| 16.8 | Memory/parameter writers; unclassed | 7; 6 | — | C | service 6/20 loads, OBCP_LOAD, AOCS_SET_TORQUE_GAIN_* | listed by name |
| 16.9 | P16.7: 12.5 lbf·s in N·s; % low; factor high | 55.6; 77.5; 4.45 | — | C | — | — |
| 16.10 | STECKLEIN factors design/build/integration-test/operations | 3–8 / 7–16 / 21–78 / 29–>1500 | × | K | STECKLEIN-2004 | — |
