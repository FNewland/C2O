# NUMBERS — Chapter 15

Every computed number in `chapters/15_end_of_life_disposal.md`, from `ch15_disposal.py`, `ch15_disposal_scan.py`,
`ch15_sail_sizing.py` and `ch15_problems.py`, run 2026-12-01. Density: `ch05_lifetime.py` exponential table (configuration
method) and the NRLMSIS 2.1 global-mean table and solar-cycle model of `design/packages/spacecdf-common` (MIT). End of active
phase 2028.63 (orbit.yaml epoch + 2 yr). Stop altitude 120 km (eccentric integrator) or 150 km (circular, sail cases).

| # | Quantity | Value | Unit | Label | Script → key | Independent check |
|---|---|---|---|---|---|---|
| 15-1 | Disposal Δv 513 → 390 km; per burn; linearised | 34.32; 5.720; 33.94 | m/s | C | `ch15_disposal.py` → D1 | H4a; 1.1 % linearisation error |
| 15-2 | Direct re-entry Δv (perigee 50 km) | 133.4 | m/s | C | D1 | vis-viva |
| 15-3 | Residual life 513×390 / natural 513: exp mean | 1.46 / 4.96 | yr | C | D2 | prop.yaml 1.5 / 5.0; ch05 1.46 / 4.95 |
| 15-4 | same, exp 0.35× | 4.18 / 14.16 | yr | C | D2 | prop.yaml 4.2 / 14.2; ch05 4.17 / 14.15 |
| 15-5 | same, NRLMSIS F10.7 140 | 1.68 / 5.45 | yr | C | D2 | ch05 5.45 (natural) |
| 15-6 | same, NRLMSIS cycle nominal / weak from 2028.63 | 4.94 / 8.62; 5.20 / 15.04 | yr | C | D2 | — |
| 15-7 | same, NRLMSIS F10.7 70 sustained | 6.59 / 29.25 | yr | C | D2 | ch05 29.23 natural; prop.yaml 7.2 (not reproduced) |
| 15-8 | Perigee / Δv for 5 yr: exp min; F140; F70; cycle nominal; weak | 405.7/29.90; 502.4/2.93; 371.6/39.51; 392.1/33.74; 385.2/35.68 | km / m/s | C | D3 | prop.yaml 405 km/30.1 m/s (exp min); 360 km/42.8 m/s (F70, not reproduced) |
| 15-9 | Extra Δv for weak cycle; with margins | 1.36; 1.57 | m/s | C | D3 − D1; × 1.155 | — |
| 15-10 | Partial disposal (Table 15.3) | see table | km, yr | C | D4 | k = 6 gives 390.0 km |
| 15-11 | Per-burn success for P ≥ 0.9, R_p 1/0.98/0.95/0.92 | 0.98259/0.98591/0.99103/0.99634 | – | C | D5 | (0.9/R_p)^(1/6) |
| 15-12 | P with p_b 0.995, R_p 0.95 | 0.922 | – | A/C | D5 | — |
| 15-13 | Pressurant after depletion | 1306 J; 0.933 MPa | — | C | D6 | ch13 13-5 |
| 15-14 | Natural lifetime with geometric B (from ch05) | 1.35 / 3.87 / 3.30 / 7.99 | yr | C | D7 | ch05 L5 |
| 15-15 | Disposal scan (Figure 15.1) | see JSON | — | C | `ch15_disposal_scan.py` | 390 km column equals D2 |
| 15-16 | Sail what-if: lifetimes (Table 15.4) | see table | yr | C | `ch15_sail_sizing.py` → S1 | lifetime ∝ B: 79.5/5.20 = 15.3 = 5.055/0.331 |
| 15-17 | Sail area for 5 yr (factor 0.5): weak cycle, F70, exp min | 0.50, 0.70, 0.26 | m² | C | S2 | Figure 15.2 crosses 5 yr there |
| 15-18 | CanX-7: observed; f0.38 690/700/710; f0.5 690/700/710 | 4.92; 4.76/4.91/5.04; 4.39/4.57/4.73 | yr | C | S4 | f0.38 calibrated on CanX-7 (reproduction); f0.5 independent, 4–11 % short |
| 15-19 | F10.7 at CanX-7 deployment; at 2019.9 | 82.1; 66 | sfu | C | S4 | spacecdf-common model |

Assumptions: `[ASSUMPTION: platform reliability 1.0/0.98/0.95/0.92 and per-burn success 0.995, illustrative; D4 owns]`,
`[ASSUMPTION: sail effective-area factors 0.38 (calibrated), 0.5 (random tumbling plate), 1.0]`, `[ASSUMPTION: C_D 2.2]`.
Problem answers: `ch15_problems_out.json`.

## Iodine baseline revision (2026-12-04)

The values above are those of the former LMP-103S module unless they are orbit-only. The scripts of this chapter were retargeted on 2026-12-04: the former values are now read from `analysis/ch09_common.py` (FORMER_MONOPROP) and reproduce the table above; the iodine-baseline values the chapter quotes are listed in `NUMBERS.md`, section "Iodine baseline numbers (4 December 2026)", rows I1 to I42.
