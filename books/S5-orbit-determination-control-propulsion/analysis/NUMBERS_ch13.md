# NUMBERS — Chapter 13

Every computed number in `chapters/13_chemical_propulsion_systems.md`, produced by the scripts named, run on 2026-12-01 with
`python3 -I analysis/<script>.py` against `sim/configs/eosat1/` as found in the working tree. Each script writes
`analysis/<script>_out.json`. Labels: **C** calculated, **E** estimated, **A** assumption, **CFG** configuration.
Constants as NUMBERS.md; R_u = 8.314462618 J/(mol K), M_N2 = 28.0134 g/mol, γ_N2 = 1.40.

| # | Quantity | Value | Unit | Label | Script → key | Inputs | Independent check |
|---|---|---|---|---|---|---|---|
| 13-1 | Propellant volume / initial ullage | 322.6 / 237.4 | cm³ | C | `ch13_blowdown.py` → B1 | prop.yaml | 560 − 322.6 |
| 13-2 | Blowdown ratio; end pressure (isothermal) | 2.36; 9.33 | –; bar | C | B1 | prop.yaml | prop.yaml 9.33; NUMBERS H2b |
| 13-3 | Tank volume from V_p B/(B−1) | 560.0 | cm³ | C | B1 | — | equals configured tank (formula check) |
| 13-4 | N₂ pressurant mass | 6.00 | g | C | B2 | 20 °C loading [A] | ideal gas |
| 13-5 | Gas stored energy PV/(γ−1), BOL and EOL | 1306 | J | C | B2 | — | PV constant in isothermal blowdown (identical by construction; App. B.5) |
| 13-6 | Capability, total impulse, firing time (blowdown) | 65.79; 803; 4055 | m/s; N s; s | C | B3 | 0.05 s steps | H2b/H2c; ch12 803 N s |
| 13-7 | Mean thrust; mass-averaged Isp | 0.198; 204.6 | N; s | C | B3 | — | 803/4055; ch12 204.6 |
| 13-8 | Adiabatic end pressure; gas temperature; thrust | 6.62; −65.2; 0.099 | bar; °C; N | C | B4 | γ 1.40 | hand: 22.0 × 0.424^1.4 = 6.62 |
| 13-9 | First disposal burn: propellant, time | 34.8; 329 | g; s | C | B4 | from 0.255 kg (ch10 propellant check) | ch09 first burn 329 s |
| 13-10 | First disposal burn end pressure iso / adiabatic; gas T; thrust dip | 13.65 / 13.24; 11.2; 3.0 | bar; °C; % | C | B4 | — | bounds |
| 13-11 | Gas thermal time constant (order of magnitude) | 113 | s | E | B6 | conduction-limited film [A] | order of magnitude only |
| 13-12 | Tank pressure −10…60 °C (Table 13.3) | 19.35…25.70 | bar | C/A | B5 | 20 °C loading [A], β_liq 5e-4 /K [A] | gas-only row = Charles's law |
| 13-13 | Temperature at 24 bar; pressure at 50 °C | 41.9; 24.76 | °C; bar | C/A | B5 | as 13-12 | bisection |
| 13-14 | Loading for 24 bar at 50 °C; thrust loss | 21.3; 3.1 | bar; % | C | B5 | as 13-12 | ratio |
| 13-15 | Preheat time / energy, module −10 / 10 / 25 °C | 21.6 / 17.9 / 15.5 min; 4.31 / 3.57 / 3.09 Wh | — | C | `ch13_interfaces.py` → I1 | tcs.yaml C 50 J/K, G 0.0417 W/K; 12 W; 180 °C; module T [A] | explicit time-stepping agrees to 0.1 s |
| 13-16 | Bed time constant; steady state (10 °C module) | 1199 s; 298 °C | — | C | I1 | — | C/G; T_m + P/G |
| 13-17 | Thermostat hold at 210 °C | 8.34 W (70 % duty) | — | C | I1 | G(210−10) | — |
| 13-18 | 20 min preheat energy; share of battery; valve energy 450 s | 4.0 Wh; 4 %; 0.25 Wh | — | C | I2 | eps.yaml 100 Wh | — |
| 13-19 | Offset torque BOL / EOL | 1.65 / 0.70 | mN m | C | I3 | 5 mm | prop.yaml 1.65 |
| 13-20 | Wheel authority X/Y, Z | 36.7, 60 | mN m s | C | I3 | aocs.yaml 30 mN m s, 30° el. | aocs.yaml comment 0.037, 0.060 |
| 13-21 | Saturation time X/Y BOL / EOL | 22.3 / 52.5 | s | C | I3 | — | h/τ |
| 13-22 | Offset torque / magnetorquer torque | 34 | – | C | I3 | MTQ 4.8e-5 N m | — |
| 13-23 | Momentum: CAM, 1 km, 0.85 m/s, 5.72 m/s, 34.32 m/s | 1.8, 34.1, 52.7, 349, 2082 | mN m s | C | I3 | masses 12.40/12.21/12.13 kg | dimensional; App. B.8 |
| 13-24 | Max burn unbiased X/Y, Z; pre-biased X/Y | 0.59, 0.97; 1.19 | m/s | C | I4 | — | — |
| 13-25 | Offset for a 5.72 m/s burn; segments; dump per segment | 0.53 mm; 29; ≈ 2.9 h | — | C/E | I4 | dump scaled from aocs.yaml 0.020→0.001 N m s in 2857 s [E] | — |
| 13-26 | Trade Δv from rated impulse: baseline, MiPS, BGT-X5, NANO R3 | 65.8, 20.7, 46.0, 431 | m/s | C | I5 | datasheets | ch12 Problem 6 (independent script) identical |
| 13-27 | Units needed for 64.14 m/s; time for 5.72 m/s at rated thrust | 0.98, 2.9, 1.39, 0.15; 211, 6978, 140, 199 383 s | — | C | I5 | — | — |

Assumptions: `[ASSUMPTION: 22.0 bar set at 20 °C]`, `[ASSUMPTION: LMP-103S volumetric expansion 5e-4 /K]`, `[ASSUMPTION: module
temperatures −10/10/25 °C]`, `[ASSUMPTION: conduction-limited ullage film coefficient]`, `[ASSUMPTION: slosh pendulum length 0.5 × equivalent
sphere radius]`. Problem answers: `ch13_problems_out.json`.

## Iodine baseline revision (2026-12-04)

The values above are those of the former LMP-103S module unless they are orbit-only. The scripts of this chapter were retargeted on 2026-12-04: the former values are now read from `analysis/ch09_common.py` (FORMER_MONOPROP) and reproduce the table above; the iodine-baseline values the chapter quotes are listed in `NUMBERS.md`, section "Iodine baseline numbers (4 December 2026)", rows I1 to I42.
