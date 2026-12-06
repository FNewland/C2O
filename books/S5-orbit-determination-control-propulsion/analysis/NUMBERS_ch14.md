# NUMBERS — Chapter 14

Every computed number in `chapters/14_electric_propulsion.md`, from `ch14_ep_sizing.py` and `ch14_problems.py`, run 2026-12-01.
Constants: q, u, ε₀ CODATA 2018; g₀ exact. Labels as NUMBERS_ch13.

| # | Quantity | Value | Unit | Label | Script → key | Inputs | Independent check |
|---|---|---|---|---|---|---|---|
| 14-1 | NANO R3 jet power; total efficiency; thrust/power | 4.29 W; 9.5 %; 7.8 mN/kW | — | C | E1 | 350 µN, 2500 s, 45 W [A within 30–50 W] | dimensional |
| 14-2 | F/P at 1500 s, η 0.6; Isp at 75 mN/kW, η 0.6 | 81.6 mN/kW; 1632 s | — | C | E1 | — | [SST-SOA-4] < 75 mN/kW consistent |
| 14-3 | Jet power of EOSAT-1 chemical thruster at BOL | 356 | W | C | E1 | 0.33 N, 220 s | — |
| 14-4 | v and Isp at 1 kV: Xe⁺, I⁺, In⁺ | 38.3, 39.0, 41.0 km/s; 3909, 3976, 4180 s | — | C | E2 | ion masses | dimensional |
| 14-5 | Child–Langmuir thrust density at 10⁶ V/m | 7.87 | N/m² | C | E2 | (8/9)ε₀E² | independent of ion mass (identity) |
| 14-6 | Equivalent voltage for 2500 s, In⁺ | 358 | V | C | E2 | — | lower bound (see text) |
| 14-7 | Electrothermal v_max: N₂ 300/1000 K, H₂O 600/1000 K | 789/1513, 1494/2000 m/s (80.5/154, 152/204 s) | — | C | E3 | γ [A] | ch12 water resistojet 150 s [A] reproduced |
| 14-8 | What-if dry mass; indium for 5300 N s | 12.13 kg; 0.216 kg | — | C | E4 | prop.yaml 1.15 kg module; datasheet 1.28 kg | — |
| 14-9 | Budget 64.14 m/s: indium, impulse, firing, energy, calendar | 32.3 g, 791 N s, 26.2 d, 28.2 kWh, 72.2 d | — | C | E4 | duty 36.2 % = 16.3/45 [A] | I/F = 2.26e6 s |
| 14-10 | Disposal 34.32 m/s: same | 17.3 g, 423 N s, 14.0 d, 15.1 kWh, 38.7 d | — | C | E4 | — | — |
| 14-11 | Drag 1 yr 7.56 m/s: same | 3.8 g, 93 N s, 3.1 d, 3.3 kWh, 8.5 d | — | C | E4 | — | — |
| 14-12 | CAM 29.4 mm/s: thrust time, energy, arc | 17.3 min, 13.0 Wh, 66° | — | C | E4 | — | — |
| 14-13 | Acceleration with NANO R3 | 2.83e-5 | m/s² | C | E4 | — | — |
| 14-14 | Equivalent circular altitude; spiral Δv; firing; calendar (min scaling) | 442.7 km; 39.1 m/s; 16.0 d; 44.1 d | — | C | E5 | ch05 exponential model, B 77.9 | mean scaling 442.8 km, 39.06 m/s (same) |
| 14-15 | Spiral Δv to circular 390 km | 68.8 | m/s | C | E5 | — | ch09 9-15 68.8 |
| 14-16 | Numerical spiral check: applied vs Δv_c; rel. error; Δa | 86.400 vs 86.39999663 m/s; −3.9e-8; −153.9 km | — | C | E6 | 1e-4 m/s² [A], 10 d, DOP853 rtol 1e-11 | analytic identity (App. B.6) |
| 14-17 | Optimum v_e, 30 d (α 0.05 kg/W, η 0.5) | 7200 m/s (734 s) | — | C/A | E7 | α, η [A] | equal masses at optimum |

Assumptions: `[ASSUMPTION: 45 W NANO R3 input]`, `[ASSUMPTION: propulsion uses only the 16.3 W orbit-average surplus; charge efficiency ignored]`,
`[ASSUMPTION: α 0.05 kg/W, η 0.5]`, `[ASSUMPTION: γ values in Table 14.1]`, `[ASSUMPTION: iodine 4.93 g/cm³, xenon storage 1.6 g/cm³,
indium melting point ≈ 157 °C — handbook values]`. Problem answers: `ch14_problems_out.json`.

## Iodine baseline revision (2026-12-04)

The values above are those of the former LMP-103S module unless they are orbit-only. The scripts of this chapter were retargeted on 2026-12-04: the former values are now read from `analysis/ch09_common.py` (FORMER_MONOPROP) and reproduce the table above; the iodine-baseline values the chapter quotes are listed in `NUMBERS.md`, section "Iodine baseline numbers (4 December 2026)", rows I1 to I42.
