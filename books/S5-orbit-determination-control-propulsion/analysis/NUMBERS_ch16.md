# NUMBERS — Chapter 16

Every computed number in `chapters/16_propulsion_verification_safety.md`, from `ch16_pressure_levels.py`,
`ch16_verification_matrix.py` and `ch16_problems.py`, run 2026-12-01. Factors from ECSS-E-ST-32-02C Rev.2 Table 4-1 (unmanned),
read 2026-12-01 (see `SOURCES_ch16.md`).

| # | Quantity | Value | Unit | Label | Script → key | Independent check |
|---|---|---|---|---|---|---|
| 16-1 | Tank stored energy; pressure; PV classification | 1306 J; 2.2 MPa; yes (pressure criterion) | — | C | P1 | thresholds 19 310 J, 0.69 MPa |
| 16-2 | Proof / burst, tank, MDP 22.0 / 24.0 / 24.76 bar | 27.5/33.0; 30.0/36.0; 30.9/37.1 | bar | C | P2 | j_proof = (1 + 1.5)/2 = 1.25 |
| 16-3 | Proof / burst, lines < 38 mm | 33.0/88.0; 36.0/96.0; 37.1/99.0 | bar | C | P2 | — |
| 16-4 | Proof / burst, other components | 33.0/55.0; 36.0/60.0; 37.1/61.9 | bar | C | P2 | — |
| 16-5 | Proof at 22 bar vs hot-case pressure | 11 % above 24.76 bar | — | C | 27.5/24.76 | — |
| 16-6 | N₂ allowance 1 %/3 yr: mass, volume, rate; He equivalent | 0.060 g, 48 scc, 5.1e-7 scc/s; 1.3e-6 scc/s (1.4e-6 mbar L/s) | — | C/A | P3 | √(28.01/4.003) = 2.65 |
| 16-7 | Liquid allowance 1 %/3 yr | 4.0 g; 4.2e-5 mg/s | — | C/A | P5 | — |
| 16-8 | Capability cost of 1 % propellant | ≈ 0.67 | m/s | C | P5 | — |
| 16-9 | Leak 2 mg/s: dP/dt, detect time, lost mass, time to empty (BOL) | 0.54 bar/h, 16.7 min, 2.0 g, 2.3 d | — | C/A | P4 | hand check in text |
| 16-10 | same after active phase | 0.24 bar/h, 37.3 min, 4.5 g, 1.5 d | — | C/A | P4 | — |
| 16-11 | 2 mg/s vs allowable liquid leak | ≈ 47 000 × | — | C | P4/P5 | — |
| 16-12 | Verification matrix: rows; method counts | 16; T 13, A 7, I 3, R 3 | — | C | `ch16_verification_matrix.py` | generated from prop.yaml |
| 16-13 | Inhibit probability, 3 vs 2 vs 1 (p 1e-3) | 1e-9, 1e-6, 1e-3 | – | A/C | `ch16_problems.py` → P4 | — |
| 16-14 | Water simulant mass; difference | 0.322 kg; 78 g | — | C | P5 | 322.58 cm³ × 0.998 |
| 16-15 | Stuck-open latch 20 mg/s, time to empty from 0.255 kg | 3.5 | h | C | P6 | — |
| 16-16 | Seat leak 1e-4 mg/s over 2 yr; Δv cost | 6.3 g; 1.04 m/s | — | C | P3 | — |

Assumptions: `[ASSUMPTION: MDP = MEOP at the hot-case tank temperature (no regulator); to confirm against ECSS-E-ST-32 definitions]`,
`[ASSUMPTION: 1 % pressurant and propellant leak allocations over 3 years]`, `[ASSUMPTION: molecular-flow leak scaling]`,
`[ASSUMPTION: transducer noise 0.05 bar 1σ]`, `[ASSUMPTION: inhibit failure probability 1e-3, illustrative]`.

## Iodine baseline revision (2026-12-04)

The values above are those of the former LMP-103S module unless they are orbit-only. The scripts of this chapter were retargeted on 2026-12-04: the former values are now read from `analysis/ch09_common.py` (FORMER_MONOPROP) and reproduce the table above; the iodine-baseline values the chapter quotes are listed in `NUMBERS.md`, section "Iodine baseline numbers (4 December 2026)", rows I1 to I42.
